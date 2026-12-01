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
  * el valor para rd (ALU, M, F, D),
  * la dirección efectiva (load/store/amo),
  * el operando que se escribe en el CSR (csr; la lectura/escritura la hace
    el procesador, ver zicsr.py),
  * 1 o 0 = salto tomado o no (branch).

Las de punto flotante (@semantica_fp) reciben además el modo de redondeo ya
resuelto y devuelven (valor, banderas de fflags).
"""

from collections.abc import Callable

from constants.isa import DYN, MODOS_REDONDEO, RNE
from simulador.isa.instruccion import Instruccion
from utils.bits import MASCARA_32

FuncionSemantica = Callable[[Instruccion, int, int, int], int]
FuncionFlotante = Callable[[Instruccion, int, int, int, int], tuple[int, int]]

_TABLA: dict[str, FuncionSemantica] = {}
_TABLA_FP: dict[str, FuncionFlotante] = {}
_MODOS_VALIDOS = frozenset(MODOS_REDONDEO.values()) - {DYN}


def _registrar(tabla: dict, mnemonicos: tuple[str, ...]):
    def registrar(funcion):
        for mnemonico in mnemonicos:
            if mnemonico in _TABLA or mnemonico in _TABLA_FP:
                raise ValueError(f"Semántica duplicada para '{mnemonico}'")
            tabla[mnemonico] = funcion
        return funcion
    return registrar


def semantica(*mnemonicos: str):
    return _registrar(_TABLA, mnemonicos)


def semantica_fp(*mnemonicos: str):
    return _registrar(_TABLA_FP, mnemonicos)


def modo_redondeo(ins: Instruccion, frm: int) -> int:
    """El rm de la instrucción, o el del CSR frm si es dinámico."""
    rm = frm if ins.rm == DYN else ins.rm
    if rm not in _MODOS_VALIDOS:
        raise ValueError(f"Modo de redondeo inválido ({rm:03b}) en '{ins.texto}'")
    return rm


def calcular_con_banderas(ins: Instruccion, a: int = 0, b: int = 0, c: int = 0,
                          frm: int = RNE) -> tuple[int, int]:
    """(resultado, banderas de fflags que levanta). frm: valor actual del CSR frm."""
    if ins.mnemonico in _TABLA_FP:
        return _TABLA_FP[ins.mnemonico](ins, a, b, c, modo_redondeo(ins, frm))
    try:
        funcion = _TABLA[ins.mnemonico]
    except KeyError:
        raise NotImplementedError(f"Instrucción sin semántica: '{ins.mnemonico}'") from None
    return funcion(ins, a, b, c), 0


def calcular(ins: Instruccion, a: int = 0, b: int = 0, c: int = 0, frm: int = RNE) -> int:
    return calcular_con_banderas(ins, a, b, c, frm)[0]


def soportadas() -> frozenset[str]:
    return frozenset(_TABLA) | frozenset(_TABLA_FP)


def objetivo_salto(ins: Instruccion, a: int) -> int:
    """Dirección destino de un branch/jal (pc + imm) o de jalr ((rs1 + imm) con bit 0 en cero)."""
    if ins.mnemonico == "jalr":
        return (a + ins.imm) & MASCARA_32 & ~1
    return (ins.pc + ins.imm) & MASCARA_32
