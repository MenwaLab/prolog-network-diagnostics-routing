# prolog-network-diagnostics-routing

A declarative network troubleshooting and route-planning prototype. The knowledge base, diagnostic rules, and path-search logic are written in SWI-Prolog. Python provides a small interface through Janus.

## Features

- Represent devices and bidirectional links as Prolog facts.
- Record simulated link failures and connectivity-test results dynamically.
- Infer network faults across physical, link, network, transport, application, IPv6 and security categories.
- Filter diagnoses by layer and inspect the evidence behind each conclusion.
- Load a healthy simulated baseline and predefined fault scenarios.
- Enumerate active simple paths and select the route with the lowest total cost.
- Re-plan a route after a simulated link failure.
- Run Prolog unit tests with PlUnit and Python tests with pytest.
- Use a Tkinter desktop interface

## Requirements

- SWI-Prolog 9.2 or later (the current stable release is recommended).
- CPython 3.12.
- A C compiler if pip needs to build the Janus extension from source.

The Janus Python package is installed with pip, but SWI-Prolog itself must be installed separately and be discoverable as `swipl` on `PATH`. For installation
instructions for Windows, macOS, Ubuntu, and WSL2, see [`docs/installation.md`](docs/installation.md).

## Tools used

- SWI-Prolog: provides the runtime environment required to execute the declarative knowledge base, inference rules, diagnostic engine, and network route planner.

- Build Essentials (GCC): provides the C compiler and development tools required to compile the Janus-SWI native extension when a compatible prebuilt wheel is unavailable.

- Python 3.12: provides the runtime environment for the graphical user interface and the integration layer connecting Python with SWI-Prolog.

- Python Development Headers: provides the C API headers required when compiling native Python extensions such as Janus-SWI.

- Python venv: creates an isolated environment to manage project dependencies without modifying the system-wide Python installation.

- Python Tkinter: provides the graphical widgets used to build the desktop interface for interacting with the network diagnostic and route planning system.

- Software Properties Common: provides the add-apt-repository utility required to configure the official SWI-Prolog stable PPA.

- Janus-SWI: embeds SWI-Prolog into Python, allowing the user interface to execute Prolog queries and receive their results.

- Pytest: provides an automated testing framework for validating the Python integration layer and input validation.

- Bandit: performs static security analysis to identify potentially unsafe Python code patterns.

## Quick start (Ubuntu / WSL2)

```bash
sudo apt update
sudo apt install -y software-properties-common git build-essential python3 python3-dev python3.12-venv python3-pip python3-tk
sudo add-apt-repository -y ppa:swi-prolog/stable
sudo apt update
sudo apt install -y swi-prolog

swipl --version
python3.12 --version

python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the Prolog demonstration

From the repository root:

```bash
swipl -q -s prolog/main.pl -g demo -t halt
```

## Run the graphical interface

```bash
source .venv/bin/activate
python -m red_inteligente.interfaz
```

On WSL, a graphical display server is required. Windows 11 with WSLg is the recommended setup for the Tkinter window. If a graphical display is unavailable, run the Prolog demo and automated tests from the terminal instead.

## Run automated tests

```bash
swipl -q -s tests/pruebas.pl -g run_tests -t halt
bandit -r red_inteligente -ll
pytest -v
```

The Python integration tests require Janus and SWI-Prolog. The static Python tests can run independently.

## Project status and model limitations

This is an academic prototype using a simulated topology and simulated test observations. It does not probe or reconfigure real network equipment. The route planner enumerates all simple paths, so its cost grows quickly on large graphs.