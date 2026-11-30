"""Pseudoinstrucciones de RV32GC (tablas de la greencard) y su expansión a instrucciones base.

'call' y 'tail' se expanden a un solo 'jal', igual que hace el enlazador
al relajar 'auipc + jalr' cuando el destino está a menos de 1 MiB, que
siempre se cumple con la memoria del simulador.
"""

from constants.isa import FENCE_COMPLETO
from utils.bits import cabe_con_signo, con_signo, parte_alta, parte_baja

Expansion = list[tuple[str, list[str]]]


def expandir(mnemonico: str, operandos: list[str]) -> Expansion:
    """Instrucciones base equivalentes; si no es pseudoinstrucción, la devuelve igual."""
    for expansor in _PSEUDO.get(mnemonico, ()):
        if expansor.aplica(operandos):
            return expansor.expandir(operandos)
    return [(mnemonico, operandos)]


class _Pseudo:
    def __init__(self, n_operandos: int, expansion):
        self.n_operandos = n_operandos
        self.expansion = expansion

    def aplica(self, operandos: list[str]) -> bool:
        return len(operandos) == self.n_operandos

    def expandir(self, operandos: list[str]) -> Expansion:
        return self.expansion(*operandos)


def _li(rd: str, valor: str) -> Expansion:
    try:
        numero = int(valor, 0)
    except ValueError:
        raise ValueError(f"li espera un número, no '{valor}'") from None
    if not -(1 << 31) <= numero < (1 << 32):
        raise ValueError(f"li: {valor} no cabe en 32 bits")
    numero = con_signo(numero)   # 0xFFFFFFFF y -1 son el mismo registro
    if cabe_con_signo(numero, 12):
        return [("addi", [rd, "zero", str(numero)])]
    expansion = [("lui", [rd, str(parte_alta(numero))])]
    if parte_baja(numero):
        expansion.append(("addi", [rd, rd, str(parte_baja(numero))]))
    return expansion


def _direccion(rd: str, simbolo: str) -> Expansion:
    return [("lui", [rd, f"%hi({simbolo})"]), ("addi", [rd, rd, f"%lo({simbolo})"])]


def _leer_csr(csr: str) -> list[_Pseudo]:
    """frflags rd = csrrs rd, fflags, zero."""
    return [_Pseudo(1, lambda rd: [("csrrs", [rd, csr, "zero"])])]


def _cambiar_csr(csr: str, instruccion: str) -> list[_Pseudo]:
    """fsflags rs | fsflags rd, rs: escribe el CSR (y opcionalmente lee el anterior)."""
    return [_Pseudo(1, lambda rs: [(instruccion, ["zero", csr, rs])]),
            _Pseudo(2, lambda rd, rs: [(instruccion, [rd, csr, rs])])]


def _flotantes(sufijo: str) -> dict[str, list[_Pseudo]]:
    return {
        f"fmv.{sufijo}":  [_Pseudo(2, lambda rd, rs: [(f"fsgnj.{sufijo}", [rd, rs, rs])])],
        f"fneg.{sufijo}": [_Pseudo(2, lambda rd, rs: [(f"fsgnjn.{sufijo}", [rd, rs, rs])])],
        f"fabs.{sufijo}": [_Pseudo(2, lambda rd, rs: [(f"fsgnjx.{sufijo}", [rd, rs, rs])])],
    }


def _una(n_operandos: int, expansion) -> list[_Pseudo]:
    return [_Pseudo(n_operandos, expansion)]


_PSEUDO_RV32I = {
    "nop":  _Pseudo(0, lambda: [("addi", ["zero", "zero", "0"])]),
    "li":   _Pseudo(2, _li),
    "la":   _Pseudo(2, _direccion),
    "lla":  _Pseudo(2, _direccion),
    "mv":   _Pseudo(2, lambda rd, rs: [("addi", [rd, rs, "0"])]),
    "not":  _Pseudo(2, lambda rd, rs: [("xori", [rd, rs, "-1"])]),
    "neg":  _Pseudo(2, lambda rd, rs: [("sub", [rd, "zero", rs])]),
    "seqz": _Pseudo(2, lambda rd, rs: [("sltiu", [rd, rs, "1"])]),
    "snez": _Pseudo(2, lambda rd, rs: [("sltu", [rd, "zero", rs])]),
    "sltz": _Pseudo(2, lambda rd, rs: [("slt", [rd, rs, "zero"])]),
    "sgtz": _Pseudo(2, lambda rd, rs: [("slt", [rd, "zero", rs])]),
    "beqz": _Pseudo(2, lambda rs, et: [("beq", [rs, "zero", et])]),
    "bnez": _Pseudo(2, lambda rs, et: [("bne", [rs, "zero", et])]),
    "blez": _Pseudo(2, lambda rs, et: [("bge", ["zero", rs, et])]),
    "bgez": _Pseudo(2, lambda rs, et: [("bge", [rs, "zero", et])]),
    "bltz": _Pseudo(2, lambda rs, et: [("blt", [rs, "zero", et])]),
    "bgtz": _Pseudo(2, lambda rs, et: [("blt", ["zero", rs, et])]),
    "bgt":  _Pseudo(3, lambda a, b, et: [("blt", [b, a, et])]),
    "ble":  _Pseudo(3, lambda a, b, et: [("bge", [b, a, et])]),
    "bgtu": _Pseudo(3, lambda a, b, et: [("bltu", [b, a, et])]),
    "bleu": _Pseudo(3, lambda a, b, et: [("bgeu", [b, a, et])]),
    "j":    _Pseudo(1, lambda et: [("jal", ["zero", et])]),
    "jal":  _Pseudo(1, lambda et: [("jal", ["ra", et])]),
    "jr":   _Pseudo(1, lambda rs: [("jalr", ["zero", f"0({rs})"])]),
    "jalr": _Pseudo(1, lambda rs: [("jalr", ["ra", f"0({rs})"])]),
    "ret":  _Pseudo(0, lambda: [("jalr", ["zero", "0(ra)"])]),
    "call": _Pseudo(1, lambda et: [("jal", ["ra", et])]),
    "tail": _Pseudo(1, lambda et: [("jal", ["zero", et])]),
    "fence": _Pseudo(0, lambda: [("fence", [FENCE_COMPLETO, FENCE_COMPLETO])]),
    "sgt":  _Pseudo(3, lambda rd, a, b: [("slt", [rd, b, a])]),
    "sgtu": _Pseudo(3, lambda rd, a, b: [("sltu", [rd, b, a])]),
    "zext.b": _Pseudo(2, lambda rd, rs: [("andi", [rd, rs, "255"])]),
    # clang la pone tras llamadas que no vuelven (abort): si se ejecuta, falla
    # al escribir un CSR de solo lectura, como la instrucción ilegal que es.
    "unimp": _Pseudo(0, lambda: [("csrrw", ["zero", "cycle", "zero"])]),
}

_PSEUDO: dict[str, list[_Pseudo]] = {
    **{nombre: [pseudo] for nombre, pseudo in _PSEUDO_RV32I.items()},
    # F y D
    **_flotantes("s"),
    **_flotantes("d"),
    "fmv.x.s": _una(2, lambda rd, rs: [("fmv.x.w", [rd, rs])]),
    "fmv.s.x": _una(2, lambda rd, rs: [("fmv.w.x", [rd, rs])]),
    # Zicsr
    "csrr":  _una(2, lambda rd, csr: [("csrrs", [rd, csr, "zero"])]),
    "csrw":  _una(2, lambda csr, rs: [("csrrw", ["zero", csr, rs])]),
    "csrs":  _una(2, lambda csr, rs: [("csrrs", ["zero", csr, rs])]),
    "csrc":  _una(2, lambda csr, rs: [("csrrc", ["zero", csr, rs])]),
    "csrwi": _una(2, lambda csr, imm: [("csrrwi", ["zero", csr, imm])]),
    "csrsi": _una(2, lambda csr, imm: [("csrrsi", ["zero", csr, imm])]),
    "csrci": _una(2, lambda csr, imm: [("csrrci", ["zero", csr, imm])]),
    "frcsr": _leer_csr("fcsr"),
    "frrm": _leer_csr("frm"),
    "frflags": _leer_csr("fflags"),
    "fscsr": _cambiar_csr("fcsr", "csrrw"),
    "fsrm": _cambiar_csr("frm", "csrrw"),
    "fsflags": _cambiar_csr("fflags", "csrrw"),
    "fsrmi": _cambiar_csr("frm", "csrrwi"),
    "fsflagsi": _cambiar_csr("fflags", "csrrwi"),
    **{f"rd{contador}": _leer_csr(contador)
       for contador in ("cycle", "cycleh", "time", "timeh", "instret", "instreth")},
}
