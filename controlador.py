# -*- coding: utf-8 -*-
"""
Este archivo define la clase Controlador, que actúa como intermediario entre el
Modelo y la Vista en el patrón de diseño Modelo-Vista-Controlador (MVC).

El Controlador es responsable de:
- Inicializar la aplicación, creando instancias del Modelo y de la Vista.
- Recibir las acciones del usuario desde la Vista (ej: clic en un botón).
- Invocar los métodos apropiados en el Modelo para manejar esas acciones.
- Recibir notificaciones del Modelo y ordenar a la Vista que se actualice.
"""
import sys
from PyQt6.QtWidgets import QApplication
from modelo import Modelo
from vista import VentanaPrincipal


class Controlador:
    def __init__(self):
        """
        Inicializa el Controlador.
        - Crea una instancia del Modelo, pasándole una referencia a sí mismo.
        - Crea la aplicación PyQt y la VentanaPrincipal (la Vista).
        - Muestra la ventana y comienza el bucle de eventos de la aplicación.
        """
        self.modelo = Modelo(self)
        app = QApplication(sys.argv)
        self.ventana = VentanaPrincipal(self)
        self.ventana.show()
        app.exec()

    # --- Métodos llamados por la Vista para interactuar con el Modelo ---

    def anadir_punto(self, x, y):
        """Pide al modelo que añada un nuevo punto."""
        self.modelo.anadir_punto(x, y)

    def eliminar_punto(self, x, y):
        """Pide al modelo que elimine un punto."""
        self.modelo.eliminar_punto(x, y)

    def actualizar_punto(self, x_antiguo, y_antiguo, x_nuevo, y_nuevo):
        """Pide al modelo que actualice las coordenadas de un punto."""
        return self.modelo.actualizar_punto(x_antiguo, y_antiguo, x_nuevo, y_nuevo)

    def limpiar_puntos(self):
        """Pide al modelo que elimine todos los puntos."""
        self.modelo.limpiar_puntos()

    def cambiar_modo_interpolacion(self, valor: Modelo.TipoInterpolacion):
        """Pide al modelo que cambie el tipo de interpolación."""
        self.modelo.cambiar_modo_interpolacion(valor)

    def importar_puntos(self, ruta_archivo):
        """Pide al modelo que importe puntos desde un archivo."""
        self.modelo.importar_puntos(ruta_archivo)

    def exportar_puntos(self, ruta_archivo):
        """Pide al modelo que exporte los puntos actuales a un archivo."""
        self.modelo.exportar_puntos(ruta_archivo)

    # --- Métodos llamados por el Modelo para actualizar la Vista ---

    def actualizar_vista(self):
        """
        Este es el método central para sincronizar la vista con el modelo.
        - Obtiene la lista de puntos actualizada del modelo.
        - Le dice a la ventana que actualice la lista de widgets de puntos.
        - Le dice al modelo que recalcule y redibuje el gráfico.
        """
        puntos = self.modelo.obtener_puntos()
        self.ventana.actualizar_lista_puntos(puntos)
        self.modelo._redibujar_grafico()

    def modificar_puntos_dibujados(self, x, y, x_interp, y_interp):
        """Pasa los datos del gráfico del modelo a la vista para que se dibujen."""
        self.ventana.modificar_puntos_del_grafico(x, y, x_interp, y_interp)

    def actualizar_coeficientes(self, texto):
        """Pasa el texto de los coeficientes del modelo a la vista."""
        self.ventana.actualizar_coeficientes(texto)

    def mostrar_advertencia(self, mensaje: str):
        """Le dice a la vista que muestre un cuadro de diálogo de advertencia."""
        self.ventana.mostrar_advertencia(mensaje)
