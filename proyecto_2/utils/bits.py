"""Operaciones puras sobre patrones de bits, compartidas por ensamblador, ISA y procesadores."""

MASCARA_32 = 0xFFFFFFFF
MASCARA_64 = 0xFFFFFFFFFFFFFFFF


def mascara(bits: int) -> int:
    return (1 << bits) - 1


def sin_signo(valor: int, bits: int = 32) -> int:
    return valor & mascara(bits)


def con_signo(valor: int, bits: int = 32) -> int:
    """Interpreta los 'bits' bajos de valor en complemento a dos."""
    valor &= mascara(bits)
    return valor - (1 << bits) if valor >> (bits - 1) else valor


def cabe_con_signo(valor: int, bits: int) -> bool:
    return -(1 << (bits - 1)) <= valor < (1 << (bits - 1))


def campo(valor: int, alto: int, bajo: int) -> int:
    """Bits valor[alto:bajo], como se escriben en la greencard."""
    return (valor >> bajo) & mascara(alto - bajo + 1)


def alinear(valor: int, alineacion: int) -> int:
    return valor + (-valor % alineacion)


def parte_alta(valor: int) -> int:
    """%hi: 20 bits para lui, compensando que addi extiende el signo de %lo."""
    return ((valor + 0x800) >> 12) & mascara(20)


def parte_baja(valor: int) -> int:
    """%lo: 12 bits bajos con signo; parte_alta(v) << 12 + parte_baja(v) == v."""
    return con_signo(valor, 12)
