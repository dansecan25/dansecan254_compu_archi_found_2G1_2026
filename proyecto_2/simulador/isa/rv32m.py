"""Semántica de RV32M. La división por cero y el desbordamiento no generan
excepción: devuelven los valores que fija la especificación (tabla 7.1 del
manual no privilegiado de RISC-V)."""

from simulador.isa.semantica import semantica
from utils.bits import MASCARA_32, con_signo, sin_signo

_MINIMO = -(1 << 31)


def _dividir_truncando(a: int, b: int) -> int:
    """División entera hacia cero (en Python // redondea hacia -infinito)."""
    cociente = abs(a) // abs(b)
    return -cociente if (a < 0) != (b < 0) else cociente


def _div(ins, a, b, c):
    a, b = con_signo(a), con_signo(b)
    if b == 0:
        return MASCARA_32            # -1
    if a == _MINIMO and b == -1:
        return sin_signo(_MINIMO)           # desbordamiento
    return sin_signo(_dividir_truncando(a, b))


def _rem(ins, a, b, c):
    a, b = con_signo(a), con_signo(b)
    if b == 0:
        return sin_signo(a)
    if a == _MINIMO and b == -1:
        return 0
    return sin_signo(a - b * _dividir_truncando(a, b))


semantica("mul")(lambda ins, a, b, c: sin_signo(a * b))
semantica("mulh")(lambda ins, a, b, c: sin_signo((con_signo(a) * con_signo(b)) >> 32))
semantica("mulhsu")(lambda ins, a, b, c: sin_signo((con_signo(a) * b) >> 32))
semantica("mulhu")(lambda ins, a, b, c: (a * b) >> 32)
semantica("div")(_div)
semantica("divu")(lambda ins, a, b, c: a // b if b else MASCARA_32)
semantica("rem")(_rem)
semantica("remu")(lambda ins, a, b, c: a % b if b else a)
