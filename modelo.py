# -*- coding: utf-8 -*-
"""
Este archivo define la clase Modelo, que representa el corazón de la lógica de negocio
y el estado de la aplicación, siguiendo el patrón de diseño Modelo-Vista-Controlador (MVC).

El Modelo es responsable de:
- Almacenar y gestionar los datos (en este caso, la lista de puntos).
- Implementar la lógica de negocio (añadir, eliminar, actualizar puntos).
- Realizar los cálculos de interpolación llamando al módulo de matemáticas.
- Notificar al Controlador cuando su estado cambia para que la Vista pueda ser actualizada.
- No tiene conocimiento directo de la Vista.
"""
from enum import Enum
import matematicas


class Modelo:
    """
    Clase que encapsula el estado y la lógica de la aplicación.
    Es la única fuente de verdad para la lista de puntos.
    """

    # Enum para definir los tipos de interpolación disponibles de forma clara y segura.
    class TipoInterpolacion(Enum):
        LINEAL = 'Lineal'
        CUADRATICA = 'Cuadrática'
        CUBICA = 'Cúbica'

    def __init__(self, controlador):
        """
        Inicializa el Modelo.
        - Recibe una referencia al controlador para poder notificarle los cambios.
        - 'puntos' es la lista central que almacena todas las coordenadas (x, y).
        - '_tipo_interpolacion' almacena el modo de interpolación actual.
        """
        self.controlador = controlador
        self.puntos = []  # Única fuente de verdad para los puntos.
        self._tipo_interpolacion = self.TipoInterpolacion.LINEAL

    def obtener_puntos(self):
        """Devuelve una copia de la lista de puntos para evitar modificaciones externas."""
        return self.puntos.copy()

    def anadir_punto(self, x, y):
        """
        Añade un nuevo punto a la lista, evitando abscisas duplicadas.
        Si el punto es válido y se añade, notifica al controlador para que actualice la vista.
        """
        if any(p[0] == x for p in self.puntos):
            self.controlador.mostrar_advertencia(f'No se pueden añadir dos puntos con la misma abscisa: ({x})')
            return False
        self.puntos.append((x, y))
        self._reordenar_puntos()
        self.controlador.actualizar_vista()  # Notifica al controlador del cambio.
        return True

    def eliminar_punto(self, x, y):
        """Elimina un punto de la lista y notifica al controlador."""
        punto_a_eliminar = (x, y)
        if punto_a_eliminar in self.puntos:
            self.puntos.remove(punto_a_eliminar)
            self.controlador.actualizar_vista()

    def actualizar_punto(self, x_antiguo, y_antiguo, x_nuevo, y_nuevo):
        """
        Actualiza las coordenadas de un punto existente.
        Valida que la nueva abscisa no exista ya en otro punto.
        """
        if x_nuevo != x_antiguo and any(p[0] == x_nuevo for p in self.puntos):
            self.controlador.mostrar_advertencia(f'La abscisa {x_nuevo} ya existe.')
            return False
        try:
            indice = self.puntos.index((x_antiguo, y_antiguo))
            self.puntos[indice] = (x_nuevo, y_nuevo)
            self._reordenar_puntos()
            self.controlador.actualizar_vista()
            return True
        except ValueError:
            self.controlador.mostrar_advertencia(f'No se encontró el punto ({x_antiguo}, {y_antiguo}) para actualizar.')
            return False

    def _redibujar_grafico(self):
        """
        Calcula la interpolación y pide al controlador que actualice el gráfico y los coeficientes.
        Este método es el núcleo de los cálculos que se visualizan.
        """
        if not self.puntos:
            self.controlador.modificar_puntos_dibujados([], [], [], [])
            self.controlador.actualizar_coeficientes('')
            return

        x = [p[0] for p in self.puntos]
        y = [p[1] for p in self.puntos]

        puntos_interpolados_x = []
        puntos_interpolados_y = []
        texto_coeficientes = ''

        # Selecciona el método de cálculo basado en el tipo de interpolación.
        match self._tipo_interpolacion:
            case self.TipoInterpolacion.LINEAL:
                if len(x) > 1:
                    datos_coef = matematicas.calcular_coeficientes_lineales(x, y)
                    puntos_interpolados_x, puntos_interpolados_y = matematicas.obtener_puntos_interpolacion_lineal(x, y)
                    texto_coeficientes = '\n'.join(
                        [f"m={m:<8.2f} b={b:<8.2f}" for (m, b) in [s.tolist()[0] for s in datos_coef]]
                    )
            case self.TipoInterpolacion.CUADRATICA:
                if len(x) > 1:
                    datos_coef = matematicas.calcular_coeficientes_cuadratico(x, y)
                    puntos_interpolados_x, puntos_interpolados_y = matematicas.obtener_puntos_funcion_cuadratica(datos_coef, x)
                    texto_coeficientes = '\n'.join(
                        [f"a={a:<8.2f} b={b:<8.2f} c={c:<8.2f}" for (a, b, c) in [s.tolist()[0] for s in datos_coef]]
                    )
            case self.TipoInterpolacion.CUBICA:
                if len(x) > 2:
                    datos_coef = matematicas.calcualar_coeficientes_cubicos(x, y)
                    puntos_interpolados_x, puntos_interpolados_y = matematicas.obtener_puntos_funcion_cubica(datos_coef, x)
                    texto_coeficientes = '\n'.join(
                        [f"a={a:<8.2f} b={b:<8.2f} c={c:<8.2f} d={d:<8.2f}" for (a, b, c, d) in [s.tolist()[0] for s in datos_coef]]
                    )

        # Envía los resultados al controlador para que los pase a la vista.
        self.controlador.modificar_puntos_dibujados(x, y, puntos_interpolados_x, puntos_interpolados_y)
        self.controlador.actualizar_coeficientes(texto_coeficientes)

    def _reordenar_puntos(self):
        """Ordena la lista de puntos basándose en su coordenada x."""
        self.puntos.sort(key=lambda p: p[0])

    def limpiar_puntos(self):
        """Elimina todos los puntos y notifica al controlador."""
        self.puntos.clear()
        self.controlador.actualizar_vista()

    def cambiar_modo_interpolacion(self, valor: TipoInterpolacion):
        """Actualiza el tipo de interpolación y lanza un redibujado."""
        self._tipo_interpolacion = valor
        self._redibujar_grafico()

    def importar_puntos(self, ruta_archivo):
        """
        Lee un archivo de texto para importar puntos.
        El archivo debe tener un formato 'x,y' por cada línea.
        Reemplaza la lista de puntos actual y actualiza la vista.
        """
        try:
            nuevos_puntos = []
            with open(ruta_archivo, 'r') as f:
                for i, linea in enumerate(f):
                    linea = linea.strip()
                    if not linea:
                        continue
                    partes = linea.split(',')
                    if len(partes) != 2:
                        raise ValueError(f"La línea {i+1} no tiene el formato x,y")
                    x = float(partes[0])
                    y = float(partes[1])
                    if any(p[0] == x for p in nuevos_puntos):
                        raise ValueError(f"La abscisa {x} en la línea {i+1} está duplicada en el archivo.")
                    nuevos_puntos.append((x, y))
            
            self.puntos = nuevos_puntos
            self._reordenar_puntos()
            self.controlador.actualizar_vista()

        except FileNotFoundError:
            self.controlador.mostrar_advertencia(f"No se encontró el archivo: {ruta_archivo}")
        except ValueError as e:
            self.controlador.mostrar_advertencia(f"Error al procesar el archivo: {e}")
        except Exception as e:
            self.controlador.mostrar_advertencia(f"Ocurrió un error inesperado: {e}")

    def exportar_puntos(self, ruta_archivo):
        """Guarda la lista de puntos actual en un archivo de texto."""
        try:
            with open(ruta_archivo, 'w') as f:
                for x, y in self.puntos:
                    f.write(f"{x},{y}\n")
        except Exception as e:
            self.controlador.mostrar_advertencia(f"No se pudo guardar el archivo: {e}")
