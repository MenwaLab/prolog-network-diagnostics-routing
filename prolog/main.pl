:- encoding(utf8).
% Este archivo carga los módulos y una demostración desde terminal.

:- use_module(conocimientos_red).
:- use_module(rutas).
:- use_module(diagnostico).
:- use_module(consultas).
:- use_module(pruebas_ejemplo).

demo :-
    cargar_caso(dns),
    format("~n=== Diagnostico de ejemplo: DNS ===~n"),
    forall(
        diagnostico(pc1, Falla, Nivel, Evidencias),
        format("Diagnostico: ~w (~w)~nEvidencias: ~w~n", [Falla, Nivel, Evidencias])
    ),
    format("~n=== Ruta original: r1 -> dns1 ===~n"),
    mejor_ruta(r1, dns1, CaminoBase, CosteBase),
    format("Ruta: ~w | Coste: ~w~n", [CaminoBase, CosteBase]),
    format("~n=== Simulacion de caida del enlace r1-r2 ===~n"),
    registrar_estado_enlace(r1, r2, caido),
    plan_contingencia(r1, dns1, Estado,
                      CaminoOriginal, CosteOriginal,
                      CaminoActual, CosteActual),
    format("Estado: ~w~n", [Estado]),
    format("Ruta original: ~w | Coste: ~w~n", [CaminoOriginal, CosteOriginal]),
    format("Ruta actual:   ~w | Coste: ~w~n", [CaminoActual, CosteActual]),
    reiniciar_estados.