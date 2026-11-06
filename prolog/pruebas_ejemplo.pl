:- encoding(utf8).
% ============================================================================
% Archivo : prolog/pruebas_ejemplo.pl
% Función : carga una línea base simulada y escenarios de diagnóstico.
%
% No declara hechos resultado/3 estáticos en este módulo. Usa el predicado
% registrar_resultado/3, que actualiza la base dinámica de conocimientos_red.
% La topología (pc1, r1, enlaces, puerta de enlace) ya está definida allí.
% ============================================================================

:- module(pruebas_ejemplo,
          [ cargar_pruebas_sanas/0,
            cargar_caso/1,
            casos_disponibles/1
          ]).

:- use_module(conocimientos_red).
:- use_module(library(apply)).

casos_disponibles([sano, dns, dhcp, mtu, enlace_caido, wifi, tcp, tls,
                   http_5xx, ipv6_duplicada, arp_spoofing]).

% cargar_pruebas_sanas/0 deja una base coherente de observaciones saludables.
% Los estados de los enlaces se limpian; por defecto todos están disponibles.
cargar_pruebas_sanas :-
    reiniciar_estados,
    maplist(registrar_observacion_sana,
            [ ping_loopback-correcto,
              ping_propia_ip-correcto,
              estado_enlace_fisico-up,
              calidad_wifi-buena,
              perdida_paquetes-baja,
              throughput-alto,
              colisiones_wifi-ninguna,
              ping_gateway-correcto,
              arp_resolucion-correcta,
              arp_conflicto-no_detectado,
              ping_vecino_local-correcto,
              vecino_remoto_en_subred-no_detectado,
              latencia-baja,
              deteccion_bucle-negativo,
              colisiones-ninguna,
              asignacion_ip-valida,
              ping_ip_externa-correcto,
              ping_servidor-correcto,
              ping_paquete_pequeno-correcto,
              ping_paquete_grande-correcto,
              icmp_fragmentation-no_recibido,
              traceroute-completa,
              ttl-normal,
              conexion_tcp-correcta,
              transferencia_grande-correcta,
              prueba_mtu-correcto,
              rtt-bajo,
              consulta_dns-correcto,
              handshake_tls-correcto,
              respuesta_http-correcta,
              conexion_smtp-correcta,
              sincronizacion_ntp-correcta,
              asignacion_ipv6-valida,
              ping_vecino_ipv6-correcto,
              dad-sin_conflicto,
              arp_gateway_mac-estable,
              trafico_anomalo-no_detectado,
              tunel_vpn-no_aplica,
              ping_red_corporativa-no_aplica
            ]).

registrar_observacion_sana(Prueba-Valor) :-
    registrar_resultado(pc1, Prueba, Valor).

% Cada escenario primero carga la base sana y luego sustituye solo los hechos
% que cambian. registrar_resultado/3 elimina el valor previo de esa prueba.
cargar_caso(Caso) :-
    casos_disponibles(Casos),
    (   memberchk(Caso, Casos)
    ->  aplicar_caso(Caso)
    ;   throw(error(domain_error(caso_ejemplo, Caso), _))
    ).

aplicar_caso(sano) :-
    cargar_pruebas_sanas.

aplicar_caso(dns) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, consulta_dns, fallido).

aplicar_caso(dhcp) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, asignacion_ip, apipa),
    registrar_resultado(pc1, ping_gateway, fallido).

aplicar_caso(mtu) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, ping_paquete_grande, fallido),
    registrar_resultado(pc1, icmp_fragmentation, recibido).

aplicar_caso(enlace_caido) :-
    cargar_pruebas_sanas,
    registrar_estado_enlace(sw1, r1, caido),
    registrar_resultado(pc1, ping_gateway, fallido).

aplicar_caso(wifi) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, calidad_wifi, mala),
    registrar_resultado(pc1, perdida_paquetes, alta).

aplicar_caso(tcp) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, conexion_tcp, timeout).

aplicar_caso(tls) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, handshake_tls, fallido).

aplicar_caso(http_5xx) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, respuesta_http, error_5xx).

aplicar_caso(ipv6_duplicada) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, dad, conflicto).

aplicar_caso(arp_spoofing) :-
    cargar_pruebas_sanas,
    registrar_resultado(pc1, arp_gateway_mac, cambiada),
    registrar_resultado(pc1, trafico_anomalo, detectado).
