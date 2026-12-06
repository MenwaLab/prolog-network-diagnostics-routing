:- encoding(utf8).
% Este archivo cuenta con las pruebas automáticas del núcleo Prolog usando PlUnit.

% Ejecutar desde la raíz del repositorio:
%   swipl -q -s tests/pruebas.pl -g run_tests -t halt

:- use_module(library(plunit)).
:- use_module('../prolog/conocimientos_red').
:- use_module('../prolog/rutas').
:- use_module('../prolog/diagnostico').
:- use_module('../prolog/consultas').
:- use_module('../prolog/pruebas_ejemplo').

fallas(Host, Lista) :-
    findall(Falla-Nivel, diagnostico(Host, Falla, Nivel, _), Lista).

tiene_falla(Host, Falla) :-
    diagnostico(Host, Falla, _, _).

% Base de conocimiento y actualización dinámica
:- begin_tests(base_conocimiento).

test(enlaces_con_extremos_declarados,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    forall(enlace(A, B, _), (dispositivo(A, _), dispositivo(B, _))).

test(costes_enteros_positivos,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    forall(enlace(_, _, Coste), (integer(Coste), Coste > 0)).

test(conexion_bidireccional,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    conexion(r1, r2, 2),
    conexion(r2, r1, 2).

test(registrar_enlace_caido_en_ambos_sentidos,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r2, r1, caido),
    enlace_caido(r1, r2),
    enlace_caido(r2, r1),
    \+ enlace_activo(r1, r2, _).

test(recuperar_enlace,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r1, r2, caido),
    registrar_estado_enlace(r1, r2, activo),
    \+ enlace_caido(r1, r2),
    enlaces_caidos([]).

test(rechazar_enlace_inexistente,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(enlace, _), _))]) :-
    registrar_estado_enlace(pc1, dns1, caido).

test(rechazar_estado_desconocido,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(domain_error(estado, _), _))]) :-
    registrar_estado_enlace(r1, r2, roto).

test(rechazar_host_que_no_es_computadora,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(computadora, _), _))]) :-
    registrar_resultado(r1, ping_gateway, correcto).

test(rechazar_prueba_desconocida,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(domain_error(prueba, _), _))]) :-
    registrar_resultado(pc1, prueba_inexistente, correcto).

test(rechazar_valor_no_permitido_para_esa_prueba,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(domain_error(valor, _), _))]) :-
    registrar_resultado(pc1, consulta_dns, dudoso).

test(reemplazar_resultado_anterior,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, consulta_dns, fallido),
    registrar_resultado(pc1, consulta_dns, correcto),
    findall(Valor, resultado(pc1, consulta_dns, Valor), [correcto]).

test(catalogo_contiene_pruebas_ampliadas,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    pruebas_validas(Pruebas),
    memberchk(calidad_wifi, Pruebas),
    memberchk(handshake_tls, Pruebas),
    memberchk(asignacion_ipv6, Pruebas),
    valores_validos(estado_enlace_fisico, [up, down]).

:- end_tests(base_conocimiento).

% Búsqueda de rutas y planificación de contingencia
:- begin_tests(rutas).

test(mejor_ruta_en_red_sana,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    mejor_ruta(r1, dns1, Camino, Coste),
    assertion(Camino == [r1, r2, dns1]),
    assertion(Coste =:= 5).

test(todas_las_rutas_ordenadas_por_coste,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    todas_las_rutas(r1, dns1, Lista),
    assertion(Lista == [5-[r1, r2, dns1], 6-[r1, r3, r2, dns1]]).

test(reencaminar_si_falla_el_enlace_directo,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r1, r2, caido),
    mejor_ruta(r1, dns1, Camino, Coste),
    assertion(Camino == [r1, r3, r2, dns1]),
    assertion(Coste =:= 6).

test(sin_ruta_si_falla_el_enlace_al_servidor,
     [setup(reiniciar_estados), cleanup(reiniciar_estados), fail]) :-
    registrar_estado_enlace(r2, dns1, caido),
    mejor_ruta(r1, dns1, _, _).

test(ruta_a_mismo_dispositivo,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    mejor_ruta(r1, r1, Camino, Coste),
    assertion(Camino == [r1]),
    assertion(Coste =:= 0).

test(caminos_sin_nodos_repetidos,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    forall(ruta(pc1, dns1, Camino, _),
           (sort(Camino, SinDuplicados), length(Camino, N),
            length(SinDuplicados, N))).

test(coste_calculado_coincide_con_el_camino,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    forall(ruta(pc1, dns1, Camino, Coste), costo_camino(Camino, Coste)).

test(plan_sin_afectacion,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    plan_contingencia(r1, dns1, Estado, Base, CosteBase, Actual, CosteActual),
    assertion(Estado == sin_afectacion),
    assertion(Base == Actual),
    assertion(CosteBase =:= CosteActual).

test(plan_reencaminado,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r1, r2, caido),
    plan_contingencia(r1, dns1, Estado, Base, CosteBase, Actual, CosteActual),
    assertion(Estado == reencaminada),
    assertion(Base == [r1, r2, dns1]),
    assertion(CosteBase =:= 5),
    assertion(Actual == [r1, r3, r2, dns1]),
    assertion(CosteActual =:= 6).

test(plan_sin_alternativa,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r2, dns1, caido),
    plan_contingencia(r1, dns1, Estado, _, _, Actual, _),
    assertion(Estado == sin_ruta),
    assertion(Actual == []).

:- end_tests(rutas).

% Diagnósticos: un test por regla o grupo de reglas relacionadas
:- begin_tests(diagnostico).

test(sin_pruebas_no_se_deduce_falla,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    fallas(pc1, Lista),
    assertion(Lista == []).

test(diagnostico_loopback_fallido,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, fallido),
    diagnostico(pc1, posible_problema_pila_tcp_ip_local,
                posible, Evidencias),
    assertion(Evidencias == [ping_loopback_fallido]).

test(loopback_correcto_no_diagnostica_fallo_local,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, correcto),
    \+ tiene_falla(pc1, posible_problema_pila_tcp_ip_local).

% Capa Física
test(diagnostico_falla_fisica,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, correcto),
    registrar_resultado(pc1, ping_propia_ip, fallido),
    registrar_resultado(pc1, estado_enlace_fisico, down),
    tiene_falla(pc1, falla_fisica_enlace),
    \+ tiene_falla(pc1, interfaz_red_caida).

test(diagnostico_interfaz_caida,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, correcto),
    registrar_resultado(pc1, estado_enlace_fisico, down),
    tiene_falla(pc1, interfaz_red_caida).

test(diagnostico_wifi_debil,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, calidad_wifi, mala),
    registrar_resultado(pc1, perdida_paquetes, alta),
    tiene_falla(pc1, senal_wifi_debil).

test(diagnostico_interferencia_wifi,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, calidad_wifi, regular),
    registrar_resultado(pc1, throughput, variable),
    tiene_falla(pc1, interferencia_wifi).

test(diagnostico_nodo_oculto_wifi,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, calidad_wifi, buena),
    registrar_resultado(pc1, colisiones_wifi, detectadas),
    tiene_falla(pc1, nodo_oculto_wifi).

% Capa Enlace
test(diagnostico_arp_no_resuelve,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_gateway, fallido),
    registrar_resultado(pc1, arp_resolucion, fallida),
    tiene_falla(pc1, arp_no_resuelve).

test(diagnostico_ip_duplicada,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_propia_ip, intermitente),
    registrar_resultado(pc1, arp_conflicto, detectado),
    tiene_falla(pc1, posible_ip_duplicada).

test(diagnostico_bucle_capa2,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, latencia, alta),
    registrar_resultado(pc1, perdida_paquetes, alta),
    registrar_resultado(pc1, deteccion_bucle, positivo),
    tiene_falla(pc1, bucle_capa2).

test(diagnostico_vlan,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, estado_enlace_fisico, up),
    registrar_resultado(pc1, ping_vecino_local, fallido),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, problema_vlan).

test(diagnostico_duplex,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, estado_enlace_fisico, up),
    registrar_resultado(pc1, colisiones, detectadas),
    registrar_resultado(pc1, throughput, bajo),
    tiene_falla(pc1, duplex_mismatch).

% Capa Red
test(diagnostico_interrupcion_gateway,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(sw1, r1, caido),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, interrupcion_hacia_gateway).

test(diagnostico_interrupcion_servidor,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(r2, dns1, caido),
    registrar_resultado(pc1, ping_servidor, fallido),
    tiene_falla(pc1, interrupcion_hacia_servidor).

test(diagnosticos_posibles_gateway,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, valida),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, posible_problema_gateway),
    tiene_falla(pc1, posible_problema_configuracion_ip).

test(diagnostico_enrutamiento_externo,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_gateway, correcto),
    registrar_resultado(pc1, ping_ip_externa, fallido),
    tiene_falla(pc1, posible_problema_enrutamiento_externo).

test(diagnostico_dhcp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, apipa),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, dhcp_fallido).

test(diagnostico_sin_ip,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, sin_ip),
    tiene_falla(pc1, sin_direccion_ip).

test(diagnostico_configuracion_ip,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, valida),
    registrar_resultado(pc1, ping_propia_ip, correcto),
    registrar_resultado(pc1, ping_vecino_local, fallido),
    tiene_falla(pc1, configuracion_ip_incorrecta).

test(diagnostico_mascara_subred,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, valida),
    registrar_resultado(pc1, vecino_remoto_en_subred, detectado),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, mascara_subred_incorrecta).

test(diagnostico_puerta_enlace_incorrecta,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ip, valida),
    registrar_resultado(pc1, ping_vecino_local, correcto),
    registrar_resultado(pc1, ping_gateway, fallido),
    tiene_falla(pc1, puerta_enlace_incorrecta).

test(diagnostico_mtu_camino,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_paquete_pequeno, correcto),
    registrar_resultado(pc1, ping_paquete_grande, fallido),
    registrar_resultado(pc1, icmp_fragmentation, recibido),
    tiene_falla(pc1, mtu_camino_excedida).

test(diagnostico_icmp_bloqueado,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, fallido),
    registrar_resultado(pc1, conexion_tcp, correcta),
    tiene_falla(pc1, icmp_bloqueado).

test(diagnostico_bucle_enrutamiento,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, traceroute, bucle),
    registrar_resultado(pc1, ttl, excedido),
    tiene_falla(pc1, bucle_enrutamiento).

test(diagnostico_traceroute_incompleto,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, traceroute, incompleto),
    tiene_falla(pc1, traceroute_incompleto).

% Capa Transporte
test(diagnostico_puerto_tcp_rechazado,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, conexion_tcp, rechazada),
    tiene_falla(pc1, puerto_tcp_rechazado).

test(diagnostico_handshake_tcp_timeout,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, conexion_tcp, timeout),
    tiene_falla(pc1, handshake_tcp_filtrado).

test(diagnostico_mtu_tcp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, transferencia_grande, fallido),
    registrar_resultado(pc1, prueba_mtu, fallido),
    tiene_falla(pc1, problema_mtu_tcp).

test(diagnostico_ventana_tcp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, throughput, bajo),
    registrar_resultado(pc1, rtt, alto),
    tiene_falla(pc1, ventana_tcp_insuficiente).

% Capa Aplicación
test(diagnostico_dns_confirmado,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, consulta_dns, fallido),
    tiene_falla(pc1, problema_dns),
    diagnostico(pc1, problema_dns, confirmado, Evidencias),
    assertion(Evidencias == [conectividad_ip_correcta, resolucion_dns_fallida]).

test(diagnostico_dns_lento,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, consulta_dns, lento),
    tiene_falla(pc1, dns_lento).

test(diagnostico_tls,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, handshake_tls, fallido),
    tiene_falla(pc1, problema_handshake_tls).

test(diagnostico_http_4xx,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, respuesta_http, error_4xx),
    tiene_falla(pc1, error_cliente_http).

test(diagnostico_http_5xx,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, respuesta_http, error_5xx),
    tiene_falla(pc1, error_servidor_http).

test(diagnostico_http_timeout,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, conexion_tcp, correcta),
    registrar_resultado(pc1, respuesta_http, timeout),
    tiene_falla(pc1, servidor_web_sin_respuesta).

test(diagnostico_servidor,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, ping_servidor, fallido),
    tiene_falla(pc1, posible_problema_servidor).

test(diagnostico_smtp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, conexion_smtp, fallida),
    tiene_falla(pc1, problema_servidor_correo).

test(diagnostico_ntp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, sincronizacion_ntp, fallida),
    tiene_falla(pc1, problema_sincronizacion_hora).

% IPv6
test(diagnostico_slaac,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, asignacion_ipv6, ausente),
    tiene_falla(pc1, slaac_fallido).

test(diagnostico_ipv6_duplicada,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, dad, conflicto),
    tiene_falla(pc1, ipv6_duplicada).

test(diagnostico_ndp,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, asignacion_ipv6, valida),
    registrar_resultado(pc1, ping_vecino_ipv6, fallido),
    tiene_falla(pc1, ndp_fallido).

% Seguridad
test(diagnostico_arp_spoofing,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, arp_gateway_mac, cambiada),
    registrar_resultado(pc1, trafico_anomalo, detectado),
    tiene_falla(pc1, posible_arp_spoofing).

test(diagnostico_vpn,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, tunel_vpn, establecido),
    registrar_resultado(pc1, ping_red_corporativa, fallido),
    tiene_falla(pc1, vpn_mal_configurada).

test(diagnostico_firewall_salida,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_gateway, correcto),
    registrar_resultado(pc1, conexion_tcp, timeout),
    tiene_falla(pc1, firewall_bloquea_salida).

% Clasificación e inspección de reglas
test(filtrar_diagnosticos_por_capa,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_ip_externa, correcto),
    registrar_resultado(pc1, consulta_dns, fallido),
    diagnosticos_por_capa(pc1, aplicacion, Lista),
    memberchk(f(problema_dns, confirmado,
                [conectividad_ip_correcta, resolucion_dns_fallida]), Lista),
    diagnosticos_por_capa(pc1, fisica, ListaFisica),
    assertion(ListaFisica == []).

test(todas_las_reglas_tienen_capa,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    reglas_diagnostico(Reglas),
    forall(member(regla(Cabeza, _), Reglas),
           (arg(2, Cabeza, Falla), capa_diagnostico(Falla, _))).

test(inspeccion_metaprogramatica_de_reglas,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    reglas_diagnostico(Reglas),
    length(Reglas, Cantidad),
    assertion(Cantidad >= 40),
    once(member(regla(Cabeza, _), Reglas)),
    functor(Cabeza, diagnostico, 4).

:- end_tests(diagnostico).

% Cargas de ejemplo
:- begin_tests(pruebas_ejemplo).

test(escenario_sano_no_genera_diagnosticos,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    cargar_caso(sano),
    fallas(pc1, Lista),
    assertion(Lista == []).

test(escenario_dns_genera_diagnostico,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    cargar_caso(dns),
    tiene_falla(pc1, problema_dns).

test(escenario_dhcp_genera_diagnostico,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    cargar_caso(dhcp),
    tiene_falla(pc1, dhcp_fallido).

test(escenario_enlace_caido_genera_diagnostico,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    cargar_caso(enlace_caido),
    tiene_falla(pc1, interrupcion_hacia_gateway),
    \+ tiene_falla(pc1, puerta_enlace_incorrecta).

test(rechazar_escenario_desconocido,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(domain_error(caso_ejemplo, _), _))]) :-
    cargar_caso(caso_inexistente).

:- end_tests(pruebas_ejemplo).

% API consumida por Python
:- begin_tests(api).

test(api_observaciones_devuelve_las_pruebas_registradas,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_registrar_resultado("pc1", "calidad_wifi", "regular"),
    api_registrar_resultado("pc1", "throughput", "variable"),
    api_observaciones("pc1", Lista),
    assertion(Lista ==
        [[calidad_wifi, regular],
         [throughput, variable]]).

test(api_dispositivos_devuelve_la_base,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_dispositivos(Lista),
    memberchk([pc1, computadora], Lista),
    length(Lista, 6).

test(api_ruta_acepta_cadenas,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_mejor_ruta("r1", "dns1", Camino, Coste),
    assertion(Camino == [r1, r2, dns1]),
    assertion(Coste =:= 5).

test(api_catalogo_de_pruebas,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_catalogo_pruebas(Lista),
    memberchk([calidad_wifi, [buena, regular, mala]], Lista),
    memberchk([handshake_tls, [correcto, fallido]], Lista).

test(api_capas_de_diagnostico,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_capas_diagnostico(Capas),
    assertion(Capas == [fisica, enlace, red, transporte, aplicacion, ipv6, seguridad]).

test(api_diagnostico_filtrado_por_capa,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_registrar_resultado("pc1", "ping_ip_externa", "correcto"),
    api_registrar_resultado("pc1", "consulta_dns", "fallido"),
    api_diagnosticar_por_capa("pc1", "aplicacion", Lista),
    memberchk([problema_dns, confirmado,
               [conectividad_ip_correcta, resolucion_dns_fallida]], Lista).

test(api_rechaza_inyeccion_en_dispositivo,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(dispositivo, _), _))]) :-
    api_mejor_ruta("pc1); halt(", "dns1", _, _).

test(api_rechaza_prueba_no_permitida,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(prueba, _), _))]) :-
    api_registrar_resultado("pc1", "prueba_falsa", "correcto").

test(api_rechaza_valor_incompatible_con_prueba,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(valor, _), _))]) :-
    api_registrar_resultado("pc1", "consulta_dns", "buena").

test(api_casos_ejemplo_devuelve_los_once_escenarios,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_casos_ejemplo(Casos),
    assertion(Casos == [sano, dns, dhcp, mtu, enlace_caido, wifi, tcp, tls,
                        http_5xx, ipv6_duplicada, arp_spoofing]).

test(api_cargar_escenario_dns,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_cargar_caso("dns"),
    diagnostico(pc1, problema_dns, confirmado, _).

test(api_cargar_escenario_desconocido_se_rechaza,
     [setup(reiniciar_estados), cleanup(reiniciar_estados),
      throws(error(existence_error(caso_ejemplo, _), _))]) :-
    api_cargar_caso("escenario_falso").

test(api_reiniciar_limpia_datos_dinamicos,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    api_registrar_estado_enlace("r1", "r2", "caido"),
    api_registrar_resultado("pc1", "consulta_dns", "fallido"),
    api_reiniciar,
    enlaces_caidos([]),
    \+ resultado(_, _, _).

test(loopback_correcto_no_deduce_falla,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, correcto),
    fallas(pc1, Lista),
    assertion(Lista == []).

test(loopback_fallido_no_se_confunde_con_falla_fisica,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, ping_loopback, fallido),
    \+ tiene_falla(pc1, falla_fisica_enlace).

test(dad_sin_conflicto_no_diagnostica_ipv6_duplicada,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, dad, sin_conflicto),
    \+ tiene_falla(pc1, ipv6_duplicada).

test(actualizar_dad_elimina_conflicto_anterior,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, dad, conflicto),
    tiene_falla(pc1, ipv6_duplicada),
    registrar_resultado(pc1, dad, sin_conflicto),
    \+ tiene_falla(pc1, ipv6_duplicada).

test(throughput_variable_sin_calidad_wifi_regular_no_diagnostica,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, throughput, variable),
    \+ tiene_falla(pc1, interferencia_wifi).

test(throughput_variable_con_wifi_regular_diagnostica,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_resultado(pc1, calidad_wifi, regular),
    registrar_resultado(pc1, throughput, variable),
    tiene_falla(pc1, interferencia_wifi).

test(ruta_pc1_a_si_mismo,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    mejor_ruta(pc1, pc1, Camino, Coste),
    assertion(Camino == [pc1]),
    assertion(Coste =:= 0).
:- end_tests(api).

test(pc1_a_r3_sin_ruta_activa,
     [setup(reiniciar_estados), cleanup(reiniciar_estados)]) :-
    registrar_estado_enlace(sw1, r1, caido),
    registrar_estado_enlace(r1, r2, caido),
    registrar_estado_enlace(r3, r2, caido),
    registrar_estado_enlace(r2, dns1, caido),
    plan_contingencia(pc1, r3, Estado, Base, CosteBase, Actual, _),
    assertion(Estado == sin_ruta),
    assertion(Base == [pc1, sw1, r1, r3]),
    assertion(CosteBase =:= 5),
    assertion(Actual == []).