:- encoding(utf8).
% Este es el sistema experto para diagnosticar problemas de conectividad

% Organización por capas del modelo TCP/IP:
%   - Física, enlace, red, transporte y aplicación.
%   - IPv6 y seguridad/middleboxes como áreas transversales.

% Las reglas deducen conclusiones a partir de observaciones registradas en conocimientos_red.pl
% Los niveles son etiquetas lógicas de este prototipo

:- module(diagnostico,
          [ diagnostico/4,
            diagnosticos/2,
            diagnosticos_por_capa/3,
            capa_diagnostico/2,
            capas_diagnostico/1,
            reglas_diagnostico/1
          ]).

:- use_module(conocimientos_red).
:- use_module(rutas).

% 1. Auxiliares
gateway_no_responde_con_ruta(Host) :-
    resultado(Host, ping_gateway, fallido),
    resultado(Host, asignacion_ip, valida),
    puerta_enlace(Host, Gateway),
    existe_ruta_activa(Host, Gateway).


% 2. CAPA FÍSICA

%  2.1 La interfaz/enlace físico está caída y el loopback sigue funcionando:
diagnostico(Host, falla_fisica_enlace, confirmado,
            [ping_loopback_correcto,
             ping_propia_ip_fallido,
             estado_enlace_fisico_down]) :-
    resultado(Host, ping_loopback, correcto),
    resultado(Host, ping_propia_ip, fallido),
    resultado(Host, estado_enlace_fisico, down).

% 2.2 La interfaz figura down aunque el SO responda al loopback
diagnostico(Host, interfaz_red_caida, confirmado,
            [estado_enlace_fisico_down, ping_loopback_correcto]) :-
    resultado(Host, estado_enlace_fisico, down),
    resultado(Host, ping_loopback, correcto),
    \+ resultado(Host, ping_propia_ip, fallido).

% 2.3 Señal Wi-Fi deficiente y de pérdida de paquetes:
diagnostico(Host, senal_wifi_debil, posible,
            [calidad_wifi_mala, perdida_paquetes_alta]) :-
    resultado(Host, calidad_wifi, mala),
    resultado(Host, perdida_paquetes, alta).

% 2.4 Calidad variable y rendimiento variable: compatible con interferencia
diagnostico(Host, interferencia_wifi, posible,
            [calidad_wifi_regular, throughput_variable]) :-
    resultado(Host, calidad_wifi, regular),
    resultado(Host, throughput, variable).

% 2.5 Señal buena con colisiones: compatible con un problema de nodo oculto
diagnostico(Host, nodo_oculto_wifi, posible,
            [calidad_wifi_buena, colisiones_wifi_detectadas]) :-
    resultado(Host, calidad_wifi, buena),
    resultado(Host, colisiones_wifi, detectadas).

% 3. CAPA DE ENLACE

% 3.1 No se resuelve la dirección MAC del gateway con ARP:
diagnostico(Host, arp_no_resuelve, posible,
            [ping_gateway_fallido, arp_resolucion_fallida]) :-
    resultado(Host, ping_gateway, fallido),
    resultado(Host, arp_resolucion, fallida).

% 3.2 Hay indicios de una dirección IPv4 duplicada:
diagnostico(Host, posible_ip_duplicada, posible,
            [ping_propia_ip_intermitente, arp_conflicto_detectado]) :-
    resultado(Host, ping_propia_ip, intermitente),
    resultado(Host, arp_conflicto, detectado).

% 3.3 Indicadores compatibles con un bucle de capa 2:
diagnostico(Host, bucle_capa2, posible,
            [latencia_alta, perdida_paquetes_alta, deteccion_bucle_positiva]) :-
    resultado(Host, latencia, alta),
    resultado(Host, perdida_paquetes, alta),
    resultado(Host, deteccion_bucle, positivo).

% 3.4 Enlace físico activo, pero el vecino local y el gateway no responden:
diagnostico(Host, problema_vlan, posible,
            [ping_vecino_local_fallido,
             ping_gateway_fallido,
             estado_enlace_fisico_up]) :-
    resultado(Host, estado_enlace_fisico, up),
    resultado(Host, ping_vecino_local, fallido),
    resultado(Host, ping_gateway, fallido).

% 3.5 Colisiones observadas con enlace activo: indicio, no confirmación,
% de una negociación dúplex incorrecta u otro problema de enlace:
diagnostico(Host, duplex_mismatch, posible,
            [estado_enlace_fisico_up, colisiones_detectadas, throughput_bajo]) :-
    resultado(Host, estado_enlace_fisico, up),
    resultado(Host, colisiones, detectadas),
    resultado(Host, throughput, bajo).

% 4. CAPA DE RED
% 4.0 Un fallo de loopback puede indicar un problema en la pila TCP/IP local.
% No demuestra por sí solo una avería física, porque también puede existir
% un bloqueo de ICMP u otro problema de configuración local

diagnostico(Host, posible_problema_pila_tcp_ip_local, posible,
            [ping_loopback_fallido]) :-
    resultado(Host, ping_loopback, fallido).

% 4.1 La ruta al gateway existe en la topología, pero no está activa:
diagnostico(Host, interrupcion_hacia_gateway, confirmado,
            [ping_gateway_fallido,
             sin_ruta_activa_al_gateway,
             ruta_existente_en_topologia]) :-
    resultado(Host, ping_gateway, fallido),
    puerta_enlace(Host, Gateway),
    \+ existe_ruta_activa(Host, Gateway),
    existe_ruta_topologica(Host, Gateway).

% 4.2 No hay ruta activa al servidor (aunque sí existe en la topología):
diagnostico(Host, interrupcion_hacia_servidor, confirmado,
            [ping_servidor_fallido,
             sin_ruta_activa_al_servidor,
             ruta_existente_en_topologia]) :-
    resultado(Host, ping_servidor, fallido),
    dispositivo(Servidor, Tipo),
    tipo_servidor(Tipo),
    \+ existe_ruta_activa(Host, Servidor),
    existe_ruta_topologica(Host, Servidor).

% 4.3 La ruta al gateway está activa, pero el ping no responde
% Las reglas conservan ambas hipótesis porque las observaciones no distinguen la causa
diagnostico(Host, posible_problema_gateway, posible,
            [ping_gateway_fallido, ruta_activa_al_gateway]) :-
    gateway_no_responde_con_ruta(Host).

diagnostico(Host, posible_problema_configuracion_ip, posible,
            [ping_gateway_fallido, ruta_activa_al_gateway]) :-
    gateway_no_responde_con_ruta(Host).

% 4.4 El gateway responde, pero una dirección IP externa no es alcanzable:
diagnostico(Host, posible_problema_enrutamiento_externo, posible,
            [gateway_alcanzable, ip_externa_inalcanzable]) :-
    resultado(Host, ping_gateway, correcto),
    resultado(Host, ping_ip_externa, fallido).

% 4.5 La dirección APIPA es compatible con un fallo de DHCP:
diagnostico(Host, dhcp_fallido, posible,
            [asignacion_ip_apipa, ping_gateway_fallido]) :-
    resultado(Host, asignacion_ip, apipa),
    resultado(Host, ping_gateway, fallido).

% 4.6 No se ha asignado una dirección IP al host:
diagnostico(Host, sin_direccion_ip, confirmado,
            [asignacion_ip_ausente]) :-
    resultado(Host, asignacion_ip, sin_ip).

% 4.7 La IP propia responde, pero no se alcanza un vecino local:
diagnostico(Host, configuracion_ip_incorrecta, posible,
            [ip_asignada,
             ping_propia_ip_correcto,
             ping_vecino_local_fallido]) :-
    resultado(Host, asignacion_ip, valida),
    resultado(Host, ping_propia_ip, correcto),
    resultado(Host, ping_vecino_local, fallido).

% 4.8 Se clasifica como posible máscara incorrecta solo cuando hay además
% evidencia explícita de que un destino remoto fue tratado como local.
% Evita duplicar exactamente la regla anterior
diagnostico(Host, mascara_subred_incorrecta, posible,
            [ip_asignada,
             vecino_remoto_tratado_como_local,
             ping_gateway_fallido]) :-
    resultado(Host, asignacion_ip, valida),
    resultado(Host, vecino_remoto_en_subred, detectado),
    resultado(Host, ping_gateway, fallido).

% 4.9 Vecinos locales accesibles, pero el gateway no responde aun cuando
% existe una ruta activa hacia él. Si la ruta está caída, se informa la
% interrupción de conectividad y no se atribuye al gateway.

diagnostico(Host, puerta_enlace_incorrecta, posible,
            [ip_asignada,
             ping_vecino_local_correcto,
             ping_gateway_fallido,
             ruta_activa_al_gateway]) :-

    resultado(Host, ping_vecino_local, correcto),
    gateway_no_responde_con_ruta(Host).

% 4.10 El paquete grande falla y se recibió un ICMP de fragmentación necesaria.
% Esto indica una limitación de MTU del camino; no prueba por sí solo que PMTUD
% esté roto porque el mensaje ICMP comunica el límite.
diagnostico(Host, mtu_camino_excedida, posible,
            [ping_paquete_pequeno_correcto,
             ping_paquete_grande_fallido,
             icmp_fragmentation_needed_recibido]) :-
    resultado(Host, ping_paquete_pequeno, correcto),
    resultado(Host, ping_paquete_grande, fallido),
    resultado(Host, icmp_fragmentation, recibido).

% 4.11 Ping externo falla, pero una conexión TCP funciona: posible filtrado ICMP:
diagnostico(Host, icmp_bloqueado, posible,
            [ping_fallido, conexion_tcp_correcta]) :-
    resultado(Host, ping_ip_externa, fallido),
    resultado(Host, conexion_tcp, correcta).

% 4.12 Traceroute y TTL indican un posible bucle de encaminamiento:
diagnostico(Host, bucle_enrutamiento, posible,
            [traceroute_bucle, ttl_excedido]) :-
    resultado(Host, traceroute, bucle),
    resultado(Host, ttl, excedido).

% 4.13 La dirección responde, pero traceroute no completa el recorrido
diagnostico(Host, traceroute_incompleto, posible,
            [ping_ip_externa_correcto, traceroute_incompleto]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, traceroute, incompleto).

%  5. CAPA DE TRANSPORTE

% 5.1 Un rechazo TCP puede significar puerto cerrado o filtrado activo.
% no es suficiente para asegurar que el firewall sea el responsable
diagnostico(Host, puerto_tcp_rechazado, posible,
            [ping_ip_correcto, conexion_tcp_rechazada]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, conexion_tcp, rechazada).

% 5.2 Un timeout TCP es compatible con filtrado silencioso o falta de respuesta
diagnostico(Host, handshake_tcp_filtrado, posible,
            [ping_ip_correcto, conexion_tcp_timeout]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, conexion_tcp, timeout).

% 5.3 La conexión se establece, pero falla una transferencia grande
%     y la prueba de MTU también falla: compatible con un problema de MTU en TCP.
diagnostico(Host, problema_mtu_tcp, posible,
            [conexion_tcp_correcta,
             transferencia_grande_fallida,
             mtu_insuficiente]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, transferencia_grande, fallido),
    resultado(Host, prueba_mtu, fallido).

% 5.4 Throughput bajo y RTT alto pueden limitar el rendimiento TCP
diagnostico(Host, ventana_tcp_insuficiente, posible,
            [conexion_tcp_correcta, throughput_bajo, rtt_alto]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, throughput, bajo),
    resultado(Host, rtt, alto).

% 6. CAPA DE APLICACIÓN

% 6.1 La conectividad IP funciona, pero la consulta DNS falla
diagnostico(Host, problema_dns, confirmado,
            [conectividad_ip_correcta, resolucion_dns_fallida]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, consulta_dns, fallido).

% 6.2 La consulta DNS termina, pero con latencia alta
diagnostico(Host, dns_lento, posible,
            [conectividad_ip_correcta, resolucion_dns_lenta]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, consulta_dns, lento).

% 6.3 El handshake TLS falla. No atribuye la causa específicamente al
% certificado sin una prueba adicional del certificado.
diagnostico(Host, problema_handshake_tls, posible,
            [conexion_tcp_correcta, handshake_tls_fallido]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, handshake_tls, fallido).

% 6.4 Una respuesta HTTP 4xx indica rechazo asociado a solicitud/cliente
diagnostico(Host, error_cliente_http, confirmado,
            [conexion_tcp_correcta, respuesta_http_error_4xx]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, respuesta_http, error_4xx).

% 6.5 Una respuesta HTTP 5xx indica un error comunicado por el servidor
diagnostico(Host, error_servidor_http, confirmado,
            [conexion_tcp_correcta, respuesta_http_error_5xx]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, respuesta_http, error_5xx).

% 6.6 TCP funciona, pero la petición HTTP agota el tiempo de espera
diagnostico(Host, servidor_web_sin_respuesta, posible,
            [conexion_tcp_correcta, respuesta_http_timeout]) :-
    resultado(Host, conexion_tcp, correcta),
    resultado(Host, respuesta_http, timeout).

% 6.7 La IP externa responde, pero falla la prueba específica del servidor
diagnostico(Host, posible_problema_servidor, posible,
            [conectividad_ip_correcta, servidor_no_responde]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, ping_servidor, fallido).

% 6.8 La conectividad IP general funciona, pero la prueba SMTP falla
diagnostico(Host, problema_servidor_correo, posible,
            [conectividad_ip_correcta, conexion_smtp_fallida]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, conexion_smtp, fallida).

% 6.9 La sincronización NTP falla a pesar que la conectividad IP funciona
diagnostico(Host, problema_sincronizacion_hora, posible,
            [conectividad_ip_correcta, sincronizacion_ntp_fallida]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, sincronizacion_ntp, fallida).

% 7. IPv6

% 7.1 IPv4 funciona, pero no se ve una dirección IPv6 global
diagnostico(Host, slaac_fallido, posible,
            [ipv4_funcional, sin_direccion_ipv6_global]) :-
    resultado(Host, ping_ip_externa, correcto),
    resultado(Host, asignacion_ipv6, ausente).

% 7.2 DAD detecta un conflicto de dirección IPv6
diagnostico(Host, ipv6_duplicada, confirmado,
            [dad_conflicto_detectado]) :-
    resultado(Host, dad, conflicto).

% 7.3 La dirección IPv6 está configurada, pero el vecino no responde
diagnostico(Host, ndp_fallido, posible,
            [ipv6_configurada, ping_vecino_ipv6_fallido]) :-
    resultado(Host, asignacion_ipv6, valida),
    resultado(Host, ping_vecino_ipv6, fallido).

%  8. SEGURIDAD Y MIDDLEBOXES

% 8.1 Cambio inesperado de MAC del gateway y tráfico anómalo
diagnostico(Host, posible_arp_spoofing, posible,
            [arp_gateway_mac_cambiada, trafico_anomalo]) :-
    resultado(Host, arp_gateway_mac, cambiada),
    resultado(Host, trafico_anomalo, detectado).

% 8.2 La VPN está establecida, pero no se alcanza la red corporativa
diagnostico(Host, vpn_mal_configurada, posible,
            [tunel_vpn_establecido, ping_red_corporativa_fallido]) :-
    resultado(Host, tunel_vpn, establecido),
    resultado(Host, ping_red_corporativa, fallido).

% 8.3 Gateway accesible y timeout TCP externo: compatible con filtrado saliente
diagnostico(Host, firewall_bloquea_salida, posible,
            [ping_gateway_correcto, conexion_externa_timeout]) :-
    resultado(Host, ping_gateway, correcto),
    resultado(Host, conexion_tcp, timeout).

%  9. Clasificación por capa
capa_diagnostico(falla_fisica_enlace, fisica).
capa_diagnostico(interfaz_red_caida, fisica).
capa_diagnostico(senal_wifi_debil, fisica).
capa_diagnostico(interferencia_wifi, fisica).
capa_diagnostico(nodo_oculto_wifi, fisica).

capa_diagnostico(arp_no_resuelve, enlace).
capa_diagnostico(posible_ip_duplicada, enlace).
capa_diagnostico(bucle_capa2, enlace).
capa_diagnostico(problema_vlan, enlace).
capa_diagnostico(duplex_mismatch, enlace).

capa_diagnostico(interrupcion_hacia_gateway, red).
capa_diagnostico(interrupcion_hacia_servidor, red).
capa_diagnostico(posible_problema_pila_tcp_ip_local, red).
capa_diagnostico(posible_problema_gateway, red).
capa_diagnostico(posible_problema_configuracion_ip, red).
capa_diagnostico(posible_problema_enrutamiento_externo, red).
capa_diagnostico(dhcp_fallido, red).
capa_diagnostico(sin_direccion_ip, red).
capa_diagnostico(configuracion_ip_incorrecta, red).
capa_diagnostico(mascara_subred_incorrecta, red).
capa_diagnostico(puerta_enlace_incorrecta, red).
capa_diagnostico(mtu_camino_excedida, red).
capa_diagnostico(icmp_bloqueado, red).
capa_diagnostico(bucle_enrutamiento, red).
capa_diagnostico(traceroute_incompleto, red).

capa_diagnostico(puerto_tcp_rechazado, transporte).
capa_diagnostico(handshake_tcp_filtrado, transporte).
capa_diagnostico(problema_mtu_tcp, transporte).
capa_diagnostico(ventana_tcp_insuficiente, transporte).

capa_diagnostico(problema_dns, aplicacion).
capa_diagnostico(dns_lento, aplicacion).
capa_diagnostico(problema_handshake_tls, aplicacion).
capa_diagnostico(error_cliente_http, aplicacion).
capa_diagnostico(error_servidor_http, aplicacion).
capa_diagnostico(servidor_web_sin_respuesta, aplicacion).
capa_diagnostico(posible_problema_servidor, aplicacion).
capa_diagnostico(problema_servidor_correo, aplicacion).
capa_diagnostico(problema_sincronizacion_hora, aplicacion).

capa_diagnostico(slaac_fallido, ipv6).
capa_diagnostico(ipv6_duplicada, ipv6).
capa_diagnostico(ndp_fallido, ipv6).

capa_diagnostico(posible_arp_spoofing, seguridad).
capa_diagnostico(vpn_mal_configurada, seguridad).
capa_diagnostico(firewall_bloquea_salida, seguridad).

capas_diagnostico([fisica, enlace, red, transporte, aplicacion, ipv6, seguridad]).

% 10. Recopilación de conclusiones
diagnosticos(Host, Lista) :-
    findall(f(Falla, Nivel, Evidencias),
            diagnostico(Host, Falla, Nivel, Evidencias),
            Lista).

diagnosticos_por_capa(Host, Capa, Lista) :-
    findall(f(Falla, Nivel, Evidencias),
            ( diagnostico(Host, Falla, Nivel, Evidencias),
              capa_diagnostico(Falla, Capa)
            ),
            Lista).


%  11. Inspección metaprogramada 
% Recupera las cláusulas de diagnostico/4 sin ejecutar sus cuerpos
reglas_diagnostico(Reglas) :-
    findall(regla(Cabeza, Cuerpo),
            ( functor(Cabeza, diagnostico, 4),
              clause(Cabeza, Cuerpo)
            ),
            Reglas).