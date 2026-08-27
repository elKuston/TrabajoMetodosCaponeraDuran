# -*- coding: utf-8 -*-
"""
Este archivo define las clases de la Vista, que construyen la interfaz gráfica
con la que el usuario interactúa, siguiendo el patrón Modelo-Vista-Controlador (MVC).

La Vista es responsable de:
- Definir y organizar todos los elementos gráficos (botones, menús, gráficos, etc.).
- Capturar las interacciones del usuario (clics, movimientos del ratón, etc.).
- Delegar el manejo de estas interacciones al Controlador. No contiene lógica de negocio.
- Actualizar su estado únicamente cuando el Controlador se lo ordena.
"""
from PyQt6.QtCore import Qt, QLocale
from PyQt6.QtGui import QDoubleValidator, QFont, QAction
from modelo import Modelo
from PyQt6.QtWidgets import (QMainWindow, QPushButton, QHBoxLayout, QWidget, QVBoxLayout,
                             QLabel, QComboBox, QMessageBox, QLineEdit, QScrollArea,
                             QSizePolicy, QFileDialog, QDialog, QFormLayout, QDialogButtonBox)
import pyqtgraph as pg


class VentanaPrincipal(QMainWindow):
    """
    La ventana principal de la aplicación. Contiene el gráfico y el panel lateral.
    """
    def __init__(self, controlador):
        super().__init__()
        self.controlador = controlador
        self.pos_raton_x = 0
        self.pos_raton_y = 0
        self.setWindowTitle('Calculadora de Interpolaciones')

        # --- Barra de Menú ---
        barra_menu = self.menuBar()
        menu_archivo = barra_menu.addMenu('Archivo')

        accion_importar = QAction('Importar', self)
        accion_importar.triggered.connect(self.importar_puntos)
        menu_archivo.addAction(accion_importar)

        accion_exportar = QAction('Exportar', self)
        accion_exportar.triggered.connect(self.exportar_puntos)
        menu_archivo.addAction(accion_exportar)

        # --- Diseño Principal ---
        widget_central = QWidget()
        layout_principal = QHBoxLayout()
        self.grafico = pg.PlotWidget()

        # --- Panel Lateral ---
        panel_derecho = QWidget()
        panel_derecho.setMinimumWidth(300)
        panel_derecho.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
        layout_panel_derecho = QVBoxLayout(panel_derecho)

        # Desplegable para seleccionar el tipo de interpolación
        desplegable_interpolacion = QComboBox()
        desplegable_interpolacion.addItems([item.value for item in Modelo.TipoInterpolacion])
        desplegable_interpolacion.currentTextChanged.connect(self.cambiar_modo_interpolacion)
        layout_panel_derecho.addWidget(desplegable_interpolacion)

        # --- Lista de Puntos ---
        layout_panel_derecho.addWidget(QLabel('Puntos:'))
        self.contenedor_puntos = QWidget()
        self.contenedor_puntos.setLayout(QVBoxLayout())
        self.contenedor_puntos.layout().setContentsMargins(0, 0, 0, 0)
        area_scroll_puntos = QScrollArea()
        area_scroll_puntos.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area_scroll_puntos.setWidgetResizable(True)
        area_scroll_puntos.setWidget(self.contenedor_puntos)
        layout_panel_derecho.addWidget(area_scroll_puntos, 3)  # Stretch factor de 3 (75%)

        btn_anadir_punto = QPushButton('Añadir Punto')
        btn_anadir_punto.clicked.connect(self.anadir_punto_desde_panel)
        layout_panel_derecho.addWidget(btn_anadir_punto)

        # --- Lista de Coeficientes ---
        layout_panel_derecho.addWidget(QLabel('Coeficientes:'))
        self.etiqueta_coeficientes = QLabel()
        self.etiqueta_coeficientes.setFont(QFont("Courier"))
        self.etiqueta_coeficientes.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.etiqueta_coeficientes.setWordWrap(False)
        area_scroll_coeficientes = QScrollArea()
        area_scroll_coeficientes.setWidgetResizable(True)
        area_scroll_coeficientes.setWidget(self.etiqueta_coeficientes)
        layout_panel_derecho.addWidget(area_scroll_coeficientes, 1)  # Stretch factor de 1 (25%)

        btn_limpiar = QPushButton('Limpiar')
        btn_limpiar.clicked.connect(self.limpiar_puntos)
        layout_panel_derecho.addWidget(btn_limpiar)

        # --- Ensamblaje Final del Layout ---
        layout_principal.addWidget(self.grafico)
        layout_principal.addWidget(panel_derecho)

        # --- Miras del Gráfico ---
        self.mira_vertical = pg.InfiniteLine(angle=90, movable=False)
        self.mira_horizontal = pg.InfiniteLine(angle=0, movable=False)
        self.anadir_miras_al_grafico()

        # Proxies para manejar eventos del ratón de forma eficiente
        self.proxy_movimiento = pg.SignalProxy(self.grafico.scene().sigMouseMoved, rateLimit=60, slot=self.movimiento_raton)
        self.proxy_clic = pg.SignalProxy(self.grafico.scene().sigMouseClicked, rateLimit=60, slot=self.clic_raton)

        widget_central.setLayout(layout_principal)
        self.setCentralWidget(widget_central)

    # --- Métodos que envían acciones al Controlador ---

    def importar_puntos(self):
        """Abre un diálogo para seleccionar un archivo y le pasa la ruta al controlador."""
        ruta_archivo, _ = QFileDialog.getOpenFileName(self, "Importar Puntos", "", "Archivos de Texto (*.txt)")
        if ruta_archivo:
            self.controlador.importar_puntos(ruta_archivo)

    def exportar_puntos(self):
        """Abre un diálogo para guardar un archivo y le pasa la ruta al controlador."""
        ruta_archivo, _ = QFileDialog.getSaveFileName(self, "Exportar Puntos", "", "Archivos de Texto (*.txt)")
        if ruta_archivo:
            self.controlador.exportar_puntos(ruta_archivo)

    def anadir_punto_desde_panel(self):
        """Abre un diálogo para que el usuario introduzca un punto manualmente."""
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Añadir Punto")
        formulario = QFormLayout(dialogo)
        input_x = QLineEdit(dialogo)
        input_y = QLineEdit(dialogo)
        
        # Validador para asegurar que solo se introducen números con punto decimal
        validador_decimal = QDoubleValidator()
        validador_decimal.setNotation(QDoubleValidator.Notation.StandardNotation)
        validador_decimal.setLocale(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))
        input_x.setValidator(validador_decimal)
        input_y.setValidator(validador_decimal)
        
        formulario.addRow("X:", input_x)
        formulario.addRow("Y:", input_y)
        
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialogo)
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        formulario.addRow(botones)
        
        if dialogo.exec():
            try:
                x = float(input_x.text())
                y = float(input_y.text())
                self.controlador.anadir_punto(x, y)
            except ValueError:
                self.mostrar_advertencia("Entrada inválida. Por favor, ingrese números válidos.")

    def cambiar_modo_interpolacion(self, valor):
        """Informa al controlador del cambio en el modo de interpolación."""
        self.controlador.cambiar_modo_interpolacion(Modelo.TipoInterpolacion(valor))

    def limpiar_puntos(self):
        """Informa al controlador que debe limpiar los puntos."""
        self.controlador.limpiar_puntos()

    def movimiento_raton(self, evento):
        """Registra la posición del ratón sobre el gráfico."""
        pos = evento[0]
        if self.grafico.sceneBoundingRect().contains(pos):
            punto_mapeado = self.grafico.getPlotItem().vb.mapSceneToView(pos)
            self.pos_raton_x = punto_mapeado.x()
            self.pos_raton_y = punto_mapeado.y()
            self.mira_vertical.setPos(self.pos_raton_x)
            self.mira_horizontal.setPos(self.pos_raton_y)

    def clic_raton(self, evento):
        """Informa al controlador que se ha hecho clic para añadir un punto."""
        self.controlador.anadir_punto(self.pos_raton_x, self.pos_raton_y)

    # --- Métodos llamados por el Controlador para actualizar la UI ---

    def actualizar_lista_puntos(self, puntos):
        """
        Redibuja la lista de widgets de puntos en el panel lateral.
        Este método es clave para la sincronización.
        """
        layout = self.contenedor_puntos.layout()
        # Limpia los widgets antiguos
        for i in reversed(range(layout.count())):
            item = layout.takeAt(i)
            if item.widget():
                item.widget().setParent(None)
            else:
                layout.removeItem(item) # Elimina el 'stretch'

        # Crea los nuevos widgets a partir de los datos del modelo
        for x, y in puntos:
            widget_punto = WidgetPunto(self.controlador, x, y)
            layout.addWidget(widget_punto)

        layout.addStretch() # Añade un espacio flexible al final para alinear arriba

    def modificar_puntos_del_grafico(self, x, y, x_interp, y_interp):
        """Limpia y redibuja el gráfico con los nuevos puntos y la línea de interpolación."""
        self.grafico.clear()
        self.anadir_miras_al_grafico()

        puntos_grafico = pg.ScatterPlotItem(size=10, brush=pg.mkBrush('r'), symbol='o')
        puntos_grafico.setData(x, y)
        self.grafico.addItem(puntos_grafico)

        self.grafico.plot(x_interp, y_interp)

    def anadir_miras_al_grafico(self):
        """Añade las líneas de la mira (crosshair) al gráfico."""
        self.grafico.addItem(self.mira_vertical, ignoreBounds=True)
        self.grafico.addItem(self.mira_horizontal, ignoreBounds=True)

    def mostrar_advertencia(self, mensaje: str):
        """Muestra un cuadro de diálogo de advertencia."""
        QMessageBox.warning(self, 'Error', mensaje)

    def actualizar_coeficientes(self, coeficientes):
        """Actualiza el texto en la etiqueta de coeficientes."""
        self.etiqueta_coeficientes.setText(coeficientes)


class WidgetPunto(QWidget):
    """
    Un widget personalizado que representa un único punto en la lista del panel lateral.
    Contiene dos campos de texto para las coordenadas y un botón para eliminar.
    """
    def __init__(self, controlador, x, y):
        super().__init__()
        self.controlador = controlador
        self.x_original = x
        self.y_original = y

        layout = QHBoxLayout()
        validador_decimal = QDoubleValidator()
        validador_decimal.setNotation(QDoubleValidator.Notation.StandardNotation)
        validador_decimal.setLocale(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))

        self.caja_texto_x = QLineEdit()
        self.caja_texto_x.setValidator(validador_decimal)
        self.caja_texto_x.setText(f"{x:.2f}")

        self.caja_texto_y = QLineEdit()
        self.caja_texto_y.setValidator(validador_decimal)
        self.caja_texto_y.setText(f"{y:.2f}")

        # La actualización se dispara cuando el usuario termina de editar (pulsa Enter o pierde el foco)
        self.caja_texto_x.editingFinished.connect(self.actualizar_punto)
        self.caja_texto_y.editingFinished.connect(self.actualizar_punto)

        self.btn_eliminar = QPushButton('Eliminar')
        self.btn_eliminar.clicked.connect(self.eliminar_punto)

        layout.addWidget(self.caja_texto_x)
        layout.addWidget(self.caja_texto_y)
        layout.addWidget(self.btn_eliminar)
        self.setLayout(layout)

    def actualizar_punto(self):
        """Informa al controlador de que este punto debe ser actualizado."""
        try:
            x_nuevo = float(self.caja_texto_x.text())
            y_nuevo = float(self.caja_texto_y.text())
            
            # No hacer nada si los valores no han cambiado
            if x_nuevo == self.x_original and y_nuevo == self.y_original:
                return
            
            # Si la actualización falla (p.ej. 'x' duplicada), revierte los cambios
            if not self.controlador.actualizar_punto(self.x_original, self.y_original, x_nuevo, y_nuevo):
                self.caja_texto_x.setText(f"{self.x_original:.2f}")
                self.caja_texto_y.setText(f"{self.y_original:.2f}")
        except ValueError:
            self.controlador.mostrar_advertencia("Entrada inválida.")
            self.caja_texto_x.setText(f"{self.x_original:.2f}")
            self.caja_texto_y.setText(f"{self.y_original:.2f}")

    def eliminar_punto(self):
        """Informa al controlador de que este punto debe ser eliminado."""
        self.controlador.eliminar_punto(self.x_original, self.y_original)
