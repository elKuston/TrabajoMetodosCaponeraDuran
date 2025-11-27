# -*- coding: utf-8 -*-
"""
Este es el archivo principal y punto de entrada de la aplicación.

Su única responsabilidad es instanciar la clase `Controlador`, que a su vez
se encarga de construir y poner en marcha el resto de la aplicación
(Modelo y Vista).
"""
from controlador import Controlador

def main():
    """Función principal que crea el controlador."""
    Controlador()

# Esta construcción estándar de Python asegura que el código dentro del bloque
# solo se ejecute cuando el script es ejecutado directamente.
if __name__ == '__main__':
    main()
