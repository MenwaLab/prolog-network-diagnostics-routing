:- encoding(utf8).
% Este archivo es la base de conocimientos de la red y registro controlado de pruebas

:- module(conocimientos_red,
          [ dispositivo/2,
            enlace/3,
            puerta_enlace/2,
            tipo_servidor/1,
            conexion/3,
            enlace_caido/2,
            enlace_activo/3,
            enlaces_caidos/1,
            estado_enlace/3,
            resultado/3,
            pruebas_validas/1,
            valores_prueba/1,
            valores_validos/2,
            registrar_estado_enlace/3,
            registrar_resultado/3,
            reiniciar_estados/0
          ]).

:- dynamic estado_enlace/3.
:- dynamic resultado/3.


% 1. Los dispositivos y enlaces describen la topología estática. 

% dispositivo(Nombre, Tipo)
dispositivo(pc1, computadora).
dispositivo(sw1, switch).
dispositivo(r1, router).
dispositivo(r2, router).
dispositivo(r3, router).
dispositivo(dns1, servidor_dns).

% Los estados de enlace y los resultados de pruebas son dinámicos y se modifican con
% registrar_estado_enlace/3 y registrar_resultado/3:

% enlace(ExtremoA, ExtremoB, Coste).
% El coste es una unidad abstracta del planificador (no una medición física)
enlace(pc1, sw1, 1).
enlace(sw1, r1, 2).
enlace(r1, r2, 2).
enlace(r1, r3, 2).
enlace(r3, r2, 1).
enlace(r2, dns1, 3).

% Puerta de enlace configurada para cada computadora
puerta_enlace(pc1, r1).

% Tipos que representan servidores
tipo_servidor(servidor_dns).

% 2. Relaciones derivadas sobre la topología

% conexion/3 permite recorrer cada enlace en ambos sentidos
conexion(A, B, Coste) :- enlace(A, B, Coste).
conexion(A, B, Coste) :- enlace(B, A, Coste).

% Un enlace solo se considera caído si se registró explícitamente así
enlace_caido(A, B) :- estado_enlace(A, B, caido).
enlace_caido(A, B) :- estado_enlace(B, A, caido).

% Los extremos quedan instanciados por conexion/3 antes de aplicar \+
enlace_activo(A, B, Coste) :-
    conexion(A, B, Coste),
    \+ enlace_caido(A, B).

enlaces_caidos(Lista) :-
    findall(A-B, estado_enlace(A, B, caido), Lista).

% 3. Catálogo de pruebas y valores permitidos

% valores_validos(Prueba, ValoresPermitidos)
% Este catálogo es la única fuente de verdad para la API y el puente Python

% Una prueba no registrada significa "desconocida" (no "correcta" ni "fallida")
valores_validos(ping_loopback, [correcto, fallido]).
valores_validos(ping_propia_ip, [correcto, fallido, intermitente]).
valores_validos(estado_enlace_fisico, [up, down]).
valores_validos(calidad_wifi, [buena, regular, mala]).
valores_validos(perdida_paquetes, [baja, normal, alta]).
valores_validos(throughput, [alto, normal, bajo, variable]).
valores_validos(colisiones_wifi, [ninguna, detectadas]).
valores_validos(ping_gateway, [correcto, fallido]).
valores_validos(arp_resolucion, [correcta, fallida]).
valores_validos(arp_conflicto, [detectado, no_detectado]).
valores_validos(ping_vecino_local, [correcto, fallido]).
valores_validos(vecino_remoto_en_subred, [detectado, no_detectado]).
valores_validos(latencia, [baja, normal, alta]).
valores_validos(deteccion_bucle, [positivo, negativo]).
valores_validos(colisiones, [ninguna, detectadas]).
valores_validos(asignacion_ip, [valida, apipa, sin_ip]).
valores_validos(ping_ip_externa, [correcto, fallido]).
valores_validos(ping_servidor, [correcto, fallido]).
valores_validos(ping_paquete_pequeno, [correcto, fallido]).
valores_validos(ping_paquete_grande, [correcto, fallido]).
valores_validos(icmp_fragmentation, [recibido, no_recibido]).
valores_validos(traceroute, [completa, incompleto, bucle]).
valores_validos(ttl, [normal, excedido]).
valores_validos(conexion_tcp, [correcta, rechazada, timeout, fallida]).
valores_validos(transferencia_grande, [correcta, fallido]).
valores_validos(prueba_mtu, [correcto, fallido]).
valores_validos(rtt, [bajo, normal, alto]).
valores_validos(consulta_dns, [correcto, fallido, lento]).
valores_validos(handshake_tls, [correcto, fallido]).
valores_validos(respuesta_http, [correcta, error_4xx, error_5xx, timeout]).
valores_validos(conexion_smtp, [correcta, fallida]).
valores_validos(sincronizacion_ntp, [correcta, fallida]).
valores_validos(asignacion_ipv6, [valida, ausente]).
valores_validos(ping_vecino_ipv6, [correcto, fallido]).
valores_validos(dad, [conflicto, sin_conflicto]).
valores_validos(arp_gateway_mac, [estable, cambiada]).
valores_validos(trafico_anomalo, [detectado, no_detectado]).
valores_validos(tunel_vpn, [establecido, no_establecido, no_aplica]).
valores_validos(ping_red_corporativa, [correcto, fallido, no_aplica]).

% Deriva las listas globales a partir del catálogo
pruebas_validas(Pruebas) :-
    findall(Prueba, valores_validos(Prueba, _), SinOrdenar),
    sort(SinOrdenar, Pruebas).

valores_prueba(Valores) :-
    findall(Valor,
            ( valores_validos(_, ValoresPrueba),
              member(Valor, ValoresPrueba)
            ),
            SinOrdenar),
    sort(SinOrdenar, Valores).

% 4. Actualización controlada de la base de conocimientos 

% registrar_estado_enlace(+A, +B, +Estado)
registrar_estado_enlace(A, B, Estado) :-
    (   conexion(A, B, _)
    ->  true
    ;   throw(error(existence_error(enlace, A-B), _))
    ),
    validar_opcion(estado, Estado, [activo, caido]),
    retractall(estado_enlace(A, B, _)),
    retractall(estado_enlace(B, A, _)),
    assertz(estado_enlace(A, B, Estado)).

% registrar_resultado(+Host, +Prueba, +Valor)
% Reemplaza el resultado anterior de la misma prueba para el mismo host
registrar_resultado(Host, Prueba, Valor) :-
    (   dispositivo(Host, computadora)
    ->  true
    ;   throw(error(existence_error(computadora, Host), _))
    ),
    (   valores_validos(Prueba, Valores)
    ->  validar_opcion(valor, Valor, Valores)
    ;   throw(error(domain_error(prueba, Prueba), _))
    ),
    retractall(resultado(Host, Prueba, _)),
    assertz(resultado(Host, Prueba, Valor)).

% Borra todas las observaciones y estados dinámicos (la topología permanece)
reiniciar_estados :-
    retractall(estado_enlace(_, _, _)),
    retractall(resultado(_, _, _)).

validar_opcion(Dominio, Valor, Permitidos) :-
    (   memberchk(Valor, Permitidos)
    ->  true
    ;   throw(error(domain_error(Dominio, Valor), _))
    ).
