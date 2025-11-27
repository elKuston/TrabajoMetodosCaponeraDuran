# -*- coding: utf-8 -*-
"""
Este archivo contiene todas las funciones matemáticas puras para los cálculos de interpolación.
No depende de ninguna otra parte de la aplicación (Modelo, Vista, Controlador).
Utiliza la librería NumPy para realizar operaciones matriciales eficientes.
"""
import numpy as np

# --- Interpolación Lineal ---

def calcular_coeficientes_lineales(puntos_x, puntos_y):
    """
    Calcula los coeficientes (pendiente 'm' y ordenada en el origen 'b') para cada
    segmento de recta que conecta los puntos consecutivos.
    Ecuación: y = mx + b
    """
    coeficientes = []
    for i in range(len(puntos_x) - 1):
        m = (puntos_y[i+1] - puntos_y[i]) / (puntos_x[i+1] - puntos_x[i])
        b = puntos_y[i] - puntos_x[i] * m
        coeficientes.append([m, b])
    return np.matrix(coeficientes)

def obtener_puntos_interpolacion_lineal(puntos_x, puntos_y):
    """
    Para la interpolación lineal, los puntos a dibujar son simplemente los propios
    puntos de entrada, ya que la biblioteca gráfica los une con líneas rectas.
    """
    return puntos_x, puntos_y

# --- Interpolación Cuadrática ---

def calcular_coeficientes_cuadratico(puntos_x, puntos_y):
    """
    Calcula los coeficientes (a, b, c) para cada parábola que pasa por
    puntos consecutivos, asegurando continuidad en la primera derivada.
    Ecuación: y = ax^2 + bx + c
    """
    coeficientes = []
    # El primer segmento se asume con a=0 (lineal) para iniciar el cálculo
    a0 = 0
    b0 = (puntos_y[1] - puntos_y[0]) / (puntos_x[1] - puntos_x[0])
    c0 = puntos_y[0] - b0 * puntos_x[0]
    coeficientes.append([a0, b0, c0])

    for i in range(1, len(puntos_x) - 1):
        a_pre, b_pre, c_pre = coeficientes[-1]
        # Fórmula derivada para mantener la continuidad de la pendiente
        a = ((puntos_y[i+1] - puntos_y[i]) - (2 * a_pre * puntos_x[i] + b_pre) * (puntos_x[i+1] - puntos_x[i])) / (puntos_x[i+1] - puntos_x[i])**2
        b = 2 * puntos_x[i] * (a_pre - a) + b_pre
        c = puntos_y[i] - a * puntos_x[i]**2 - b * puntos_x[i]
        coeficientes.append([a, b, c])
        
    return np.matrix(coeficientes).reshape((len(puntos_x) - 1, 3))

def obtener_puntos_funcion_cuadratica(coeficientes, puntos_x):
    """
    Genera una serie de puntos suaves para dibujar las parábolas, evaluando la
    función cuadrática en muchos puntos intermedios para cada segmento.
    """
    plot_x, plot_y = [], []
    for i, segmento in enumerate(coeficientes):
        a, b, c = segmento.tolist()[0]
        x_ini, x_fin = puntos_x[i], puntos_x[i+1]
        # Genera 100 puntos por segmento para una curva suave
        for x in np.linspace(x_ini, x_fin, 100):
            plot_x.append(x)
            plot_y.append(a * x**2 + b * x + c)
    return plot_x, plot_y

# --- Interpolación Cúbica (Splines) ---

def _obtener_posicion(letra: str, numero: int) -> int:
    """Función auxiliar para mapear coeficientes (a,b,c,d) a índices en la matriz."""
    letras = 'abcd'
    assert letra in letras
    return 4 * numero + letras.index(letra)

def _generar_ecuaciones_spline_cubico(puntos_x: list, puntos_y: list) -> (np.matrix, np.array):
    """
    Construye el sistema de ecuaciones lineales necesario para resolver los
    coeficientes de los splines cúbicos. Se basa en las siguientes condiciones:
    1. La curva debe pasar por todos los puntos.
    2. La primera derivada debe ser continua en los puntos interiores.
    3. La segunda derivada debe ser continua en los puntos interiores.
    4. La segunda derivada en los extremos es cero (spline natural).
    """
    n_puntos = len(puntos_x)
    n_segmentos = n_puntos - 1
    n_incognitas = 4 * n_segmentos
    
    ecuaciones = []
    salidas = np.zeros(n_incognitas)

    # Condición 1: Pasar por el punto inicial de cada segmento
    for i in range(n_segmentos):
        x = puntos_x[i]
        eq = np.zeros(n_incognitas)
        eq[_obtener_posicion('a', i)] = x**3
        eq[_obtener_posicion('b', i)] = x**2
        eq[_obtener_posicion('c', i)] = x
        eq[_obtener_posicion('d', i)] = 1
        ecuaciones.append(eq)
        salidas[len(ecuaciones)-1] = puntos_y[i]

    # Condición 1: Pasar por el punto final de cada segmento
    for i in range(n_segmentos):
        x = puntos_x[i+1]
        eq = np.zeros(n_incognitas)
        eq[_obtener_posicion('a', i)] = x**3
        eq[_obtener_posicion('b', i)] = x**2
        eq[_obtener_posicion('c', i)] = x
        eq[_obtener_posicion('d', i)] = 1
        ecuaciones.append(eq)
        salidas[len(ecuaciones)-1] = puntos_y[i+1]

    # Condición 2: Continuidad de la primera derivada en puntos interiores
    for i in range(n_segmentos - 1):
        x = puntos_x[i+1]
        eq = np.zeros(n_incognitas)
        eq[_obtener_posicion('a', i)] = 3 * x**2
        eq[_obtener_posicion('b', i)] = 2 * x
        eq[_obtener_posicion('c', i)] = 1
        eq[_obtener_posicion('a', i+1)] = -3 * x**2
        eq[_obtener_posicion('b', i+1)] = -2 * x
        eq[_obtener_posicion('c', i+1)] = -1
        ecuaciones.append(eq)

    # Condición 3: Continuidad de la segunda derivada en puntos interiores
    for i in range(n_segmentos - 1):
        x = puntos_x[i+1]
        eq = np.zeros(n_incognitas)
        eq[_obtener_posicion('a', i)] = 6 * x
        eq[_obtener_posicion('b', i)] = 2
        eq[_obtener_posicion('a', i+1)] = -6 * x
        eq[_obtener_posicion('b', i+1)] = -2
        ecuaciones.append(eq)

    # Condición 4: Segunda derivada nula en los extremos (spline natural)
    eq_inicio = np.zeros(n_incognitas)
    eq_inicio[_obtener_posicion('a', 0)] = 6 * puntos_x[0]
    eq_inicio[_obtener_posicion('b', 0)] = 2
    ecuaciones.append(eq_inicio)

    eq_fin = np.zeros(n_incognitas)
    eq_fin[_obtener_posicion('a', n_segmentos - 1)] = 6 * puntos_x[-1]
    eq_fin[_obtener_posicion('b', n_segmentos - 1)] = 2
    ecuaciones.append(eq_fin)

    return np.matrix(ecuaciones), salidas

def calcualar_coeficientes_cubicos(puntos_x, puntos_y):
    """
    Resuelve el sistema de ecuaciones para encontrar los coeficientes (a,b,c,d)
    de cada segmento del spline cúbico.
    """
    ecuaciones, salidas = _generar_ecuaciones_spline_cubico(puntos_x, puntos_y)
    # Resuelve el sistema Ax = B usando la inversa de A
    solucion = np.linalg.inv(ecuaciones) @ salidas.T
    return solucion.reshape((len(puntos_x) - 1, 4))

def obtener_puntos_funcion_cubica(coeficientes, puntos_x):
    """
    Genera puntos suaves para dibujar los splines cúbicos, evaluando la
    función cúbica en muchos puntos intermedios para cada segmento.
    """
    plot_x, plot_y = [], []
    for i, segmento in enumerate(coeficientes):
        a, b, c, d = segmento.tolist()[0]
        x_ini, x_fin = puntos_x[i], puntos_x[i+1]
        for x in np.linspace(x_ini, x_fin, 100):
            plot_x.append(x)
            plot_y.append(a * x**3 + b * x**2 + c * x + d)
    return plot_x, plot_y
