class ErrorEnsamblador(Exception):
    """Error en el código fuente; la interfaz lo muestra con su número de línea."""

    def __init__(self, numero_linea: int, mensaje: str):
        super().__init__(f"Línea {numero_linea}: {mensaje}")
        self.numero_linea = numero_linea
        self.mensaje = mensaje
