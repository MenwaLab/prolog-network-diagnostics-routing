:- encoding(utf8).
% Es el planificador de rutas sobre la topología de la red
% Enumera caminos simples (sin repetir nodos) y compara sus costes

:- module(rutas,
          [ ruta/4,
            ruta_topologica/4,
            todas_las_rutas/3,
            mejor_ruta/4,
            mejor_ruta_topologica/4,
            existe_ruta_activa/2,
            existe_ruta_topologica/2,
            costo_camino/2,
            camino_usa_enlace_caido/1,
            plan_contingencia/7
          ]).

:- use_module(conocimientos_red).

% salto(+Modo, ?A, ?B, ?Coste): selecciona qué enlaces se pueden recorrer
salto(activos, A, B, Coste) :-
    enlace_activo(A, B, Coste).
salto(topologia, A, B, Coste) :-
    conexion(A, B, Coste).

% ruta_interna(+Modo, +Origen, +Destino, -Camino, -Coste)
% Se valida que los extremos sean dispositivos conocidos
% El acumulador guarda los nodos visitados en orden inverso y se invierte al terminar el camino
ruta_interna(Modo, Origen, Destino, Camino, Coste) :-
    dispositivo(Origen, _),
    dispositivo(Destino, _),
    ruta_aux(Modo, Origen, Destino, [Origen], CaminoInverso, Coste),
    reverse(CaminoInverso, Camino).

% usa listas y recursividad para representar caminos
% Caso base: el nodo actual ya es el destino
ruta_aux(_, Destino, Destino, Visitados, Visitados, 0).

% Caso recursivo: avanzar por un enlace permitido hacia un nodo no visitado
% el coste se calcula al retornar de la recursión (la negación evita ciclos)
ruta_aux(Modo, Actual, Destino, Visitados, Camino, Coste) :-
    salto(Modo, Actual, Siguiente, CosteSalto),
    \+ memberchk(Siguiente, Visitados),
    ruta_aux(Modo, Siguiente, Destino, [Siguiente|Visitados], Camino, CosteResto),
    Coste is CosteSalto + CosteResto.

% Rutas que usan solo enlaces activos
ruta(Origen, Destino, Camino, Coste) :-
    ruta_interna(activos, Origen, Destino, Camino, Coste).

% Rutas de la topología original (ignorando temporalmente los estados)
ruta_topologica(Origen, Destino, Camino, Coste) :-
    ruta_interna(topologia, Origen, Destino, Camino, Coste).

% todas_las_rutas(+Origen, +Destino, -Lista)
% Lista contiene pares Coste-Camino ordenados ascendentemente por coste
todas_las_rutas(Origen, Destino, Ordenadas) :-
    findall(Coste-Camino,
            ruta(Origen, Destino, Camino, Coste),
            Pares),
    keysort(Pares, Ordenadas).

% La primera solución de la lista ordenada tiene coste mínimo
mejor_ruta(Origen, Destino, Camino, Coste) :-
    todas_las_rutas(Origen, Destino, [Coste-Camino|_]).

mejor_ruta_topologica(Origen, Destino, Camino, Coste) :-
    findall(C-Camino,
            ruta_topologica(Origen, Destino, Camino, C),
            Pares),
    keysort(Pares, [Coste-Camino|_]).

% El corte es verde: la consulta solo pregunta si existe al menos una ruta
existe_ruta_activa(Origen, Destino) :-
    ruta(Origen, Destino, _, _),
    !.

existe_ruta_topologica(Origen, Destino) :-
    ruta_topologica(Origen, Destino, _, _),
    !.

% Calcula el coste de un camino ya especificado usando la topología original
costo_camino([_], 0).
costo_camino([A, B|Resto], Coste) :-
    conexion(A, B, CosteEnlace),
    costo_camino([B|Resto], CosteResto),
    Coste is CosteEnlace + CosteResto.

% Tiene éxito si alguno de los enlaces consecutivos del camino está caído
camino_usa_enlace_caido([A, B|_]) :-
    enlace_caido(A, B).
camino_usa_enlace_caido([_, B|Resto]) :-
    camino_usa_enlace_caido([B|Resto]).

% plan_contingencia(+Origen, +Destino, -Estado, -CaminoBase, -CosteBase, -CaminoActual, -CosteActual)

% Estados posibles:
%   sin_afectacion : la mejor ruta topológica sigue disponible
%   reencaminada   : la ruta base está afectada y existe una alternativa
%   sin_ruta       : la ruta base está afectada y no queda alternativa
plan_contingencia(Origen, Destino, Estado,
                  CaminoBase, CosteBase, CaminoActual, CosteActual) :-
    mejor_ruta_topologica(Origen, Destino, CaminoBase, CosteBase),
    (   camino_usa_enlace_caido(CaminoBase)
    ->  (   mejor_ruta(Origen, Destino, CaminoActual, CosteActual)
        ->  Estado = reencaminada
        ;   Estado = sin_ruta,
            CaminoActual = [],
            CosteActual = 0
        )
    ;   Estado = sin_afectacion,
        CaminoActual = CaminoBase,
        CosteActual = CosteBase
    ).
