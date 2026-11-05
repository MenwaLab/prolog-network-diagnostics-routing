# Installation guide

The project uses SWI-Prolog for all declarative reasoning and Python 3.12 for the user
interface. Janus is the bridge between the two runtimes.

## Clone the repository

```bash
git clone https://github.com/<github-user>/network-diagnostics-and-route-planning.git
cd network-diagnostics-and-route-planning
```

Replace `<github-user>` with the GitHub account that owns the repository.

## Ubuntu Linux and Ubuntu on WSL2

Install the system dependencies. These commands are run in the Ubuntu terminal,
not in PowerShell:

```bash
sudo apt update
sudo apt install -y software-properties-common git build-essential python3 python3-dev python3.12-venv python3-pip python3-tk
sudo add-apt-repository -y ppa:swi-prolog/stable
sudo apt update
sudo apt install -y swi-prolog
```

Confirm that SWI-Prolog 9.2 or later and Python 3.12 are available:

```bash
swipl --version
python3 --version
```

If the system Python is not 3.12, install Python 3.12 using the package source
recommended for that Ubuntu release before continuing. Create an isolated
Python environment and install the project dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On WSL, a graphical display server is required. Windows 11 with WSLg is the
recommended configuration. Without WSLg, use a configured X server or run the
Prolog demonstration and tests from the terminal.

## Windows

1. Install the latest stable 64-bit SWI-Prolog release from the official
   [SWI-Prolog downloads](https://www.swi-prolog.org/download/stable).
2. Install CPython 3.12 and Git.
3. Open PowerShell and confirm `swipl --version` works. If `swipl` is not on
   `PATH`, add the SWI-Prolog `bin` directory for the current session:

   ```powershell
   $env:Path += ";C:\Program Files\swipl\bin"
   swipl --version
   ```

4. From the cloned repository, create and activate a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## macOS

1. Install the latest stable SWI-Prolog macOS application from the official
   [SWI-Prolog downloads](https://www.swi-prolog.org/download/stable).
2. Install Xcode Command Line Tools for a C compiler:

   ```bash
   xcode-select --install
   ```

3. For the standard SWI-Prolog application bundle, make the executable and
   bundled libraries visible in the current terminal session:

   ```bash
   export PATH="/Applications/SWI-Prolog.app/Contents/MacOS:$PATH"
   export DYLD_LIBRARY_PATH="/Applications/SWI-Prolog.app/Contents/Frameworks"
   swipl --version
   ```

4. Install CPython 3.12 and create the project environment:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

The `PATH` and `DYLD_LIBRARY_PATH` settings may need to be added to the user's
shell profile so that Janus can locate the SWI-Prolog executable and libraries
in future terminal sessions.

## Run the application

Run the command-line demonstration:

```bash
swipl -q -s prolog/main.pl -g demo -t halt
```

To inspect one of the predefined sample scenarios interactively, start SWI-Prolog
with the project entry point and enter these queries at the `?-` prompt:

```prolog
pruebas_ejemplo:cargar_caso(dns).
diagnostico:diagnosticos(pc1, Lista).
```

Replace `dns` with any value returned by `pruebas_ejemplo:casos_disponibles/1`.

Run the graphical interface:

```bash
python -m red_inteligente.interfaz
```

Run the automated tests:

```bash
swipl -q -s tests/pruebas.pl -g run_tests -t halt
bandit -r red_inteligente -ll
pytest -v
```

## Platform support

The primary development and continuous-integration environment is Ubuntu 24.04.
SWI-Prolog and Janus are also available for Windows and macOS, but the Janus
Python extension depends on the installed SWI-Prolog runtime, Python headers,
and a compatible compiler when a prebuilt wheel is unavailable. Therefore,
installation is possible on these operating systems but is not guaranteed to
be identical on every OS release or CPU architecture.
