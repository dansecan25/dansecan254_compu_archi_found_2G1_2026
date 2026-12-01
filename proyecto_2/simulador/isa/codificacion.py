"""Codificación binaria de instrucciones de 32 bits según los formatos de la greencard."""

from constants.isa import (
    AMO,
    B,
    BITS_DESPLAZAMIENTO,
    BITS_UIMM_CSR,
    CSR,
    CSR_I,
    BITS_INMEDIATO,
    BITS_INMEDIATO_U,
    FENCE,
    I,
    I_CARGA,
    I_DESPLAZAMIENTO,
    I_SALTO,
    INSTRUCCIONES,
    J,
    R,
    R2,
    R4,
    S,
    SISTEMA,
    U,
)
from utils.bits import cabe_con_signo, campo, sin_signo


def codificar(mnemonico: str, rd: int = 0, rs1: int = 0, rs2: int = 0, imm: int = 0,
              rs3: int = 0, rm: int | None = None, orden: int = 0) -> int:
    """Devuelve los 32 bits de la instrucción. Lanza ValueError si un inmediato no cabe.

    rm: modo de redondeo (None = el de omisión); orden: bits aq/rl de las atómicas.
    """
    d = INSTRUCCIONES[mnemonico]
    if rm is not None and not d.con_rm:
        raise ValueError(f"{mnemonico} no lleva modo de redondeo")
    funct3 = (d.rm_defecto if rm is None else rm) if d.con_rm else d.funct3
    base = d.opcode | (funct3 << 12)

    if d.formato in (R, R2):
        if d.rs2_fijo is not None:
            rs2 = d.rs2_fijo
        return base | (rd << 7) | (rs1 << 15) | (rs2 << 20) | (d.funct7 << 25)

    if d.formato == R4:
        return base | (rd << 7) | (rs1 << 15) | (rs2 << 20) | (d.funct7 << 25) | (rs3 << 27)

    if d.formato == AMO:
        if d.rs2_fijo is not None:
            rs2 = d.rs2_fijo
        return base | (rd << 7) | (rs1 << 15) | (rs2 << 20) | ((d.funct7 | orden) << 25)

    if d.formato in (CSR, CSR_I):
        if d.formato == CSR_I and not 0 <= rs1 < (1 << BITS_UIMM_CSR):
            raise ValueError(f"{mnemonico}: inmediato {rs1} fuera de 0..31")
        return base | (rd << 7) | (rs1 << 15) | (imm << 20)

    if d.formato in (I, I_CARGA, I_SALTO):
        _validar_rango(mnemonico, imm, BITS_INMEDIATO[d.formato])
        return base | (rd << 7) | (rs1 << 15) | (sin_signo(imm, 12) << 20)

    if d.formato == I_DESPLAZAMIENTO:
        if not 0 <= imm < (1 << BITS_DESPLAZAMIENTO):
            raise ValueError(f"{mnemonico}: desplazamiento {imm} fuera de 0..31")
        return base | (rd << 7) | (rs1 << 15) | (imm << 20) | (d.funct7 << 25)

    if d.formato == S:
        _validar_rango(mnemonico, imm, BITS_INMEDIATO[S])
        return (base | (campo(imm, 4, 0) << 7) | (rs1 << 15) | (rs2 << 20)
                | (campo(imm, 11, 5) << 25))

    if d.formato == B:
        _validar_salto(mnemonico, imm, BITS_INMEDIATO[B])
        return (base | (campo(imm, 11, 11) << 7) | (campo(imm, 4, 1) << 8) | (rs1 << 15)
                | (rs2 << 20) | (campo(imm, 10, 5) << 25) | (campo(imm, 12, 12) << 31))

    if d.formato == U:
        if not -(1 << (BITS_INMEDIATO_U - 1)) <= imm < (1 << BITS_INMEDIATO_U):
            raise ValueError(f"{mnemonico}: inmediato {imm} no cabe en 20 bits")
        return d.opcode | (rd << 7) | (sin_signo(imm, BITS_INMEDIATO_U) << 12)

    if d.formato == J:
        _validar_salto(mnemonico, imm, BITS_INMEDIATO[J])
        return (d.opcode | (rd << 7) | (campo(imm, 19, 12) << 12) | (campo(imm, 11, 11) << 20)
                | (campo(imm, 10, 1) << 21) | (campo(imm, 20, 20) << 31))

    if d.formato == FENCE:
        return base | (imm << 20)   # imm = pred << 4 | succ (0 para fence.i)

    if d.formato == SISTEMA:
        return d.opcode | (d.funct7 << 20)

    raise AssertionError(f"Formato sin codificar: {d.formato}")


def _validar_rango(mnemonico: str, imm: int, bits: int) -> None:
    if not cabe_con_signo(imm, bits):
        raise ValueError(f"{mnemonico}: inmediato {imm} no cabe en {bits} bits con signo")


def _validar_salto(mnemonico: str, desplazamiento: int, bits: int) -> None:
    _validar_rango(mnemonico, desplazamiento, bits)
    if desplazamiento % 2:
        raise ValueError(f"{mnemonico}: desplazamiento {desplazamiento} debe ser par")
