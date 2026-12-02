:- encoding(utf8).
% Proporciona una API pública y validada para la interfaz Python con Janus

% Los objetivos llamados desde Python son constantes. 
% Los datos viajan como bindings y se comparan con nombres/valores ya declarados en Prolog
:- module(consultas,
          [ api_dispositivos/1,
            api_enlaces/1,
            api_catalogo_pruebas/1,
            api_observaciones/2,
            api_capas_diagnostico/1,
            api_casos_ejemplo/1,
            api_cargar_caso/1,
            api_diagnosticar/2,
            api_diagnosticar_por_capa/3,
            api_mejor_ruta/4,
            api_todas_las_rutas/3,
            api_plan_contingencia/3,
            api_registrar_resultado/3,
            api_registrar_estado_enlace/3,
            api_reiniciar/0
          ]).

:- use_module(conocimientos_red).
:- use_module(rutas).
:- use_module(diagnostico).
:- use_module(pruebas_ejemplo, [casos_disponibles/1, cargar_caso/1]).

% Convierte un átomo o cadena Prolog en cadena de texto
texto_a_cadena(Texto, Texto) :-
    string(Texto),
    !.
texto_a_cadena(Texto, Cadena) :-
    atom(Texto),
    !,
    atom_string(Texto, Cadena).
texto_a_cadena(Texto, _) :-
    throw(error(type_error(text, Texto), _)).

% Solo traduce texto a un átomo que aparece en una lista permitida
texto_a_atomo(Dominio, Texto, Candidatos, Atomo) :-
    texto_a_cadena(Texto, Cadena),
    (   member(Atomo, Candidatos),
        atom_string(Atomo, Cadena)
    ->  true
    ;   throw(error(existence_error(Dominio, Cadena), _))
    ).

nombres_dispositivos(Nombres) :-
    setof(Nombre, Tipo^dispositivo(Nombre, Tipo), Nombres).

nombres_computadoras(Nombres) :-
    setof(Nombre, dispositivo(Nombre, computadora), Nombres).

% api_dispositivos(-Lista): [[Nombre, Tipo], ...]
api_dispositivos(Lista) :-
    findall([Nombre, Tipo], dispositivo(Nombre, Tipo), Lista).

% api_enlaces(-Lista): [[A, B, Coste, Estado], ...]
api_enlaces(Lista) :-
    findall([A, B, Coste, Estado],
            ( enlace(A, B, Coste),
              ( enlace_caido(A, B) -> Estado = caido ; Estado = activo )
            ),
            Lista).

% Catálogo que permite a la interfaz presentar valores válidos por prueba
api_catalogo_pruebas(Lista) :-
    findall([Prueba, Valores], valores_validos(Prueba, Valores), Lista).

% Devuelve todas las observaciones actualmente registradas para una computadora.
% Formato: [[Prueba, Valor], ...]
api_observaciones(HostTexto, Lista) :-
    nombres_computadoras(Hosts),
    texto_a_atomo(computadora, HostTexto, Hosts, Host),
    findall([Prueba, Valor],
            resultado(Host, Prueba, Valor),
            Lista).

api_capas_diagnostico(Capas) :-
    capas_diagnostico(Capas).

% Escenarios predefinidos que puede seleccionar la interfaz Python
api_casos_ejemplo(Casos) :-
    casos_disponibles(Casos).

% Recibe texto desde Janus, valida el nombre y carga el escenario en Prolog
api_cargar_caso(CasoTexto) :-
    casos_disponibles(Casos),
    texto_a_atomo(caso_ejemplo, CasoTexto, Casos, Caso),
    cargar_caso(Caso).

% api_diagnosticar(+HostTexto, -Lista)
api_diagnosticar(HostTexto, Lista) :-
    nombres_computadoras(Hosts),
    texto_a_atomo(computadora, HostTexto, Hosts, Host),
    diagnosticos(Host, Diagnosticos),
    convertir_diagnosticos(Diagnosticos, Lista).

% api_diagnosticar_por_capa(+HostTexto, +CapaTexto, -Lista)
api_diagnosticar_por_capa(HostTexto, CapaTexto, Lista) :-
    nombres_computadoras(Hosts),
    capas_diagnostico(Capas),
    texto_a_atomo(computadora, HostTexto, Hosts, Host),
    texto_a_atomo(capa, CapaTexto, Capas, Capa),
    diagnosticos_por_capa(Host, Capa, Diagnosticos),
    convertir_diagnosticos(Diagnosticos, Lista).

convertir_diagnosticos(Diagnosticos, Lista) :-
    findall([Falla, Nivel, Evidencias],
            member(f(Falla, Nivel, Evidencias), Diagnosticos),
            Lista).

% Rutas: devuelve fallo lógico si no existe un camino, Janus comunica truth=false
api_mejor_ruta(OrigenTexto, DestinoTexto, Camino, Coste) :-
    extremos(OrigenTexto, DestinoTexto, Origen, Destino),
    mejor_ruta(Origen, Destino, Camino, Coste).

% Devuelve [[Coste, Camino], ...] en orden ascendente por coste
api_todas_las_rutas(OrigenTexto, DestinoTexto, Lista) :-
    extremos(OrigenTexto, DestinoTexto, Origen, Destino),
    todas_las_rutas(Origen, Destino, Pares),
    findall([Coste, Camino], member(Coste-Camino, Pares), Lista).

api_plan_contingencia(OrigenTexto, DestinoTexto, Plan) :-
    extremos(OrigenTexto, DestinoTexto, Origen, Destino),
    plan_contingencia(Origen, Destino,
                      Estado, CaminoBase, CosteBase,
                      CaminoActual, CosteActual),
    Plan = [Estado, CaminoBase, CosteBase, CaminoActual, CosteActual].

extremos(OrigenTexto, DestinoTexto, Origen, Destino) :-
    nombres_dispositivos(Dispositivos),
    texto_a_atomo(dispositivo, OrigenTexto, Dispositivos, Origen),
    texto_a_atomo(dispositivo, DestinoTexto, Dispositivos, Destino).

% Registra un resultado después de validar host, prueba y valor específico
api_registrar_resultado(HostTexto, PruebaTexto, ValorTexto) :-
    nombres_computadoras(Hosts),
    pruebas_validas(Pruebas),
    texto_a_atomo(computadora, HostTexto, Hosts, Host),
    texto_a_atomo(prueba, PruebaTexto, Pruebas, Prueba),
    valores_validos(Prueba, Valores),
    texto_a_atomo(valor, ValorTexto, Valores, Valor),
    registrar_resultado(Host, Prueba, Valor).

api_registrar_estado_enlace(ATexto, BTexto, EstadoTexto) :-
    extremos(ATexto, BTexto, A, B),
    texto_a_atomo(estado, EstadoTexto, [activo, caido], Estado),
    registrar_estado_enlace(A, B, Estado).

api_reiniciar :-
    reiniciar_estados.