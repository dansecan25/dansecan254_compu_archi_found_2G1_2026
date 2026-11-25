"""Bancos de registros de RV32GC: enteros x0-x31 y punto flotante f0-f31.

Los nombres ABI siguen la tabla "Register name, use, calling convention"
de la greencard (docs/RISCV_GREEN_CARD.pdf).
"""

MASCARA_32 = 0xFFFFFFFF
MASCARA_64 = 0xFFFFFFFFFFFFFFFF

NOMBRES_ABI_ENTEROS = (
    "zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2",
    "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5",
    "a6", "a7", "s2", "s3", "s4", "s5", "s6", "s7",
    "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6",
)

NOMBRES_ABI_FLOTANTES = (
    "ft0", "ft1", "ft2", "ft3", "ft4", "ft5", "ft6", "ft7",
    "fs0", "fs1", "fa0", "fa1", "fa2", "fa3", "fa4", "fa5",
    "fa6", "fa7", "fs2", "fs3", "fs4", "fs5", "fs6", "fs7",
    "fs8", "fs9", "fs10", "fs11", "ft8", "ft9", "ft10", "ft11",
)

_POR_NOMBRE = {}
for _i in range(32):
    _POR_NOMBRE[f"x{_i}"] = ("x", _i)
    _POR_NOMBRE[f"f{_i}"] = ("f", _i)
    _POR_NOMBRE[NOMBRES_ABI_ENTEROS[_i]] = ("x", _i)
    _POR_NOMBRE[NOMBRES_ABI_FLOTANTES[_i]] = ("f", _i)
_POR_NOMBRE["fp"] = ("x", 8)  # fp es alias de s0


def identificar_registro(nombre: str) -> tuple[str, int]:
    """Convierte 'a0', 'x10', 'fp', 'fa5', 'f15'... en (banco, índice).

    banco es 'x' para enteros o 'f' para punto flotante.
    """
    try:
        return _POR_NOMBRE[nombre.strip().lower()]
    except KeyError:
        raise ValueError(f"Registro desconocido: '{nombre}'") from None


class BancoRegistros:
    """Registros enteros de 32 bits y flotantes de 64 bits (extensión D).

    Los valores se guardan como patrones de bits sin signo; quien necesite
    interpretarlos con signo o como float usa las funciones de conversión.
    Un float de precisión simple se guarda con NaN-boxing (32 bits altos en 1),
    como exige la especificación cuando F y D conviven.
    """

    def __init__(self):
        self.enteros = [0] * 32
        self.flotantes = [0] * 32

    def leer(self, indice: int) -> int:
        return self.enteros[indice]

    def escribir(self, indice: int, valor: int) -> None:
        if indice != 0:  # x0 está cableado a cero
            self.enteros[indice] = valor & MASCARA_32

    def leer_f(self, indice: int) -> int:
        return self.flotantes[indice]

    def escribir_f(self, indice: int, bits: int) -> None:
        self.flotantes[indice] = bits & MASCARA_64

    def copia(self) -> "BancoRegistros":
        nuevo = BancoRegistros()
        nuevo.enteros = self.enteros.copy()
        nuevo.flotantes = self.flotantes.copy()
        return nuevo


def con_signo_32(valor: int) -> int:
    """Interpreta un patrón de 32 bits como entero en complemento a dos."""
    valor &= MASCARA_32
    return valor - (1 << 32) if valor & 0x80000000 else valor
