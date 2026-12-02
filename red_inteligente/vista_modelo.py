"""Funciones y constantes de presentación independientes de Tkinter.

Este módulo contiene etiquetas y explicaciones para que la interfaz pueda
presentar observaciones y conclusiones del motor Prolog en lenguaje natural.
No crea ventanas ni depende de un servidor gráfico.
"""

from __future__ import annotations

from typing import Any

# Paleta para la interfaz.
PURPLE = "#800080"
MAUVE = "#E0B0FF"

# Colores auxiliares para mantener contraste y separar las superficies.
BACKGROUND = MAUVE
SURFACE = "#F9F0FF"
SURFACE_ALT = "#F1DFFF"
TEXT = "#29152F"
MUTED_TEXT = "#62476B"
BORDER = "#C99CDE"
WHITE = "#FFFFFF"
SUCCESS = "#246B45"
WARNING = "#8A5200"
ERROR = "#9B2525"

def nombre_legible(valor: str) -> str:
    """Convierte un identificador Prolog en una etiqueta para la interfaz."""
    return valor.replace("_", " ").capitalize()

def valores_para_prueba(catalogo: dict[str, list[str]], prueba: str) -> list[str]:
    """Devuelve los valores permitidos de una prueba, o una lista vacía."""
    return list(catalogo.get(prueba, []))

# Cada entrada describe un resultado concreto del catálogo de pruebas.
_DESCRIPCIONES_OBSERVACIONES = {
    ("ping_loopback", "correcto"): (
        "El equipo respondió a una solicitud dirigida a su propia interfaz de "
        "loopback. La prueba evalúa la pila de red local, no la conexión física."
    ),
    ("ping_loopback", "fallido"): (
        "El equipo no respondió a la prueba local de loopback. Puede existir un "
        "problema en la pila TCP/IP local o un bloqueo de ICMP."
    ),
    ("ping_propia_ip", "correcto"): (
        "La dirección IP asignada al propio equipo respondió a la prueba. Esto "
        "no demuestra que el gateway o Internet sean alcanzables."
    ),
    ("ping_propia_ip", "fallido"): (
        "La dirección IP propia no respondió. Puede estar relacionada con la "
        "configuración IP, la interfaz o el filtrado de ICMP."
    ),
    ("ping_propia_ip", "intermitente"): (
        "La respuesta a la dirección IP propia fue irregular entre intentos. "
        "Puede ser compatible con una configuración inestable o un conflicto IP."
    ),
    ("estado_enlace_fisico", "up"): (
        "La interfaz informa que el enlace físico está activo. Esto no verifica "
        "por sí solo la configuración IP ni la conectividad extremo a extremo."
    ),
    ("estado_enlace_fisico", "down"): (
        "La interfaz informa que no hay un enlace físico activo. Puede deberse "
        "a un cable desconectado, un puerto deshabilitado o una interfaz caída."
    ),
    ("calidad_wifi", "buena"): (
        "La medición clasificó la calidad de la señal inalámbrica como buena. "
        "No garantiza que no existan otros problemas de red."
    ),
    ("calidad_wifi", "regular"): (
        "La calidad de la señal inalámbrica fue clasificada como intermedia. "
        "Por sí sola no demuestra interferencia."
    ),
    ("calidad_wifi", "mala"): (
        "La medición clasificó la señal inalámbrica como deficiente. Conviene "
        "compararla con pérdida de paquetes y otras pruebas."
    ),
    ("perdida_paquetes", "baja"): (
        "La prueba detectó una proporción baja de paquetes que no llegaron al destino."
    ),
    ("perdida_paquetes", "normal"): (
        "La pérdida de paquetes está dentro del rango considerado normal por la prueba."
    ),
    ("perdida_paquetes", "alta"): (
        "La prueba detectó una proporción elevada de paquetes que no llegaron al destino. "
        "Esta medición no identifica por sí sola la causa."
    ),
    ("throughput", "alto"): "La velocidad de transferencia medida fue alta.",
    ("throughput", "normal"): "La velocidad de transferencia medida está en el rango normal.",
    ("throughput", "bajo"): (
        "La velocidad de transferencia medida fue inferior al rango considerado adecuado."
    ),
    ("throughput", "variable"): (
        "La velocidad de transferencia varió durante la prueba. Combinada con una "
        "calidad Wi-Fi regular, puede ser compatible con interferencia."
    ),
    ("colisiones_wifi", "ninguna"): "La prueba no detectó colisiones en el medio Wi-Fi.",
    ("colisiones_wifi", "detectadas"): (
        "La prueba detectó colisiones o transmisiones que compiten por el medio inalámbrico."
    ),
    ("ping_gateway", "correcto"): (
        "El equipo recibió respuesta ICMP de su puerta de enlace. Esto no garantiza "
        "el acceso a Internet ni el funcionamiento de los servicios."
    ),
    ("ping_gateway", "fallido"): (
        "No se recibió respuesta ICMP de la puerta de enlace. Puede haber un problema "
        "de enlace, direccionamiento, ARP, filtrado o del propio router."
    ),
    ("arp_resolucion", "correcta"): (
        "ARP pudo resolver la dirección IPv4 consultada a una dirección MAC."
    ),
    ("arp_resolucion", "fallida"): (
        "No se pudo obtener una dirección MAC para la dirección IPv4 consultada mediante ARP."
    ),
    ("arp_conflicto", "detectado"): (
        "La prueba detectó indicios de que más de un equipo podría estar utilizando "
        "la misma dirección IPv4."
    ),
    ("arp_conflicto", "no_detectado"): "La prueba no detectó un conflicto ARP.",
    ("ping_vecino_local", "correcto"): "El vecino local probado respondió al ping.",
    ("ping_vecino_local", "fallido"): (
        "El vecino local probado no respondió. Puede estar apagado, filtrar ICMP "
        "o existir un problema de enlace, VLAN o direccionamiento."
    ),
    ("vecino_remoto_en_subred", "detectado"): (
        "La prueba detectó que un destino remoto parece estar siendo tratado como "
        "si perteneciera a la subred local. Puede ser compatible con una máscara incorrecta."
    ),
    ("vecino_remoto_en_subred", "no_detectado"): (
        "La prueba no detectó un destino remoto tratado como vecino de la subred local."
    ),
    ("latencia", "baja"): "La demora observada en la comunicación fue baja.",
    ("latencia", "normal"): "La demora observada en la comunicación está en el rango normal.",
    ("latencia", "alta"): (
        "La demora observada en la comunicación fue elevada. Esta prueba no determina "
        "por sí sola si la causa es congestión, distancia o enrutamiento."
    ),
    ("deteccion_bucle", "positivo"): "La prueba detectó indicios de un posible bucle de red.",
    ("deteccion_bucle", "negativo"): "La prueba no detectó indicios de un bucle de red.",
    ("colisiones", "ninguna"): "La prueba no detectó colisiones en el enlace.",
    ("colisiones", "detectadas"): (
        "La prueba detectó colisiones en el enlace. Conviene relacionar el resultado "
        "con el estado físico y el rendimiento."
    ),
    ("asignacion_ip", "valida"): "La prueba considera válida la dirección IP asignada al equipo.",
    ("asignacion_ip", "apipa"): (
        "El equipo utiliza una dirección IPv4 de enlace local (APIPA). Esto puede "
        "ocurrir cuando no obtiene una dirección mediante DHCP."
    ),
    ("asignacion_ip", "sin_ip"): "La prueba indica que el equipo no tiene una dirección IP asignada.",
    ("ping_ip_externa", "correcto"): (
        "Una dirección IP externa respondió al ping. Se comprobó conectividad IP "
        "con ese destino, pero no todos los servicios."
    ),
    ("ping_ip_externa", "fallido"): (
        "La dirección IP externa no respondió al ping. El destino o un firewall "
        "podrían bloquear ICMP; no demuestra por sí solo que no exista conectividad."
    ),
    ("ping_servidor", "correcto"): "El servidor probado respondió al ping.",
    ("ping_servidor", "fallido"): (
        "El servidor probado no respondió al ping. Puede no estar disponible o "
        "filtrar ICMP, entre otras posibilidades."
    ),
    ("ping_paquete_pequeno", "correcto"): "La prueba con paquetes pequeños terminó correctamente.",
    ("ping_paquete_pequeno", "fallido"): "La prueba con paquetes pequeños no obtuvo la respuesta esperada.",
    ("ping_paquete_grande", "correcto"): "La prueba con paquetes grandes terminó correctamente.",
    ("ping_paquete_grande", "fallido"): (
        "La prueba con paquetes grandes no obtuvo la respuesta esperada. Conviene "
        "compararla con la prueba de paquetes pequeños y la señalización ICMP."
    ),
    ("icmp_fragmentation", "recibido"): (
        "Se recibió un mensaje ICMP de fragmentación necesaria. Este informa que "
        "un paquete supera el tamaño admitido por algún enlace del camino."
    ),
    ("icmp_fragmentation", "no_recibido"): (
        "No se recibió un mensaje ICMP de fragmentación necesaria. Esto no demuestra "
        "por sí solo que PMTUD esté fallando."
    ),
    ("traceroute", "completa"): "Traceroute completó el recorrido según la prueba.",
    ("traceroute", "incompleto"): (
        "Traceroute no obtuvo respuestas de todos los saltos. Algunos routers o "
        "firewalls pueden limitar o bloquear esas respuestas sin que se haya perdido "
        "necesariamente la conectividad con el destino."
    ),
    ("traceroute", "bucle"): (
        "La prueba detectó un recorrido repetitivo compatible con un posible bucle de enrutamiento."
    ),
    ("ttl", "normal"): "El TTL no mostró una expiración anómala en la prueba.",
    ("ttl", "excedido"): (
        "El TTL se agotó antes de completar el recorrido. Esto puede ser compatible "
        "con un bucle o con un límite de saltos insuficiente."
    ),
    ("conexion_tcp", "correcta"): "La conexión TCP pudo establecerse correctamente.",
    ("conexion_tcp", "rechazada"): (
        "El destino rechazó activamente el intento de conexión TCP. Puede indicar "
        "un puerto cerrado o un rechazo de un dispositivo intermedio."
    ),
    ("conexion_tcp", "timeout"): (
        "La conexión TCP no recibió respuesta dentro del tiempo establecido. Puede "
        "deberse a filtrado silencioso, falta de respuesta o pérdida de paquetes."
    ),
    ("conexion_tcp", "fallida"): (
        "La prueba de conexión TCP falló, pero el resultado no especifica si fue "
        "rechazada o expiró el tiempo de espera."
    ),
    ("transferencia_grande", "correcta"): "La transferencia de datos de gran tamaño terminó correctamente.",
    ("transferencia_grande", "fallido"): (
        "La transferencia de datos de gran tamaño no se completó. Puede haber "
        "problemas de MTU, rendimiento, servicio o ruta."
    ),
    ("prueba_mtu", "correcto"): "La prueba de MTU resultó satisfactoria para el tamaño evaluado.",
    ("prueba_mtu", "fallido"): (
        "La prueba específica de MTU falló. Se necesitan otras observaciones para "
        "determinar si afecta a las transferencias TCP."
    ),
    ("rtt", "bajo"): "El tiempo de ida y vuelta (RTT) medido fue bajo.",
    ("rtt", "normal"): "El tiempo de ida y vuelta (RTT) está en el rango normal.",
    ("rtt", "alto"): "El tiempo de ida y vuelta (RTT) medido fue elevado.",
    ("consulta_dns", "correcto"): "La consulta DNS pudo resolver el nombre solicitado.",
    ("consulta_dns", "fallido"): (
        "La consulta DNS no pudo resolver el nombre solicitado. Esto puede ser un "
        "problema de resolución o de acceso al servidor DNS."
    ),
    ("consulta_dns", "lento"): "La consulta DNS se completó, pero tardó más de lo esperado.",
    ("handshake_tls", "correcto"): "La negociación TLS se completó correctamente.",
    ("handshake_tls", "fallido"): (
        "La negociación TLS falló. Puede relacionarse con versiones, cifrados, "
        "certificados, hora del sistema o configuración."
    ),
    ("respuesta_http", "correcta"): "El servidor devolvió una respuesta HTTP considerada correcta por la prueba.",
    ("respuesta_http", "error_4xx"): (
        "El servidor devolvió un código HTTP 4xx: la solicitud no pudo atenderse "
        "por una condición asociada a la petición o al acceso."
    ),
    ("respuesta_http", "error_5xx"): (
        "El servidor devolvió un código HTTP 5xx: informó de un error al intentar "
        "procesar la solicitud."
    ),
    ("respuesta_http", "timeout"): "La solicitud HTTP no recibió respuesta dentro del tiempo establecido.",
    ("conexion_smtp", "correcta"): "La conexión al servicio SMTP pudo establecerse.",
    ("conexion_smtp", "fallida"): (
        "La prueba de conexión SMTP falló. Puede deberse al servicio, puerto, "
        "autenticación, TLS o filtrado."
    ),
    ("sincronizacion_ntp", "correcta"): "La sincronización con el servicio NTP terminó correctamente.",
    ("sincronizacion_ntp", "fallida"): (
        "No se pudo completar la sincronización NTP. Puede haber un problema del "
        "servicio, de configuración o de acceso."
    ),
    ("asignacion_ipv6", "valida"): "La prueba considera válida la dirección IPv6 configurada.",
    ("asignacion_ipv6", "ausente"): (
        "La prueba no encontró una dirección IPv6. Esto puede ser normal en redes "
        "que no utilizan IPv6."
    ),
    ("ping_vecino_ipv6", "correcto"): "El vecino IPv6 probado respondió al ping.",
    ("ping_vecino_ipv6", "fallido"): (
        "El vecino IPv6 probado no respondió. Conviene verificar la configuración "
        "IPv6 y el descubrimiento de vecinos (NDP)."
    ),
    ("dad", "conflicto"): (
        "La detección de direcciones duplicadas (DAD) encontró otra utilización "
        "de esa dirección IPv6."
    ),
    ("dad", "sin_conflicto"): "DAD no detectó otra utilización de la dirección IPv6.",
    ("arp_gateway_mac", "estable"): "La dirección MAC asociada al gateway permaneció estable durante la prueba.",
    ("arp_gateway_mac", "cambiada"): (
        "La dirección MAC observada para el gateway cambió. Puede ser legítimo, "
        "pero también conviene investigarlo como posible anomalía."
    ),
    ("trafico_anomalo", "detectado"): "La prueba detectó tráfico clasificado como anómalo.",
    ("trafico_anomalo", "no_detectado"): "La prueba no detectó tráfico clasificado como anómalo.",
    ("tunel_vpn", "establecido"): "El túnel VPN aparece establecido.",
    ("tunel_vpn", "no_establecido"): "El túnel VPN no aparece establecido.",
    ("tunel_vpn", "no_aplica"): "La prueba de túnel VPN no corresponde a este escenario.",
    ("ping_red_corporativa", "correcto"): "El destino probado de la red corporativa respondió al ping.",
    ("ping_red_corporativa", "fallido"): "El destino probado de la red corporativa no respondió al ping.",
    ("ping_red_corporativa", "no_aplica"): "La prueba de acceso a la red corporativa no corresponde a este escenario.",
}

def describir_observacion(prueba: str, valor: str) -> str:
    """Explica en lenguaje natural una observación del catálogo Prolog."""
    descripcion = _DESCRIPCIONES_OBSERVACIONES.get((prueba, valor))
    if descripcion is not None:
        return descripcion
    return (
        f"La prueba {nombre_legible(prueba)} registró el resultado "
        f"{nombre_legible(valor)}. No hay una explicación más específica "
        "configurada para esta combinación."
    )

_DESCRIPCIONES_EVIDENCIAS = {
    "ping_loopback_correcto": "El equipo respondió a la prueba de loopback local.",
    "ping_loopback_fallido": "El equipo no respondió a la prueba de loopback local.",
    "ping_propia_ip_fallido": "La dirección IP propia no respondió al ping.",
    "ping_propia_ip_correcto": "La dirección IP propia respondió al ping.",
    "ping_propia_ip_intermitente": "La respuesta de la IP propia fue intermitente.",
    "estado_enlace_fisico_down": "La interfaz informó que el enlace físico estaba inactivo.",
    "estado_enlace_fisico_up": "La interfaz informó que el enlace físico estaba activo.",
    "calidad_wifi_mala": "La calidad de la señal Wi-Fi fue clasificada como mala.",
    "calidad_wifi_regular": "La calidad de la señal Wi-Fi fue clasificada como regular.",
    "calidad_wifi_buena": "La calidad de la señal Wi-Fi fue clasificada como buena.",
    "perdida_paquetes_alta": "Se registró una pérdida elevada de paquetes.",
    "throughput_variable": "La velocidad de transferencia varió durante la prueba.",
    "throughput_bajo": "La velocidad de transferencia fue baja.",
    "colisiones_wifi_detectadas": "Se detectaron colisiones en el medio Wi-Fi.",
    "colisiones_detectadas": "Se detectaron colisiones en el enlace.",
    "ping_gateway_fallido": "La puerta de enlace no respondió al ping.",
    "arp_resolucion_fallida": "ARP no pudo resolver la dirección MAC consultada.",
    "arp_conflicto_detectado": "Se detectó un posible conflicto de direcciones ARP.",
    "latencia_alta": "La latencia observada fue elevada.",
    "deteccion_bucle_positiva": "La prueba detectó indicios de un bucle.",
    "ping_vecino_local_fallido": "El vecino local no respondió al ping.",
    "ping_vecino_local_correcto": "El vecino local respondió al ping.",
    "ruta_existente_en_topologia": "El camino existe en el diseño de la topología.",
    "sin_ruta_activa_al_gateway": "No existe un camino activo hasta la puerta de enlace.",
    "sin_ruta_activa_al_servidor": "No existe un camino activo hasta el servidor.",
    "ruta_activa_al_gateway": "La topología conserva un camino activo hasta la puerta de enlace.",
    "ping_servidor_fallido": "El servidor no respondió al ping.",
    "gateway_alcanzable": "La puerta de enlace respondió al ping.",
    "ip_externa_inalcanzable": "La dirección IP externa no respondió al ping.",
    "asignacion_ip_apipa": "El equipo tiene una dirección IPv4 de enlace local APIPA.",
    "asignacion_ip_ausente": "La prueba indica que no hay una dirección IP asignada.",
    "ip_asignada": "La prueba indica que el equipo tiene una dirección IP válida.",
    "vecino_remoto_tratado_como_local": "Un destino remoto fue tratado como si perteneciera a la subred local.",
    "ping_paquete_pequeno_correcto": "Los paquetes pequeños llegaron correctamente.",
    "ping_paquete_grande_fallido": "Los paquetes grandes no obtuvieron la respuesta esperada.",
    "icmp_fragmentation_needed_recibido": "Se recibió ICMP indicando que se necesita fragmentación o un tamaño menor.",
    "ping_fallido": "La prueba de ping no obtuvo respuesta.",
    "conexion_tcp_correcta": "La conexión TCP se estableció correctamente.",
    "traceroute_bucle": "Traceroute detectó un recorrido repetitivo.",
    "ttl_excedido": "El TTL se agotó antes de completar el recorrido.",
    "traceroute_incompleto": "Traceroute no obtuvo respuestas de todos los saltos.",
    "ping_ip_correcto": "La dirección IP externa respondió al ping.",
    "conexion_tcp_rechazada": "El intento de conexión TCP fue rechazado.",
    "conexion_tcp_timeout": "El intento de conexión TCP agotó el tiempo de espera.",
    "transferencia_grande_fallida": "La transferencia de gran tamaño no se completó.",
    "mtu_insuficiente": "La prueba de MTU indicó una limitación para el tamaño evaluado.",
    "rtt_alto": "El tiempo de ida y vuelta (RTT) fue elevado.",
    "conectividad_ip_correcta": "La conectividad IP externa probada funcionó.",
    "resolucion_dns_fallida": "La consulta DNS falló.",
    "resolucion_dns_lenta": "La consulta DNS tardó más de lo esperado.",
    "handshake_tls_fallido": "La negociación TLS no pudo completarse.",
    "respuesta_http_error_4xx": "El servidor devolvió un código HTTP de la familia 4xx.",
    "respuesta_http_error_5xx": "El servidor devolvió un código HTTP de la familia 5xx.",
    "respuesta_http_timeout": "La solicitud HTTP agotó el tiempo de espera.",
    "servidor_no_responde": "La prueba específica del servidor no obtuvo respuesta.",
    "conexion_smtp_fallida": "La conexión SMTP falló.",
    "sincronizacion_ntp_fallida": "La sincronización NTP falló.",
    "ipv4_funcional": "La prueba de conectividad IPv4 fue correcta.",
    "sin_direccion_ipv6_global": "No se detectó una dirección IPv6 global.",
    "dad_conflicto_detectado": "DAD detectó un conflicto de dirección IPv6.",
    "ipv6_configurada": "La prueba indica que hay una dirección IPv6 configurada.",
    "ping_vecino_ipv6_fallido": "El vecino IPv6 no respondió al ping.",
    "arp_gateway_mac_cambiada": "La MAC observada para el gateway cambió.",
    "trafico_anomalo": "Se detectó tráfico clasificado como anómalo.",
    "tunel_vpn_establecido": "El túnel VPN aparece establecido.",
    "ping_red_corporativa_fallido": "El destino de la red corporativa no respondió.",
    "conexion_externa_timeout": "La conexión TCP externa agotó el tiempo de espera.",
}

def describir_evidencia(evidencia: str) -> str:
    """Traduce el identificador de evidencia de Prolog a una explicación."""
    return _DESCRIPCIONES_EVIDENCIAS.get(
        evidencia,
        f"El motor utilizó el indicador {nombre_legible(evidencia)} como evidencia.",
    )

_DESCRIPCIONES_DIAGNOSTICOS = {
    "falla_fisica_enlace": "La prueba apunta a un problema en la interfaz o el enlace físico del equipo.",
    "interfaz_red_caida": "La interfaz de red aparece inactiva aunque la prueba local de loopback responde.",
    "posible_problema_pila_tcp_ip_local": "La prueba de loopback falló. Puede existir un problema en la pila TCP/IP local o un bloqueo de ICMP; la observación no identifica por sí sola la causa.",
    "senal_wifi_debil": "La señal Wi-Fi es deficiente y además se registró una pérdida elevada de paquetes.",
    "interferencia_wifi": "La calidad Wi-Fi y el rendimiento variable son compatibles con interferencia inalámbrica.",
    "nodo_oculto_wifi": "La señal es buena, pero se detectaron colisiones; esto puede ser compatible con el problema de nodo oculto.",
    "arp_no_resuelve": "No se pudo resolver por ARP la dirección MAC del gateway y el ping al gateway falló.",
    "posible_ip_duplicada": "La respuesta a la IP propia es intermitente y se detectó un conflicto ARP; puede existir una IP duplicada.",
    "bucle_capa2": "La latencia y la pérdida de paquetes son elevadas, y la prueba detectó un posible bucle de capa 2.",
    "problema_vlan": "El enlace físico está activo, pero no responden ni el vecino local ni la puerta de enlace; puede existir un problema de VLAN.",
    "duplex_mismatch": "Se detectaron colisiones con el enlace activo y rendimiento bajo; puede existir una negociación dúplex incorrecta.",
    "interrupcion_hacia_gateway": "La puerta de enlace no responde y no existe un camino activo hasta ella, aunque sí aparece en la topología.",
    "interrupcion_hacia_servidor": "El servidor no responde y no existe un camino activo hasta él, aunque sí aparece en la topología.",
    "posible_problema_gateway": "La ruta hasta el gateway está activa, pero el gateway no responde al ping.",
    "posible_problema_configuracion_ip": "La ruta hasta el gateway está activa, pero el gateway no responde; también puede existir un problema de configuración IP.",
    "posible_problema_enrutamiento_externo": "El gateway responde, pero la dirección IP externa probada no es alcanzable mediante ping.",
    "dhcp_fallido": "El equipo tiene una dirección APIPA y no alcanza la puerta de enlace; esto es compatible con un problema de DHCP.",
    "sin_direccion_ip": "La prueba indica que el equipo no tiene una dirección IP asignada.",
    "configuracion_ip_incorrecta": "La IP propia responde, pero no se alcanza un vecino local pese a que la dirección se considera válida.",
    "mascara_subred_incorrecta": "Un destino remoto parece tratarse como local y el gateway no responde; puede existir una máscara de subred incorrecta.",
    "puerta_enlace_incorrecta": "Los vecinos locales responden, pero el gateway no, aunque existe una ruta activa hasta él.",
    "mtu_camino_excedida": "Los paquetes pequeños funcionan, los grandes fallan y se recibió ICMP de fragmentación necesaria; hay una limitación de MTU en el camino.",
    "icmp_bloqueado": "El ping externo falla, pero TCP funciona; puede estar bloqueado ICMP sin que se haya perdido toda la conectividad.",
    "bucle_enrutamiento": "Traceroute detectó un bucle y el TTL se agotó; esto es compatible con un bucle de enrutamiento.",
    "traceroute_incompleto": "El destino responde al ping, pero traceroute no obtiene respuestas de todos los saltos.",
    "puerto_tcp_rechazado": "La IP externa responde, pero el intento TCP fue rechazado; el puerto puede estar cerrado o filtrado activamente.",
    "handshake_tcp_filtrado": "La IP externa responde, pero la conexión TCP agota el tiempo de espera; puede existir filtrado silencioso.",
    "problema_mtu_tcp": "TCP se establece, pero falla una transferencia grande y también falla la prueba de MTU.",
    "ventana_tcp_insuficiente": "La conexión TCP funciona, pero el throughput bajo y el RTT alto pueden limitar el rendimiento.",
    "problema_dns": "La conectividad IP externa funciona, pero la consulta DNS falla.",
    "dns_lento": "La conectividad IP externa funciona, pero la consulta DNS tarda más de lo esperado.",
    "problema_handshake_tls": "La conexión TCP funciona, pero no se pudo completar la negociación TLS.",
    "error_cliente_http": "La conexión TCP funciona, pero el servidor devolvió un error HTTP 4xx asociado a la solicitud o al acceso.",
    "error_servidor_http": "La conexión TCP funciona, pero el servidor devolvió un error HTTP 5xx.",
    "servidor_web_sin_respuesta": "La conexión TCP funciona, pero la solicitud HTTP agotó el tiempo de espera.",
    "posible_problema_servidor": "La conectividad IP externa funciona, pero la prueba específica del servidor no obtuvo respuesta.",
    "problema_servidor_correo": "La conectividad IP externa funciona, pero la conexión SMTP falló.",
    "problema_sincronizacion_hora": "La conectividad IP externa funciona, pero la sincronización NTP falló.",
    "slaac_fallido": "IPv4 funciona, pero no se detectó una dirección IPv6 global; puede existir un problema de autoconfiguración si la red debe utilizar IPv6.",
    "ipv6_duplicada": "DAD detectó que la dirección IPv6 podría estar siendo utilizada por otro equipo.",
    "ndp_fallido": "La dirección IPv6 está configurada, pero el vecino IPv6 no responde; puede existir un problema de descubrimiento de vecinos.",
    "posible_arp_spoofing": "Cambió la MAC asociada al gateway y se detectó tráfico anómalo; son indicios compatibles con una posible suplantación ARP.",
    "vpn_mal_configurada": "El túnel VPN aparece establecido, pero no se alcanza el destino de la red corporativa.",
    "firewall_bloquea_salida": "El gateway responde, pero la conexión TCP externa agota el tiempo de espera; puede existir filtrado saliente.",
}

def describir_diagnostico(falla: str) -> str:
    """Devuelve la interpretación en lenguaje natural de una conclusión."""
    return _DESCRIPCIONES_DIAGNOSTICOS.get(
        falla,
        f"El motor dedujo la conclusión {nombre_legible(falla)}. "
        "Consulta las evidencias asociadas para conocer los indicadores utilizados.",
    )

def mensaje_sin_diagnosticos() -> str:
    """Mensaje que informa ausencia de conclusiones sin asegurar que la red esté sana."""
    return (
        "Análisis completado: no se dedujeron fallas con las observaciones registradas.\n\n"
        "Esto no garantiza que todos los componentes de la red funcionen correctamente.\n"
        "Registra otras pruebas si necesitas evaluar aspectos adicionales."
    )

def formatear_evidencias(evidencias: list[str]) -> str:
    """Presenta las evidencias de una conclusión con explicaciones en lenguaje natural."""
    if not evidencias:
        return "No se registraron evidencias para esta conclusión."
    return "\n".join(f"• {describir_evidencia(evidencia)}" for evidencia in evidencias)

def formatear_plan(plan: dict[str, Any] | None) -> str:
    """Genera el texto del plan de contingencia devuelto por Prolog."""
    if plan is None:
        return (
            "No existe una ruta en la topología original entre los dispositivos "
            "seleccionados."
        )

    estados = {
        "sin_afectacion": "Sin afectación: la ruta original continúa disponible.",
        "reencaminada": "Reencaminada: se encontró una ruta alternativa.",
        "sin_ruta": "Sin ruta: no queda un camino disponible.",
    }
    estado = plan["estado"]
    descripcion = estados.get(estado, nombre_legible(estado))

    camino_base = " → ".join(plan["camino_base"])
    lineas = [
        descripcion,
        "",
        f"Ruta original: {camino_base}",
        f"Coste original: {plan['coste_base']}",
    ]

    if estado == "sin_ruta":
        lineas.extend(["", "Ruta actual: no disponible."])
    else:
        camino_actual = " → ".join(plan["camino_actual"])
        lineas.extend(
            [
                "",
                f"Ruta actual: {camino_actual}",
                f"Coste actual: {plan['coste_actual']}",
            ]
        )
    return "\n".join(lineas)

def etiquetas_para_casos(casos: list[str]) -> dict[str, str]:
    """Mapea las etiquetas visibles de escenarios a sus átomos Prolog."""
    return {nombre_legible(caso): caso for caso in casos}