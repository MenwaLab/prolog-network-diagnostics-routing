"""Interfaz gráfica Tkinter para el sistema de diagnóstico y rutas.

Presentar datos y recoge selecciones. 
El conocimiento,las inferencias y la planificación siguen ejecutándose en SWI-Prolog a través
del puente Janus en ``red_inteligente/puente.py``.

Ejecución desde la raíz del repositorio:
    python -m red_inteligente.interfaz
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from red_inteligente.puente import ErrorRed, RedInteligente
from red_inteligente.vista_modelo import (
    BACKGROUND,
    BORDER,
    ERROR,
    MUTED_TEXT,
    PURPLE,
    SUCCESS,
    SURFACE,
    SURFACE_ALT,
    TEXT,
    WARNING,
    WHITE,
    formatear_evidencias,
    formatear_plan,
    nombre_legible,
    etiquetas_para_casos,
    valores_para_prueba,
    describir_diagnostico,
    describir_observacion,
    mensaje_sin_diagnosticos,
)


class AplicacionRed:
    """Ventana principal con las secciones de diagnóstico y rutas."""

    def __init__(self, raiz: tk.Tk, motor: RedInteligente) -> None:
        self.raiz = raiz
        self.motor = motor
        self.raiz.title("Red Inteligente | Diagnóstico y planificación")
        self.raiz.geometry("1120x790")
        self.raiz.minsize(900, 650)
        self.raiz.configure(background=BACKGROUND)

        # Se consulta el motor para construir controles a partir de la API.
        self.dispositivos = self.motor.dispositivos()
        self.nombres = [item["nombre"] for item in self.dispositivos]
        self.computadoras = [
            item["nombre"]
            for item in self.dispositivos
            if item["tipo"] == "computadora"
        ]
        self.catalogo = self.motor.catalogo_pruebas()
        self.capas = self.motor.capas_diagnostico()
        self.casos = self.motor.casos_ejemplo()
        self.enlaces = self.motor.enlaces()
        self._diagnosticos_actuales: dict[str, dict[str, Any]] = {}
        self._enlaces_por_etiqueta: dict[str, tuple[str, str]] = {}
        self._observaciones_actuales: dict[str, dict[str, str]] = {}

        self._configurar_estilos()
        self._crear_interfaz()
        self._actualizar_tabla_enlaces()
        self._actualizar_tabla_observaciones()

    # Tema visual: Purple #800080 y Mauve #E0B0FF

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self.raiz)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")

        estilo.configure("TFrame", background=BACKGROUND)
        estilo.configure("App.TFrame", background=BACKGROUND)
        estilo.configure(
            "Card.TFrame",
            background=SURFACE,
            bordercolor=BORDER,
            relief="solid",
            borderwidth=1,
        )
        estilo.configure("TLabel", background=BACKGROUND, foreground=TEXT)
        estilo.configure(
            "Header.TLabel",
            background=BACKGROUND,
            foreground=PURPLE,
            font=("Segoe UI", 21, "bold"),
        )
        estilo.configure(
            "Subtitle.TLabel",
            background=BACKGROUND,
            foreground=MUTED_TEXT,
            font=("Segoe UI", 10),
        )
        estilo.configure(
            "CardTitle.TLabel",
            background=SURFACE,
            foreground=PURPLE,
            font=("Segoe UI", 12, "bold"),
        )
        estilo.configure(
            "CardText.TLabel", background=SURFACE, foreground=TEXT
        )
        estilo.configure(
            "Card.TLabel", background=SURFACE, foreground=TEXT
        )
        estilo.configure(
            "Muted.TLabel", background=BACKGROUND, foreground=MUTED_TEXT
        )
        estilo.configure(
            "Status.TLabel",
            background=BACKGROUND,
            foreground=MUTED_TEXT,
            padding=(2, 7),
        )
        estilo.configure(
            "TButton",
            background=SURFACE_ALT,
            foreground=PURPLE,
            padding=(13, 8),
            bordercolor=BORDER,
            focusthickness=2,
            focuscolor=PURPLE,
            font=("Segoe UI", 9, "bold"),
        )
        estilo.map(
            "TButton",
            background=[("pressed", PURPLE), ("active", "#DDB8F2")],
            foreground=[("pressed", WHITE), ("active", PURPLE)],
        )
        estilo.configure(
            "Accent.TButton",
            background=PURPLE,
            foreground=WHITE,
            padding=(14, 9),
            bordercolor=PURPLE,
        )
        estilo.map(
            "Accent.TButton",
            background=[("pressed", "#5B005B"), ("active", "#650065")],
            foreground=[("disabled", "#E6D9E8"), ("!disabled", WHITE)],
        )
        estilo.configure(
            "TCombobox",
            fieldbackground=WHITE,
            background=WHITE,
            foreground=TEXT,
            arrowcolor=PURPLE,
            padding=6,
        )
        estilo.map(
            "TCombobox",
            fieldbackground=[("readonly", WHITE)],
            foreground=[("readonly", TEXT)],
        )
        estilo.configure(
            "TNotebook", background=BACKGROUND, borderwidth=0, tabmargins=(0, 8, 0, 0)
        )
        estilo.configure(
            "TNotebook.Tab",
            background=SURFACE_ALT,
            foreground=TEXT,
            padding=(18, 10),
            font=("Segoe UI", 9, "bold"),
        )
        estilo.map(
            "TNotebook.Tab",
            background=[("selected", PURPLE), ("active", "#DDB8F2")],
            foreground=[("selected", WHITE), ("active", PURPLE)],
        )
        estilo.configure(
            "Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            rowheight=29,
            bordercolor=BORDER,
            borderwidth=1,
            font=("Segoe UI", 9),
        )
        estilo.configure(
            "Treeview.Heading",
            background=PURPLE,
            foreground=WHITE,
            padding=(8, 8),
            font=("Segoe UI", 9, "bold"),
        )
        estilo.map(
            "Treeview",
            background=[("selected", "#E8C7F7")],
            foreground=[("selected", TEXT)],
        )

    def _crear_interfaz(self) -> None:
        principal = ttk.Frame(self.raiz, style="App.TFrame", padding=(22, 18))
        principal.pack(fill="both", expand=True)
        principal.columnconfigure(0, weight=1)
        principal.rowconfigure(2, weight=1)

        ttk.Label(
            principal,
            text="Red Inteligente",
            style="Header.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            principal,
            text=(
                "Sistema declarativo para el diagnóstico de fallas y la "
                "planificación de rutas alternativas"
            ),
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 12))

        pestanas = ttk.Notebook(principal)
        pestanas.grid(row=2, column=0, sticky="nsew")

        self.pestana_diagnostico = ttk.Frame(pestanas, padding=15)
        self.pestana_rutas = ttk.Frame(pestanas, padding=15)
        pestanas.add(self.pestana_diagnostico, text="Diagnóstico")
        pestanas.add(self.pestana_rutas, text="Planificación de rutas")

        self._crear_pestana_diagnostico()
        self._crear_pestana_rutas()

        self.estado_general = tk.StringVar(
            value="Motor lógico conectado. Las inferencias se ejecutan en Prolog."
        )
        ttk.Label(
            principal,
            textvariable=self.estado_general,
            style="Status.TLabel",
            anchor="w",
        ).grid(row=3, column=0, sticky="ew", pady=(8, 0))

    @staticmethod
    def _crear_area_texto(
        contenedor: ttk.Frame,
        altura: int = 5,
    ) -> tk.Text:
        """Crea un cuadro de texto con colores coherentes con el tema."""
        salida = tk.Text(
            contenedor,
            height=altura,
            wrap="word",
            state="disabled",
            background=WHITE,
            foreground=TEXT,
            insertbackground=PURPLE,
            selectbackground="#D8A9EF",
            selectforeground=TEXT,
            relief="flat",
            padx=10,
            pady=8,
            font=("Segoe UI", 9),
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=PURPLE,
        )
        return salida

    @staticmethod
    def _mostrar_texto(salida: tk.Text, texto: str) -> None:
        salida.configure(state="normal")
        salida.delete("1.0", tk.END)
        salida.insert(tk.END, texto)
        salida.configure(state="disabled")

    def _crear_tarjeta(self, padre: ttk.Frame, titulo: str) -> ttk.Frame:
        """Crea una tarjeta cuyo contenido se organiza exclusivamente con grid."""
        tarjeta = ttk.Frame(padre, style="Card.TFrame", padding=12)
        tarjeta.columnconfigure(0, weight=1)
        ttk.Label(tarjeta, text=titulo, style="CardTitle.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 9)
        )
        return tarjeta
    
    # Pestaña de diagnóstico.

    def _crear_pestana_diagnostico(self) -> None:
        marco = self.pestana_diagnostico
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(2, weight=1)

        # Selector de escenarios definidos en pruebas_ejemplo.pl
        tarjeta_escenario = self._crear_tarjeta(
            marco, "Escenarios predefinidos"
        )
        tarjeta_escenario.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        formulario_escenario = ttk.Frame(
            tarjeta_escenario, style="Card.TFrame"
        )
        formulario_escenario.grid(row=1, column=0, sticky="ew")
        formulario_escenario.columnconfigure(1, weight=1)

        ttk.Label(
            formulario_escenario,
            text="Escenario de prueba",
            style="CardText.TLabel",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=6)

        self._casos_por_etiqueta = etiquetas_para_casos(self.casos)
        etiquetas_casos = list(self._casos_por_etiqueta.keys())
        self.escenario = tk.StringVar(
            value=nombre_legible(self.casos[0]) if self.casos else ""
        )
        self.combo_escenario = ttk.Combobox(
            formulario_escenario,
            textvariable=self.escenario,
            values=etiquetas_casos,
            state="readonly",
            width=28,
        )
        self.combo_escenario.grid(
            row=0, column=1, sticky="ew", padx=(0, 12), pady=6
        )
        ttk.Button(
            formulario_escenario,
            text="Cargar escenario y diagnosticar",
            style="Accent.TButton",
            command=self._cargar_escenario,
        ).grid(row=0, column=2, sticky="e", pady=6)

        tarjeta = self._crear_tarjeta(marco, "Registrar observaciones")
        tarjeta.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        formulario = ttk.Frame(tarjeta, style="Card.TFrame")
        formulario.grid(row=1, column=0, sticky="ew")
        for columna in (1, 3):
            formulario.columnconfigure(columna, weight=1)

        ttk.Label(formulario, text="Computadora", style="CardText.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=6
        )
        self.host = tk.StringVar(
            value=self.computadoras[0] if self.computadoras else ""
        )
        self.combo_host = ttk.Combobox(
            formulario,
            textvariable=self.host,
            values=self.computadoras,
            state="readonly",
            width=18,
        )
        self.combo_host.bind(
            "<<ComboboxSelected>>",
            self._actualizar_tabla_observaciones,
        )
        
        self.combo_host.grid(row=0, column=1, sticky="ew", padx=(0, 18), pady=6)

        ttk.Label(formulario, text="Prueba", style="CardText.TLabel").grid(
            row=0, column=2, sticky="w", padx=(0, 8), pady=6
        )
        pruebas = list(self.catalogo.keys())
        self.prueba = tk.StringVar(value=pruebas[0] if pruebas else "")
        self.combo_prueba = ttk.Combobox(
            formulario,
            textvariable=self.prueba,
            values=pruebas,
            state="readonly",
        )
        self.combo_prueba.grid(row=0, column=3, sticky="ew", pady=6)
        self.combo_prueba.bind(
            "<<ComboboxSelected>>", self._actualizar_valores_prueba
        )

        ttk.Label(formulario, text="Resultado", style="CardText.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=6
        )
        valores = valores_para_prueba(self.catalogo, self.prueba.get())
        self.valor = tk.StringVar(value=valores[0] if valores else "")
        self.combo_valor = ttk.Combobox(
            formulario,
            textvariable=self.valor,
            values=valores,
            state="readonly",
        )
        self.combo_valor.grid(
            row=1, column=1, sticky="ew", padx=(0, 18), pady=6
        )

        ttk.Label(
            formulario, text="Filtrar por categoría", style="Card.TLabel"
        ).grid(row=1, column=2, sticky="w", padx=(0, 8), pady=6)
        self.capa = tk.StringVar(value="todas")
        self.combo_capa = ttk.Combobox(
            formulario,
            textvariable=self.capa,
            values=["todas", *self.capas],
            state="readonly",
        )
        self.combo_capa.grid(row=1, column=3, sticky="ew", pady=6)

        botones = ttk.Frame(tarjeta, style="Card.TFrame")
        botones.grid(row=2, column=0, sticky="ew", pady=(9, 0))
        ttk.Button(
            botones,
            text="Registrar observación",
            style="Accent.TButton",
            command=self._registrar_prueba,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            botones,
            text="Ejecutar diagnóstico",
            command=self._diagnosticar,
        ).pack(side="left", padx=4)
        ttk.Button(
            botones,
            text="Limpiar sesión",
            command=self._reiniciar,
        ).pack(side="right")

        # Tabla con las observaciones almacenadas en Prolog.

        ttk.Label(
            tarjeta,
            text="Observaciones registradas en esta sesión",
            style="CardTitle.TLabel",
        ).grid(row=3, column=0, sticky="w", pady=(12, 6))

        self.estado_observaciones = tk.StringVar(
            value="No hay observaciones registradas."
        )

        ttk.Label(
            tarjeta,
            textvariable=self.estado_observaciones,
            style="CardText.TLabel",
        ).grid(row=4, column=0, sticky="w", pady=(0, 6))

        tabla_observaciones_marco = ttk.Frame(
            tarjeta,
            style="Card.TFrame",
        )
        tabla_observaciones_marco.grid(
            row=5,
            column=0,
            sticky="nsew",
        )

        tabla_observaciones_marco.columnconfigure(0, weight=1)
        tabla_observaciones_marco.rowconfigure(0, weight=1)

        self.tabla_observaciones = ttk.Treeview(
            tabla_observaciones_marco,
            columns=("host", "prueba", "valor"),
            show="headings",
            selectmode="browse",
            height=3,
        )

        self.tabla_observaciones.heading("host", text="Computadora")
        self.tabla_observaciones.heading("prueba", text="Prueba")
        self.tabla_observaciones.heading("valor", text="Resultado")

        self.tabla_observaciones.column(
            "host",
            width=130,
            anchor="center",
        )

        self.tabla_observaciones.column(
            "prueba",
            width=260,
            anchor="w",
        )

        self.tabla_observaciones.column(
            "valor",
            width=180,
            anchor="center",
        )

        barra_observaciones = ttk.Scrollbar(
            tabla_observaciones_marco,
            orient="vertical",
            command=self.tabla_observaciones.yview,
        )

        self.tabla_observaciones.configure(
            yscrollcommand=barra_observaciones.set
        )

        self.tabla_observaciones.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        barra_observaciones.grid(
            row=0,
            column=1,
            sticky="ns",
        )

        self.tabla_observaciones.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_observacion,
        )

        tarjeta.rowconfigure(5, weight=1)

        resultados = self._crear_tarjeta(marco, "Resultados del motor de inferencia")
        resultados.grid(row=2, column=0, sticky="nsew")
        resultados.columnconfigure(0, weight=1)
        resultados.rowconfigure(2, weight=1)

        ttk.Label(
            resultados,
            text="Selecciona un diagnóstico para consultar sus evidencias.",
            style="CardText.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 8))

        tabla_marco = ttk.Frame(resultados, style="Card.TFrame")
        tabla_marco.grid(row=2, column=0, sticky="nsew")
        tabla_marco.columnconfigure(0, weight=1)
        tabla_marco.rowconfigure(0, weight=1)

        self.tabla_diagnosticos = ttk.Treeview(
            tabla_marco,
            columns=("falla", "nivel"),
            show="headings",
            selectmode="browse",
            height=7,
        )
        self.tabla_diagnosticos.heading("falla", text="Diagnóstico")
        self.tabla_diagnosticos.heading("nivel", text="Nivel de evidencia")
        self.tabla_diagnosticos.column("falla", width=500, anchor="w")
        self.tabla_diagnosticos.column("nivel", width=180, anchor="center")
        self.tabla_diagnosticos.tag_configure("confirmado", foreground=SUCCESS)
        self.tabla_diagnosticos.tag_configure("posible", foreground=WARNING)
        barra = ttk.Scrollbar(
            tabla_marco, orient="vertical", command=self.tabla_diagnosticos.yview
        )
        self.tabla_diagnosticos.configure(yscrollcommand=barra.set)
        self.tabla_diagnosticos.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")
        self.tabla_diagnosticos.bind(
            "<<TreeviewSelect>>", self._seleccionar_diagnostico
        )

        ttk.Label(
            resultados, text="Interpretación y evidencias", style="CardTitle.TLabel"
        ).grid(row=3, column=0, sticky="w", pady=(12, 6))
        self.salida_evidencias = self._crear_area_texto(resultados, altura=4)
        self.salida_evidencias.grid(row=4, column=0, sticky="ew")

    def _cargar_escenario(self) -> None:
        """Carga un escenario Prolog, refresca la topología y diagnostica."""
        etiqueta = self.escenario.get()
        caso = self._casos_por_etiqueta.get(etiqueta)
        if caso is None:
            messagebox.showerror(
                "Escenario inválido",
                "Selecciona uno de los escenarios disponibles.",
                parent=self.raiz,
            )
            return

        try:
            self.motor.cargar_caso(caso)
            self._actualizar_tabla_observaciones()
            self.capa.set("todas")
            self._limpiar_tabla_diagnosticos()
            self._mostrar_texto(self.salida_rutas, "")
            self._actualizar_tabla_enlaces()
            self._diagnosticar()
            self.estado_general.set(
                f"Escenario '{nombre_legible(caso)}' cargado desde Prolog."
            )
        except (ValueError, ErrorRed) as exc:
            messagebox.showerror(
                "No se pudo cargar el escenario", str(exc), parent=self.raiz
            )

    def _actualizar_valores_prueba(self, _evento: object = None) -> None:
        valores = valores_para_prueba(self.catalogo, self.prueba.get())
        self.combo_valor.configure(values=valores)
        self.valor.set(valores[0] if valores else "")

    def _actualizar_tabla_observaciones(self, _evento: object = None,) -> None:
        """Actualiza la tabla con las observaciones almacenadas en Prolog."""

        if not hasattr(self, "tabla_observaciones"):
            return

        if not self.host.get():
            return

        # Eliminar las filas que se mostraban anteriormente
        for elemento in self.tabla_observaciones.get_children():
            self.tabla_observaciones.delete(elemento)

        self._observaciones_actuales.clear()

        try:
            observaciones = self.motor.observaciones(self.host.get())

        except (ValueError, ErrorRed) as exc:
            self.estado_observaciones.set(
                "No se pudieron consultar las observaciones registradas."
            )
            self.estado_general.set(str(exc))
            return

        if not observaciones:
            self.estado_observaciones.set(
                "No hay observaciones registradas para esta computadora."
            )
            return

        self.estado_observaciones.set(
            f"{len(observaciones)} observación(es) registrada(s)."
        )

        for indice, observacion in enumerate(observaciones):

            identificador = f"observacion_{indice}"

            self._observaciones_actuales[identificador] = observacion

            self.tabla_observaciones.insert(
                "",
                "end",
                iid=identificador,
                values=(
                    self.host.get(),
                    nombre_legible(observacion["prueba"]),
                    nombre_legible(observacion["valor"]),
                ),
            )

    def _seleccionar_observacion(self, _evento: object = None,) -> None:
        """Muestra la explicación de la observación seleccionada en la tabla."""

        seleccion = self.tabla_observaciones.selection()

        if not seleccion:
            return

        observacion = self._observaciones_actuales.get(seleccion[0])

        if observacion is None:
            return

        prueba = observacion["prueba"]
        valor = observacion["valor"]

        texto = (
            f"Observación: {nombre_legible(prueba)} = "
            f"{nombre_legible(valor)}\n\n"
            f"Interpretación:\n"
            f"{describir_observacion(prueba, valor)}"
        )

        self._mostrar_texto(self.salida_evidencias, texto)

    def _registrar_prueba(self) -> None:
        """Registra una observación y actualiza el historial visible."""

        try:
            host = self.host.get()
            prueba = self.prueba.get()
            valor = self.valor.get()

            self.motor.registrar_resultado(
                host,
                prueba,
                valor,
            )

            # Refrescar la tabla con lo que realmente tiene Prolog
            self._actualizar_tabla_observaciones()

            # Los diagnósticos anteriores podrían haber quedado desactualizados
            self._limpiar_tabla_diagnosticos()

            self.estado_general.set(
                f"Observación registrada: {host} / "
                f"{prueba} = {valor}."
            )

            # Mostrar la explicación de la nueva observación
            texto = (
                f"Observación registrada: {nombre_legible(prueba)} = "
                f"{nombre_legible(valor)}\n\n"
                f"Interpretación:\n"
                f"{describir_observacion(prueba, valor)}"
            )

            self._mostrar_texto(
                self.salida_evidencias,
                texto,
            )

        except (ValueError, ErrorRed) as exc:
            messagebox.showerror(
                "No se pudo registrar",
                str(exc),
                parent=self.raiz,
            )

    def _diagnosticar(self) -> None:
        try:
            if self.capa.get() == "todas":
                resultados = self.motor.diagnosticar(self.host.get())
            else:
                resultados = self.motor.diagnosticar_por_capa(
                    self.host.get(), self.capa.get()
                )

            self._limpiar_tabla_diagnosticos()
            for indice, item in enumerate(resultados):
                identificador = f"diag_{indice}"
                self._diagnosticos_actuales[identificador] = item
                self.tabla_diagnosticos.insert(
                    "",
                    "end",
                    iid=identificador,
                    values=(
                        nombre_legible(item["falla"]),
                        nombre_legible(item["nivel"]),
                    ),
                    tags=(item["nivel"],),
                )

            if resultados:

                self.estado_general.set(
                    f"Prolog dedujo {len(resultados)} conclusión(es) para "
                    f"{self.host.get()}."
                )

                # Seleccionar automáticamente el primer diagnóstico para que
                # su explicación y evidencias aparezcan sin otro click
                elementos = self.tabla_diagnosticos.get_children()

                if elementos:
                    self.tabla_diagnosticos.selection_set(elementos[0])
                    self.tabla_diagnosticos.focus(elementos[0])
                    self._seleccionar_diagnostico()

            else:

                self.estado_general.set(
                    "Análisis completado: no se dedujeron fallas con "
                    "las observaciones actuales."
                )

                self._mostrar_texto(
                    self.salida_evidencias,
                    mensaje_sin_diagnosticos(),
                )
        except (ValueError, ErrorRed) as exc:
            messagebox.showerror("Error de diagnóstico", str(exc), parent=self.raiz)

    def _limpiar_tabla_diagnosticos(self) -> None:
        for elemento in self.tabla_diagnosticos.get_children():
            self.tabla_diagnosticos.delete(elemento)
        self._diagnosticos_actuales.clear()
        self._mostrar_texto(self.salida_evidencias, "")

    def _seleccionar_diagnostico(self, _evento: object = None,) -> None:
        """Muestra la interpretación del diagnóstico y sus evidencias."""

        seleccion = self.tabla_diagnosticos.selection()

        if not seleccion:
            return

        item = self._diagnosticos_actuales.get(seleccion[0])

        if item is None:
            return

        falla = item["falla"]
        nivel = item["nivel"]
        evidencias = item["evidencias"]

        texto = (
            f"Diagnóstico: {nombre_legible(falla)}\n\n"
            f"Interpretación:\n"
            f"{describir_diagnostico(falla)}\n\n"
            f"Nivel de evidencia: {nombre_legible(nivel)}\n\n"
            f"Evidencias que activaron esta regla:\n"
            f"{formatear_evidencias(evidencias)}"
        )

        self._mostrar_texto(
            self.salida_evidencias,
            texto,
        )

    # Pestaña de planificación de rutas

    def _crear_pestana_rutas(self) -> None:
        marco = self.pestana_rutas
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(1, weight=1)

        tarjeta_ruta = self._crear_tarjeta(marco, "Calcular ruta y contingencia")
        tarjeta_ruta.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        formulario = ttk.Frame(tarjeta_ruta, style="Card.TFrame")
        formulario.grid(row=1, column=0, sticky="ew")
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        ttk.Label(formulario, text="Origen", style="Card.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=6
        )
        self.origen = tk.StringVar(value=self._valor_inicial("r1"))
        ttk.Combobox(
            formulario,
            textvariable=self.origen,
            values=self.nombres,
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", padx=(0, 20), pady=6)

        ttk.Label(formulario, text="Destino", style="Card.TLabel").grid(
            row=0, column=2, sticky="w", padx=(0, 8), pady=6
        )
        self.destino = tk.StringVar(value=self._valor_inicial("dns1"))
        ttk.Combobox(
            formulario,
            textvariable=self.destino,
            values=self.nombres,
            state="readonly",
        ).grid(row=0, column=3, sticky="ew", pady=6)

        botones = ttk.Frame(tarjeta_ruta, style="Card.TFrame")
        botones.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(
            botones,
            text="Planificar ruta alternativa",
            style="Accent.TButton",
            command=self._planificar,
        ).pack(side="left")

        tarjeta_enlace = self._crear_tarjeta(marco, "Simular una falla o recuperación de enlace")
        tarjeta_enlace.grid(row=1, column=0, sticky="nsew")
        tarjeta_enlace.columnconfigure(0, weight=1)
        tarjeta_enlace.rowconfigure(3, weight=1)

        formulario_enlace = ttk.Frame(tarjeta_enlace, style="Card.TFrame")
        formulario_enlace.grid(row=1, column=0, sticky="ew")
        formulario_enlace.columnconfigure(1, weight=1)

        etiquetas = [self._etiqueta_enlace(enlace) for enlace in self.enlaces]
        self._enlaces_por_etiqueta = {
            self._etiqueta_enlace(enlace): (enlace["a"], enlace["b"])
            for enlace in self.enlaces
        }
        ttk.Label(
            formulario_enlace, text="Enlace", style="Card.TLabel"
        ).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=6)
        self.enlace_seleccionado = tk.StringVar(
            value=etiquetas[0] if etiquetas else ""
        )
        self.combo_enlace = ttk.Combobox(
            formulario_enlace,
            textvariable=self.enlace_seleccionado,
            values=etiquetas,
            state="readonly",
        )
        self.combo_enlace.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=6)

        ttk.Label(
            formulario_enlace, text="Nuevo estado", style="Card.TLabel"
        ).grid(row=0, column=2, sticky="w", padx=(0, 8), pady=6)
        self.estado_enlace = tk.StringVar(value="caido")
        ttk.Combobox(
            formulario_enlace,
            textvariable=self.estado_enlace,
            values=["activo", "caido"],
            state="readonly",
            width=12,
        ).grid(row=0, column=3, sticky="ew", pady=6)
        ttk.Button(
            formulario_enlace,
            text="Actualizar enlace",
            command=self._actualizar_enlace,
        ).grid(row=0, column=4, sticky="e", padx=(12, 0), pady=6)

        ttk.Label(
            tarjeta_enlace,
            text="Estado actual de la topología",
            style="CardTitle.TLabel",
        ).grid(row=2, column=0, sticky="w", pady=(12, 6))
        tabla_marco = ttk.Frame(tarjeta_enlace, style="Card.TFrame")
        tabla_marco.grid(row=3, column=0, sticky="nsew")
        tabla_marco.columnconfigure(0, weight=1)
        tabla_marco.rowconfigure(0, weight=1)

        self.tabla_enlaces = ttk.Treeview(
            tabla_marco,
            columns=("extremos", "coste", "estado"),
            show="headings",
            height=5,
        )
        self.tabla_enlaces.heading("extremos", text="Enlace")
        self.tabla_enlaces.heading("coste", text="Coste")
        self.tabla_enlaces.heading("estado", text="Estado")
        self.tabla_enlaces.column("extremos", width=420, anchor="w")
        self.tabla_enlaces.column("coste", width=100, anchor="center")
        self.tabla_enlaces.column("estado", width=150, anchor="center")
        self.tabla_enlaces.tag_configure("activo", foreground=SUCCESS)
        self.tabla_enlaces.tag_configure("caido", foreground=ERROR)
        barra = ttk.Scrollbar(
            tabla_marco, orient="vertical", command=self.tabla_enlaces.yview
        )
        self.tabla_enlaces.configure(yscrollcommand=barra.set)
        self.tabla_enlaces.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")

        ttk.Label(
            tarjeta_enlace,
            text="Resultado de la planificación",
            style="CardTitle.TLabel",
        ).grid(row=4, column=0, sticky="w", pady=(12, 6))
        self.salida_rutas = self._crear_area_texto(tarjeta_enlace, altura=5)
        self.salida_rutas.grid(row=5, column=0, sticky="ew")

    def _valor_inicial(self, preferido: str) -> str:
        if preferido in self.nombres:
            return preferido
        return self.nombres[0] if self.nombres else ""

    @staticmethod
    def _etiqueta_enlace(enlace: dict[str, Any]) -> str:
        return f"{enlace['a']} — {enlace['b']}"

    def _actualizar_tabla_enlaces(self) -> None:
        if not hasattr(self, "tabla_enlaces"):
            return
        self.enlaces = self.motor.enlaces()
        for elemento in self.tabla_enlaces.get_children():
            self.tabla_enlaces.delete(elemento)
        self._enlaces_por_etiqueta = {}
        etiquetas: list[str] = []
        for indice, enlace in enumerate(self.enlaces):
            etiqueta = self._etiqueta_enlace(enlace)
            etiquetas.append(etiqueta)
            self._enlaces_por_etiqueta[etiqueta] = (enlace["a"], enlace["b"])
            estado = enlace["estado"]
            self.tabla_enlaces.insert(
                "",
                "end",
                iid=f"enlace_{indice}",
                values=(etiqueta, enlace["coste"], nombre_legible(estado)),
                tags=(estado,),
            )
        self.combo_enlace.configure(values=etiquetas)
        if self.enlace_seleccionado.get() not in etiquetas:
            self.enlace_seleccionado.set(etiquetas[0] if etiquetas else "")

    def _actualizar_enlace(self) -> None:
        try:
            extremos = self._enlaces_por_etiqueta.get(self.enlace_seleccionado.get())
            if extremos is None:
                raise ValueError("Selecciona un enlace válido de la topología.")
            self.motor.registrar_estado_enlace(
                extremos[0], extremos[1], self.estado_enlace.get()
            )
            self._actualizar_tabla_enlaces()
            self.estado_general.set(
                f"El enlace {extremos[0]} — {extremos[1]} ahora está "
                f"{self.estado_enlace.get()}."
            )
        except (ValueError, ErrorRed) as exc:
            messagebox.showerror("No se pudo actualizar", str(exc), parent=self.raiz)

    def _planificar(self) -> None:
        try:
            plan = self.motor.plan_contingencia(self.origen.get(), self.destino.get())
            texto = formatear_plan(plan)
            self._mostrar_texto(self.salida_rutas, texto)
            self.estado_general.set("Planificación calculada por el motor Prolog.")
        except (ValueError, ErrorRed) as exc:
            messagebox.showerror("Error de planificación", str(exc), parent=self.raiz)

    # Reinicio coordinado de las observaciones y los estados de enlaces

    def _reiniciar(self) -> None:
        try:
            self.motor.reiniciar()
            self._actualizar_tabla_observaciones()
            self._limpiar_tabla_diagnosticos()
            self._mostrar_texto(self.salida_rutas, "")
            self._actualizar_tabla_enlaces()
            self.estado_general.set(
                "Sesión reiniciada: se limpiaron observaciones y estados dinámicos."
            )
        except (ValueError, ErrorRed) as exc:
            messagebox.showerror("No se pudo limpiar", str(exc), parent=self.raiz)


def main() -> None:
    """Construye la ventana solo cuando se ejecuta el módulo como programa."""
    try:
        raiz = tk.Tk()
    except tk.TclError as exc:
        print(
            "No hay un servidor gráfico disponible. En WSL utiliza WSLg o un "
            "servidor X configurado. Las pruebas automáticas no necesitan abrir "
            "la ventana.",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    try:
        motor = RedInteligente()
        AplicacionRed(raiz, motor)
    except (RuntimeError, ErrorRed, FileNotFoundError) as exc:
        messagebox.showerror(
            "No se pudo iniciar la aplicación", str(exc), parent=raiz
        )
        raiz.destroy()
        return

    raiz.mainloop()

if __name__ == "__main__":
    main()