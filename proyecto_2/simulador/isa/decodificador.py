"""Decodificación de la palabra binaria a Instruccion (lo que hace la unidad de control).

El ensamblador decodifica lo que acaba de codificar: así lo que ejecuta el
procesador sale del binario, igual que en hardware, y no del texto.

Cada instrucción se reconoce por una máscara (los bits fijos según su
formato) y el patrón que esos bits deben tener. Se prueban de la más
específica a la menos: p. ej. fcvt.w.s y fcvt.wu.s solo difieren en rs2,
y en las de punto flotante funct3 es el modo de redondeo, no un selector.
"""

from typing import NamedTuple

from constants.isa import (
    AMO,
    B,
    CSR,
    CSR_I,
    FENCE,
    I_DESPLAZAMIENTO,
    INSTRUCCIONES,
    J,
    R,
    R2,
    R4,
    S,
    SISTEMA,
    TAMANO_INSTRUCCION,
    TAMANO_INSTRUCCION_COMPRIMIDA,
    U,
)
from constants.registros import BANCO_ENTERO, REGISTRO_CERO, SIN_BANCO
from simulador.isa import compresion
from simulador.isa.codificacion import codificar
from simulador.isa.instruccion import Instruccion
from utils.bits import campo, con_signo, sin_signo

MASCARA_OPCODE = 0x0000007F
MASCARA_FUNCT3 = 0x00007000
MASCARA_FUNCT7 = 0xFE000000
MASCARA_FUNCT5 = 0xF8000000   # atómicas: aq/rl no identifican la instrucción
MASCARA_FMT = 0x06000000      # R4: formato del operando
MASCARA_RS2 = 0x01F00000
MASCARA_FUNCT12 = 0xFFF00000


class _Patron(NamedTuple):
    mascara: int
    valor: int
    mnemonico: str


def _patron(mnemonico: str) -> _Patron:
    d = INSTRUCCIONES[mnemonico]
    mascara = MASCARA_OPCODE
    if d.formato not in (U, J) and not d.con_rm:
        mascara |= MASCARA_FUNCT3
    if d.formato in (R, R2, I_DESPLAZAMIENTO):
        mascara |= MASCARA_FUNCT7
    elif d.formato == AMO:
        mascara |= MASCARA_FUNCT5
    elif d.formato == R4:
        mascara |= MASCARA_FMT
    elif d.formato == SISTEMA:
        mascara |= MASCARA_FUNCT12 | MASCARA_FUNCT3
    if d.rs2_fijo is not None:
        mascara |= MASCARA_RS2
    # Codificar con todos los campos variables en cero da exactamente los bits fijos.
    valor = codificar(mnemonico) if d.formato not in (B, J) else d.opcode | (d.funct3 << 12)
    return _Patron(mascara, valor & mascara, mnemonico)


# Más bits fijos primero: así la más específica gana.
_PATRONES = sorted((_patron(m) for m in INSTRUCCIONES), key=lambda p: -p.mascara.bit_count())

# Qué operandos lee cada formato (rs1, rs2, rs3) y si escribe rd.
_LEE = {
    R: (True, True, False), R2: (True, False, False), R4: (True, True, True),
    S: (True, True, False), B: (True, True, False), AMO: (True, True, False),
    CSR: (True, False, False), CSR_I: (False, False, False),
    U: (False, False, False), J: (False, False, False),
    FENCE: (False, False, False), SISTEMA: (False, False, False),
}
_LEE_TIPO_I = (True, False, False)
_SIN_DESTINO = (S, B, FENCE, SISTEMA)


def identificar(palabra: int) -> str | None:
    for patron in _PATRONES:
        if palabra & patron.mascara == patron.valor:
            return patron.mnemonico
    return None


def decodificar(palabra: int, pc: int, texto: str) -> Instruccion:
    tamano, real = TAMANO_INSTRUCCION, palabra
    if compresion.es_comprimida(palabra):
        real = sin_signo(palabra, 16)
        palabra = compresion.expandir(real)
        tamano = TAMANO_INSTRUCCION_COMPRIMIDA

    mnemonico = identificar(palabra)
    if mnemonico is None:
        raise ValueError(f"Instrucción ilegal 0x{real:08x} en 0x{pc:08x}")

    d = INSTRUCCIONES[mnemonico]
    rd, rs1, rs2, rs3 = (campo(palabra, 11, 7), campo(palabra, 19, 15),
                         campo(palabra, 24, 20), campo(palabra, 31, 27))
    lee_rs1, lee_rs2, lee_rs3 = _LEE.get(d.formato, _LEE_TIPO_I)
    if d.rs2_fijo is not None:
        lee_rs2 = False
    escribe_rd = d.formato not in _SIN_DESTINO
    banco_rd, banco_rs1, banco_rs2, banco_rs3 = d.bancos
    usados = (escribe_rd, lee_rs1, lee_rs2, lee_rs3)
    bancos = "".join(banco if usado else SIN_BANCO for banco, usado in zip(d.bancos, usados))

    def registro(banco: str, indice: int) -> tuple[str, int] | None:
        # x0 nunca genera riesgos: ni se escribe ni depende de nadie. f0 sí es un registro.
        return None if banco == BANCO_ENTERO and indice == REGISTRO_CERO else (banco, indice)

    leidos = ((banco_rs1, rs1, lee_rs1), (banco_rs2, rs2, lee_rs2), (banco_rs3, rs3, lee_rs3))
    fuentes = tuple(r for banco, indice, lee in leidos if lee and (r := registro(banco, indice)))

    return Instruccion(
        mnemonico=mnemonico,
        texto=texto,
        clase=d.clase,
        pc=pc,
        tamano=tamano,
        codificacion=real,
        rd=rd if escribe_rd else 0,
        # En csrrwi/csrrsi/csrrci el campo rs1 es el inmediato: se conserva en rs1.
        rs1=rs1 if lee_rs1 or d.formato == CSR_I else 0,
        rs2=rs2 if lee_rs2 else 0,
        rs3=rs3 if lee_rs3 else 0,
        imm=_inmediato(palabra, d.formato),
        rm=campo(palabra, 14, 12) if d.con_rm else 0,
        bancos=bancos,
        fuentes=fuentes,
        destino=registro(banco_rd, rd) if escribe_rd else None,
    )


def _inmediato(palabra: int, formato: str) -> int:
    if formato in (R, R2, R4, AMO, SISTEMA):
        return 0
    if formato in (CSR, CSR_I):
        return campo(palabra, 31, 20)   # número de CSR, sin signo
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
