"""Qué calcula cada instrucción, independiente de CÓMO lo temporiza cada procesador.

Los cuatro procesadores comparten esta tabla: uniciclo la usa en un solo
ciclo; multiciclo y segmentados la usan en la fase/etapa EX. Así un error
de semántica se corrige una vez y no cuatro (problema del proyecto anterior,
donde cada cpu*.py reimplementaba las instrucciones).

Cada extensión registra sus funciones en su propio módulo (rv32i.py,
rv32m.py, rv32f.py, ...) con el decorador @semantica.

Firma de una función de semántica:
    f(ins: Instruccion, a: int, b: int, c: int) -> int
a, b, c son los valores de rs1, rs2, rs3 (patrones de bits sin signo; los
flotantes llegan como bits de 64). El resultado es:
  * el valor para rd (ALU, M, F, D, csr),
  * la dirección efectiva (load/store/amo),
  * 1 o 0 = salto tomado o no (branch).
"""

from collections.abc import Callable

from simulador.isa.instruccion import Instruccion
from utils.bits import MASCARA_32

FuncionSemantica = Callable[[Instruccion, int, int, int], int]

_TABLA: dict[str, FuncionSemantica] = {}


def semantica(*mnemonicos: str):
    def registrar(funcion: FuncionSemantica) -> FuncionSemantica:
        for mnemonico in mnemonicos:
            if mnemonico in _TABLA:
                raise ValueError(f"Semántica duplicada para '{mnemonico}'")
            _TABLA[mnemonico] = funcion
        return funcion
    return registrar


def calcular(ins: Instruccion, a: int = 0, b: int = 0, c: int = 0) -> int:
    try:
        funcion = _TABLA[ins.mnemonico]
    except KeyError:
        raise NotImplementedError(f"Instrucción sin semántica: '{ins.mnemonico}'") from None
    return funcion(ins, a, b, c)


def soportadas() -> frozenset[str]:
    return frozenset(_TABLA)


def objetivo_salto(ins: Instruccion, a: int) -> int:
    """Dirección destino de un branch/jal (pc + imm) o de jalr ((rs1 + imm) con bit 0 en cero)."""
    if ins.mnemonico == "jalr":
        return (a + ins.imm) & MASCARA_32 & ~1
    return (ins.pc + ins.imm) & MASCARA_32
