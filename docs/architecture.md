## Architectural style

The application follows a **layered architecture** and is deployed as one
modular application process (a modular monolith). 

1. **Presentation:** `red_inteligente/interfaz.py` implements the Tkinter UI.
2. **Integration:** `red_inteligente/puente.py` uses Janus and adapts Prolog
   values to Python data structures.
3. **Application API:** `prolog/consultas.pl` validates and exposes the fixed
   operations used by the Python bridge.
4. **Domain and reasoning:** `prolog/conocimientos_red.pl` stores the network
   model and observations, `prolog/diagnostico.pl` performs inference,
   `prolog/rutas.pl` searches and evaluates network paths.

The first five diagnostic groups correspond to the familiar physical, link, network, transport and application layers of a five-layer teaching model. 

The code has a facade-like interface in `RedInteligente` and an adapter role in
`puente.py`. 

## Data flow

1. The user selects a host, diagnostic test and observed value, or a pair of
   route endpoints, in Python.
2. Python validates identifier syntax and calls a fixed Prolog goal through
   Janus. User values are passed as bindings, not concatenated into goal text.
3. `consultas.pl` checks the values against the Prolog knowledge base and the
   per-test value catalog.
4. Prolog derives diagnoses or searches for routes.
5. Janus returns the result and Python displays it.

## Knowledge and observations

- Device and link topology are static facts in `conocimientos_red.pl`.
- `resultado/3` and `estado_enlace/3` are dynamic predicates.
- `registrar_resultado/3` accepts only known tests and values allowed for that
  specific test, a new observation replaces the previous value for that host
  and test.
- `prolog/pruebas_ejemplo.pl` loads a healthy simulated baseline and then
  applies a named scenario. It does not duplicate the static device or gateway
  facts.

## Model limitations

The topology and observations are simulated. The prototype does not perform
real ping, ARP, DNS, TCP, TLS, HTTP, Wi-Fi, IPv6 or security probes, nor does it
reconfigure equipment. A diagnosis is only as reliable as the observations and
rules provided. Labels such as `confirmado` and `posible` are logical categories
within this model, not statistical confidence estimates. Several causes can
produce similar symptoms, so some conclusions are intentionally marked
`posible`.

The route planner enumerates simple paths and sorts them by total cost. This is
suitable for the small demonstration graph, not for large production networks.
