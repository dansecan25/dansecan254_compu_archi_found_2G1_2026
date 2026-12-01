"""Bancos de registros de RV32GC: enteros x0-x31 y punto flotante f0-f31."""

from constants.registros import (
    ALIAS_ENTEROS,
    BANCO_ENTERO,
    BANCO_FLOTANTE,
    NOMBRES_ABI_ENTEROS,
    NOMBRES_ABI_FLOTANTES,
    REGISTRO_CERO,
)
from utils.bits import MASCARA_32, MASCARA_64

_POR_NOMBRE = {nombre: (BANCO_ENTERO, i) for nombre, i in ALIAS_ENTEROS.items()}
for _i in range(32):
    _POR_NOMBRE[f"x{_i}"] = _POR_NOMBRE[NOMBRES_ABI_ENTEROS[_i]] = (BANCO_ENTERO, _i)
    _POR_NOMBRE[f"f{_i}"] = _POR_NOMBRE[NOMBRES_ABI_FLOTANTES[_i]] = (BANCO_FLOTANTE, _i)


def identificar_registro(nombre: str) -> tuple[str, int]:
    """Convierte 'a0', 'x10', 'fp', 'fa5', 'f15'... en (banco, índice)."""
    try:
        return _POR_NOMBRE[nombre.strip().lower()]
    except KeyError:
        raise ValueError(f"Registro desconocido: '{nombre}'") from None


class BancoRegistros:
    """Registros enteros de 32 bits y flotantes de 64 bits (extensión D).

    Los valores se guardan como patrones de bits sin signo. Un float de
    precisión simple se guarda con NaN-boxing (32 bits altos en 1), como
    exige la especificación cuando F y D conviven.
    """

    def __init__(self):
        self.enteros = [0] * 32
        self.flotantes = [0] * 32

    def leer(self, indice: int) -> int:
        return self.enteros[indice]

    def escribir(self, indice: int, valor: int) -> None:
        if indice != REGISTRO_CERO:   # x0 está cableado a cero
            self.enteros[indice] = valor & MASCARA_32

    def leer_f(self, indice: int) -> int:
        return self.flotantes[indice]

    def escribir_f(self, indice: int, bits: int) -> None:
        self.flotantes[indice] = bits & MASCARA_64
