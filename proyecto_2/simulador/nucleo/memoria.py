"""Memoria direccionable por byte, little-endian, como en RISC-V."""


class ErrorMemoria(Exception):
    pass


class Memoria:
    def __init__(self, tamano_bytes: int):
        self.datos = bytearray(tamano_bytes)
        # Dirección más alta escrita: la interfaz muestra la memoria
        # "desde 0 hasta la última celda" (especificación, punto 11e).
        self.ultima_direccion = -1

    @property
    def tamano(self) -> int:
        return len(self.datos)

    def _validar(self, direccion: int, n_bytes: int) -> None:
        if direccion < 0 or direccion + n_bytes > len(self.datos):
            raise ErrorMemoria(
                f"Acceso fuera de rango: 0x{direccion:08x} ({n_bytes} bytes), "
                f"tamaño de memoria {len(self.datos)} bytes"
            )

    def leer(self, direccion: int, n_bytes: int, con_signo: bool = False) -> int:
        self._validar(direccion, n_bytes)
        return int.from_bytes(self.datos[direccion:direccion + n_bytes], "little", signed=con_signo)

    def escribir(self, direccion: int, valor: int, n_bytes: int) -> None:
        self._validar(direccion, n_bytes)
        valor &= (1 << (8 * n_bytes)) - 1
        self.datos[direccion:direccion + n_bytes] = valor.to_bytes(n_bytes, "little")
        self.ultima_direccion = max(self.ultima_direccion, direccion + n_bytes - 1)

    def cargar_imagen(self, direccion: int, imagen: bytes) -> None:
        """Copia un bloque (p. ej. el segmento de datos) sin pasar por escribir()."""
        self._validar(direccion, len(imagen))
        self.datos[direccion:direccion + len(imagen)] = imagen
        if imagen:
            self.ultima_direccion = max(self.ultima_direccion, direccion + len(imagen) - 1)

    def palabras(self, desde: int, hasta: int) -> list[tuple[int, int]]:
        """Lista (dirección, valor) de palabras de 32 bits en [desde, hasta]."""
        inicio = desde - desde % 4
        return [(d, self.leer(d, 4)) for d in range(inicio, min(hasta + 1, len(self.datos) - 3), 4)]
