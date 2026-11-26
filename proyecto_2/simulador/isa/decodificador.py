"""Decodificación de la palabra binaria a Instruccion (lo que hace la unidad de control).

El ensamblador decodifica lo que acaba de codificar: así lo que ejecuta el
procesador sale del binario, igual que en hardware, y no del texto.
"""

from constants.isa import (
    B,
    FENCE,
    I_DESPLAZAMIENTO,
    INSTRUCCIONES,
    J,
    OPCODE_AUIPC,
    OPCODE_JAL,
    OPCODE_LUI,
    OPCODE_OP,
    OPCODE_OP_IMM,
    OPCODE_SYSTEM,
    R,
    S,
    SISTEMA,
    TAMANO_INSTRUCCION,
    TAMANO_INSTRUCCION_COMPRIMIDA,
    U,
)
from constants.registros import BANCO_ENTERO, REGISTRO_CERO
from simulador.isa import compresion
from simulador.isa.instruccion import Instruccion
from utils.bits import campo, con_signo, sin_signo

_FUNCT3_DESPLAZAMIENTOS = (0b001, 0b101)   # slli, srli/srai: funct7 distingue


def _clave(opcode: int, funct3: int, funct7: int) -> tuple:
    """Campos que identifican la instrucción según su opcode."""
    if opcode in (OPCODE_LUI, OPCODE_AUIPC, OPCODE_JAL):
        return (opcode,)
    if opcode == OPCODE_OP or opcode == OPCODE_SYSTEM or (
            opcode == OPCODE_OP_IMM and funct3 in _FUNCT3_DESPLAZAMIENTOS):
        return opcode, funct3, funct7
    return opcode, funct3


_POR_CLAVE = {_clave(d.opcode, d.funct3, d.funct7): mnemonico for mnemonico, d in INSTRUCCIONES.items()}


def decodificar(palabra: int, pc: int, texto: str) -> Instruccion:
    tamano = TAMANO_INSTRUCCION
    if compresion.es_comprimida(palabra):
        palabra = compresion.expandir(sin_signo(palabra, 16))
        tamano = TAMANO_INSTRUCCION_COMPRIMIDA

    opcode = campo(palabra, 6, 0)
    funct3 = campo(palabra, 14, 12)
    # En SYSTEM el campo distintivo es funct12 (ecall=0, ebreak=1), no funct7.
    funct7 = campo(palabra, 31, 20) if opcode == OPCODE_SYSTEM else campo(palabra, 31, 25)
    mnemonico = _POR_CLAVE.get(_clave(opcode, funct3, funct7))
    if mnemonico is None:
        raise ValueError(f"Instrucción ilegal 0x{palabra:08x} en 0x{pc:08x}")

    formato = INSTRUCCIONES[mnemonico].formato
    rd, rs1, rs2 = campo(palabra, 11, 7), campo(palabra, 19, 15), campo(palabra, 24, 20)
    lee_rs1 = formato not in (U, J, FENCE, SISTEMA)
    lee_rs2 = formato in (R, S, B)
    escribe_rd = formato not in (S, B, FENCE, SISTEMA)

    return Instruccion(
        mnemonico=mnemonico,
        texto=texto,
        clase=INSTRUCCIONES[mnemonico].clase,
        pc=pc,
        tamano=tamano,
        codificacion=palabra,
        rd=rd if escribe_rd else 0,
        rs1=rs1 if lee_rs1 else 0,
        rs2=rs2 if lee_rs2 else 0,
        imm=_inmediato(palabra, formato),
        # x0 nunca genera riesgos: ni se escribe ni depende de nadie.
        fuentes=tuple((BANCO_ENTERO, r) for r, lee in ((rs1, lee_rs1), (rs2, lee_rs2))
                      if lee and r != REGISTRO_CERO),
        destino=(BANCO_ENTERO, rd) if escribe_rd and rd != REGISTRO_CERO else None,
    )


def _inmediato(palabra: int, formato: str) -> int:
    if formato == R or formato == SISTEMA:
        return 0
    if formato == I_DESPLAZAMIENTO:
        return campo(palabra, 24, 20)
    if formato == S:
        return con_signo(campo(palabra, 31, 25) << 5 | campo(palabra, 11, 7), 12)
    if formato == B:
        return con_signo(campo(palabra, 31, 31) << 12 | campo(palabra, 7, 7) << 11
                         | campo(palabra, 30, 25) << 5 | campo(palabra, 11, 8) << 1, 13)
    if formato == U:
        return con_signo(campo(palabra, 31, 12) << 12, 32)
    if formato == J:
        return con_signo(campo(palabra, 31, 31) << 20 | campo(palabra, 19, 12) << 12
                         | campo(palabra, 20, 20) << 11 | campo(palabra, 30, 21) << 1, 21)
    if formato == FENCE:
        return campo(palabra, 27, 20)
    return con_signo(campo(palabra, 31, 20), 12)   # I, I_CARGA, I_SALTO
