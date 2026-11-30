"""Extensión C (RV32C): instrucciones de 16 bits (tarea D4).

Cada instrucción comprimida es una forma corta de una de 32 bits (tabla RVC
de la greencard), así que el procesador no necesita semántica nueva:
  * el ensamblador comprime cuando los operandos lo permiten (comprimir);
  * el decodificador expande la media palabra a 32 bits (expandir) y la
    ejecuta igual, avanzando el PC en 2.

Los inmediatos de las comprimidas tienen los bits dispersos en la media
palabra. Cada formato se describe con un mapa {bit de la media palabra:
bit del inmediato}, que sirve para codificar y para decodificar.

Registros "prima" (rd', rs1', rs2'): solo x8-x15 / f8-f15, en 3 bits.
"""

from collections.abc import Callable

from constants.isa import MASCARA_NO_COMPRIMIDA
from simulador.isa.codificacion import codificar
from utils.bits import cabe_con_signo, campo, con_signo, sin_signo

CUADRANTE_0, CUADRANTE_1, CUADRANTE_2 = 0b00, 0b01, 0b10
PRIMERO_PRIMA, ULTIMO_PRIMA = 8, 15
REG_RA, REG_SP = 1, 2
BITS_CI, BITS_CB, BITS_CJ = 6, 9, 12   # bits con signo de los inmediatos c.addi/c.li, c.beqz, c.j
BITS_ADDI16SP, BITS_LUI = 10, 18        # c.addi16sp: imm[9:4]; c.lui: imm[17:12]
BITS_UIMM_LUI = 20
ALINEACION_ADDI16SP = 16
MAXIMO_ADDI4SPN = 1020                  # nzuimm[9:2]
MAXIMO_DESPLAZAMIENTO = 32              # shamt de 5 bits en RV32
ESCALONES_CL, ESCALONES_SP = 31, 63     # desplazamiento de 5 o 6 bits, en múltiplos del tamaño

# Mapas {bit de la media palabra: bit del inmediato}, de la greencard.
CI = {12: 5, 6: 4, 5: 3, 4: 2, 3: 1, 2: 0}                       # c.addi, c.li, c.andi, shamt
ADDI4SPN = {12: 5, 11: 4, 10: 9, 9: 8, 8: 7, 7: 6, 6: 2, 5: 3}
ADDI16SP = {12: 9, 6: 4, 5: 6, 4: 8, 3: 7, 2: 5}
LUI = {12: 17, 6: 16, 5: 15, 4: 14, 3: 13, 2: 12}
CL_PALABRA = {12: 5, 11: 4, 10: 3, 6: 2, 5: 6}                   # c.lw, c.sw, c.flw, c.fsw
CL_DOBLE = {12: 5, 11: 4, 10: 3, 6: 7, 5: 6}                     # c.fld, c.fsd
CJ = {12: 11, 11: 4, 10: 9, 9: 8, 8: 10, 7: 6, 6: 7, 5: 3, 4: 2, 3: 1, 2: 5}
CB = {12: 8, 11: 4, 10: 3, 6: 7, 5: 6, 4: 2, 3: 1, 2: 5}
CARGA_SP_PALABRA = {12: 5, 6: 4, 5: 3, 4: 2, 3: 7, 2: 6}         # c.lwsp, c.flwsp
CARGA_SP_DOBLE = {12: 5, 6: 4, 5: 3, 4: 8, 3: 7, 2: 6}           # c.fldsp
GUARDA_SP_PALABRA = {12: 5, 11: 4, 10: 3, 9: 2, 8: 7, 7: 6}      # c.swsp, c.fswsp
GUARDA_SP_DOBLE = {12: 5, 11: 4, 10: 3, 9: 8, 8: 7, 7: 6}        # c.fsdsp

# funct3 de cada cuadrante (bits [15:13]).
F3_ADDI4SPN, F3_FLD, F3_LW, F3_FLW, F3_FSD, F3_SW, F3_FSW = 0, 1, 2, 3, 5, 6, 7
F3_ADDI, F3_JAL, F3_LI, F3_LUI, F3_ARITMETICA, F3_J, F3_BEQZ, F3_BNEZ = 0, 1, 2, 3, 4, 5, 6, 7
F3_SLLI, F3_FLDSP, F3_LWSP, F3_FLWSP, F3_SALTO_REG, F3_FSDSP, F3_SWSP, F3_FSWSP = 0, 1, 2, 3, 4, 5, 6, 7

# c.srli/c.srai/c.andi (bits [11:10]) y c.sub/c.xor/c.or/c.and (bits [6:5]).
ARITMETICA_INMEDIATA = {"srli": 0b00, "srai": 0b01, "andi": 0b10}
ARITMETICA_REGISTROS = {"sub": 0b00, "xor": 0b01, "or": 0b10, "and": 0b11}
SELECTOR_REGISTROS = 0b11


def es_comprimida(media_palabra: int) -> bool:
    return media_palabra & MASCARA_NO_COMPRIMIDA != MASCARA_NO_COMPRIMIDA


def _dispersar(inmediato: int, mapa: dict[int, int]) -> int:
    return sum(((inmediato >> bit_imm) & 1) << bit for bit, bit_imm in mapa.items())


def _reunir(media: int, mapa: dict[int, int]) -> int:
    return sum(((media >> bit) & 1) << bit_imm for bit, bit_imm in mapa.items())


def _es_prima(registro: int) -> bool:
    return PRIMERO_PRIMA <= registro <= ULTIMO_PRIMA


def _prima(registro: int) -> int:
    return registro - PRIMERO_PRIMA


def _alineado(valor: int, alineacion: int, maximo: int) -> bool:
    return 0 <= valor <= maximo and valor % alineacion == 0


def _media(cuadrante: int, funct3: int, *campos: int) -> int:
    return cuadrante | (funct3 << 13) | sum(campos)


# --- Comprimir ----------------------------------------------------------------

def comprimir(mnemonico: str, rd: int = 0, rs1: int = 0, rs2: int = 0, imm: int = 0,
              rs3: int = 0, rm: int | None = None, orden: int = 0) -> int | None:
    """Media palabra equivalente a la instrucción de 32 bits, o None si no tiene forma corta."""
    regla = _REGLAS.get(mnemonico)
    return regla(rd, rs1, rs2, imm) if regla and rm is None and not orden else None


def _addi(rd, rs1, rs2, imm):
    if rd == rs1 == 0 and imm == 0:
        return _media(CUADRANTE_1, F3_ADDI)                                        # c.nop
    if rd == rs1 != 0 and imm != 0 and cabe_con_signo(imm, BITS_CI):
        return _media(CUADRANTE_1, F3_ADDI, rd << 7, _dispersar(imm, CI))           # c.addi
    if rd != 0 and rs1 == 0 and cabe_con_signo(imm, BITS_CI):
        return _media(CUADRANTE_1, F3_LI, rd << 7, _dispersar(imm, CI))             # c.li
    if rd == rs1 == REG_SP and imm != 0 and imm % ALINEACION_ADDI16SP == 0 and cabe_con_signo(imm, BITS_ADDI16SP):
        return _media(CUADRANTE_1, F3_LUI, REG_SP << 7, _dispersar(imm, ADDI16SP))  # c.addi16sp
    if _es_prima(rd) and rs1 == REG_SP and imm != 0 and _alineado(imm, 4, MAXIMO_ADDI4SPN):
        return _media(CUADRANTE_0, F3_ADDI4SPN, _prima(rd) << 2, _dispersar(imm, ADDI4SPN))
    if rd != 0 and rs1 != 0 and imm == 0:
        return _media(CUADRANTE_2, F3_SALTO_REG, rd << 7, rs1 << 2)                 # c.mv (= add)
    return None


def _add(rd, rs1, rs2, imm):
    if rd == 0 or rs2 == 0:
        return None
    if rs1 == 0:
        return _media(CUADRANTE_2, F3_SALTO_REG, rd << 7, rs2 << 2)                 # c.mv
    if rd == rs1:
        return _media(CUADRANTE_2, F3_SALTO_REG, 1 << 12, rd << 7, rs2 << 2)        # c.add
    return None


def _aritmetica_registros(operacion: str):
    def regla(rd, rs1, rs2, imm):
        if rd == rs1 and _es_prima(rd) and _es_prima(rs2):
            return _media(CUADRANTE_1, F3_ARITMETICA, SELECTOR_REGISTROS << 10, _prima(rd) << 7,
                          ARITMETICA_REGISTROS[operacion] << 5, _prima(rs2) << 2)
        return None
    return regla


def _aritmetica_inmediata(operacion: str):
    def regla(rd, rs1, rs2, imm):
        valido = cabe_con_signo(imm, BITS_CI) if operacion == "andi" else 0 < imm < MAXIMO_DESPLAZAMIENTO
        if rd == rs1 and _es_prima(rd) and valido:
            return _media(CUADRANTE_1, F3_ARITMETICA, ARITMETICA_INMEDIATA[operacion] << 10,
                          _prima(rd) << 7, _dispersar(imm, CI))
        return None
    return regla


def _slli(rd, rs1, rs2, imm):
    if rd == rs1 != 0 and 0 < imm < MAXIMO_DESPLAZAMIENTO:
        return _media(CUADRANTE_2, F3_SLLI, rd << 7, _dispersar(imm, CI))
    return None


def _lui(rd, rs1, rs2, imm):
    valor = con_signo(sin_signo(imm, BITS_UIMM_LUI), BITS_UIMM_LUI)
    if rd not in (0, REG_SP) and valor != 0 and cabe_con_signo(valor, BITS_CI):
        return _media(CUADRANTE_1, F3_LUI, rd << 7, _dispersar(valor << 12, LUI))
    return None


def _carga(funct3: int, mapa: dict, alineacion: int, funct3_sp: int, mapa_sp: dict, rd_no_cero: bool):
    """c.lw/c.flw/c.fld y sus variantes relativas a sp."""
    maximo = ESCALONES_CL * alineacion
    maximo_sp = ESCALONES_SP * alineacion

    def regla(rd, rs1, rs2, imm):
        if _es_prima(rd) and _es_prima(rs1) and _alineado(imm, alineacion, maximo):
            return _media(CUADRANTE_0, funct3, _prima(rs1) << 7, _prima(rd) << 2, _dispersar(imm, mapa))
        if rs1 == REG_SP and (rd != 0 or not rd_no_cero) and _alineado(imm, alineacion, maximo_sp):
            return _media(CUADRANTE_2, funct3_sp, rd << 7, _dispersar(imm, mapa_sp))
        return None
    return regla


def _guarda(funct3: int, mapa: dict, alineacion: int, funct3_sp: int, mapa_sp: dict):
    maximo = ESCALONES_CL * alineacion
    maximo_sp = ESCALONES_SP * alineacion

    def regla(rd, rs1, rs2, imm):
        if _es_prima(rs2) and _es_prima(rs1) and _alineado(imm, alineacion, maximo):
            return _media(CUADRANTE_0, funct3, _prima(rs1) << 7, _prima(rs2) << 2, _dispersar(imm, mapa))
        if rs1 == REG_SP and _alineado(imm, alineacion, maximo_sp):
            return _media(CUADRANTE_2, funct3_sp, rs2 << 2, _dispersar(imm, mapa_sp))
        return None
    return regla


def _jal(rd, rs1, rs2, imm):
    if rd in (0, REG_RA) and cabe_con_signo(imm, BITS_CJ):
        return _media(CUADRANTE_1, F3_J if rd == 0 else F3_JAL, _dispersar(imm, CJ))
    return None


def _jalr(rd, rs1, rs2, imm):
    if imm == 0 and rs1 != 0 and rd in (0, REG_RA):
        return _media(CUADRANTE_2, F3_SALTO_REG, (rd == REG_RA) << 12, rs1 << 7)  # c.jr / c.jalr
    return None


def _rama(funct3: int):
    def regla(rd, rs1, rs2, imm):
        if _es_prima(rs1) and rs2 == 0 and cabe_con_signo(imm, BITS_CB):
            return _media(CUADRANTE_1, funct3, _prima(rs1) << 7, _dispersar(imm, CB))
        return None
    return regla


_REGLAS: dict[str, Callable] = {
    "addi": _addi,
    "add": _add,
    **{op: _aritmetica_registros(op) for op in ARITMETICA_REGISTROS},
    **{op: _aritmetica_inmediata(op) for op in ARITMETICA_INMEDIATA},
    "slli": _slli,
    "lui": _lui,
    "lw":  _carga(F3_LW, CL_PALABRA, 4, F3_LWSP, CARGA_SP_PALABRA, rd_no_cero=True),
    "flw": _carga(F3_FLW, CL_PALABRA, 4, F3_FLWSP, CARGA_SP_PALABRA, rd_no_cero=False),
    "fld": _carga(F3_FLD, CL_DOBLE, 8, F3_FLDSP, CARGA_SP_DOBLE, rd_no_cero=False),
    "sw":  _guarda(F3_SW, CL_PALABRA, 4, F3_SWSP, GUARDA_SP_PALABRA),
    "fsw": _guarda(F3_FSW, CL_PALABRA, 4, F3_FSWSP, GUARDA_SP_PALABRA),
    "fsd": _guarda(F3_FSD, CL_DOBLE, 8, F3_FSDSP, GUARDA_SP_DOBLE),
    "jal": _jal,
    "jalr": _jalr,
    "beq": _rama(F3_BEQZ),
    "bne": _rama(F3_BNEZ),
    "ebreak": lambda rd, rs1, rs2, imm: _media(CUADRANTE_2, F3_SALTO_REG, 1 << 12),
}


# --- Expandir -----------------------------------------------------------------

def expandir(media: int) -> int:
    """Instrucción de 32 bits equivalente a una comprimida (tabla RVC de la greencard)."""
    mnemonico, campos = _expandir_campos(media)
    return codificar(mnemonico, **campos)


def _ilegal(media: int) -> ValueError:
    return ValueError(f"Instrucción comprimida ilegal 0x{media:04x}")


def _expandir_campos(media: int) -> tuple[str, dict]:
    cuadrante, funct3 = media & MASCARA_NO_COMPRIMIDA, campo(media, 15, 13)
    rd = campo(media, 11, 7)                     # rd/rs1 completo (CI, CR)
    rs2 = campo(media, 6, 2)                     # rs2 completo (CR, CSS)
    rd_p = campo(media, 4, 2) + PRIMERO_PRIMA    # rd'/rs2' (CL, CS, CIW)
    rs1_p = campo(media, 9, 7) + PRIMERO_PRIMA   # rs1'/rd' (CL, CS, CB)
    inmediato_ci = con_signo(_reunir(media, CI), BITS_CI)

    if media == 0:
        raise _ilegal(media)   # todo en cero está reservado como ilegal
    if cuadrante == CUADRANTE_0:
        cargas = {F3_FLD: ("fld", CL_DOBLE), F3_LW: ("lw", CL_PALABRA), F3_FLW: ("flw", CL_PALABRA)}
        guardas = {F3_FSD: ("fsd", CL_DOBLE), F3_SW: ("sw", CL_PALABRA), F3_FSW: ("fsw", CL_PALABRA)}
        if funct3 == F3_ADDI4SPN:
            return "addi", dict(rd=rd_p, rs1=REG_SP, imm=_reunir(media, ADDI4SPN))
        if funct3 in cargas:
            mnemonico, mapa = cargas[funct3]
            return mnemonico, dict(rd=rd_p, rs1=rs1_p, imm=_reunir(media, mapa))
        if funct3 in guardas:
            mnemonico, mapa = guardas[funct3]
            return mnemonico, dict(rs2=rd_p, rs1=rs1_p, imm=_reunir(media, mapa))
        raise _ilegal(media)

    if cuadrante == CUADRANTE_1:
        if funct3 == F3_ADDI:
            return "addi", dict(rd=rd, rs1=rd, imm=inmediato_ci)
        if funct3 in (F3_JAL, F3_J):
            return "jal", dict(rd=REG_RA if funct3 == F3_JAL else 0,
                               imm=con_signo(_reunir(media, CJ), BITS_CJ))
        if funct3 == F3_LI:
            return "addi", dict(rd=rd, rs1=0, imm=inmediato_ci)
        if funct3 == F3_LUI:
            if rd == REG_SP:
                return "addi", dict(rd=REG_SP, rs1=REG_SP, imm=con_signo(_reunir(media, ADDI16SP), BITS_ADDI16SP))
            return "lui", dict(rd=rd, imm=sin_signo(con_signo(_reunir(media, LUI), BITS_LUI) >> 12, BITS_UIMM_LUI))
        if funct3 == F3_ARITMETICA:
            selector = campo(media, 11, 10)
            if selector == SELECTOR_REGISTROS:
                operacion = {v: k for k, v in ARITMETICA_REGISTROS.items()}[campo(media, 6, 5)]
                return operacion, dict(rd=rs1_p, rs1=rs1_p, rs2=rd_p)
            operacion = {v: k for k, v in ARITMETICA_INMEDIATA.items()}[selector]
            imm = inmediato_ci if operacion == "andi" else _reunir(media, CI)
            return operacion, dict(rd=rs1_p, rs1=rs1_p, imm=imm)
        # c.beqz / c.bnez
        return ("beq" if funct3 == F3_BEQZ else "bne"), dict(
            rs1=rs1_p, rs2=0, imm=con_signo(_reunir(media, CB), BITS_CB))

    if cuadrante == CUADRANTE_2:
        if funct3 == F3_SLLI:
            return "slli", dict(rd=rd, rs1=rd, imm=_reunir(media, CI))
        cargas_sp = {F3_FLDSP: ("fld", CARGA_SP_DOBLE), F3_LWSP: ("lw", CARGA_SP_PALABRA),
                     F3_FLWSP: ("flw", CARGA_SP_PALABRA)}
        guardas_sp = {F3_FSDSP: ("fsd", GUARDA_SP_DOBLE), F3_SWSP: ("sw", GUARDA_SP_PALABRA),
                      F3_FSWSP: ("fsw", GUARDA_SP_PALABRA)}
        if funct3 in cargas_sp:
            mnemonico, mapa = cargas_sp[funct3]
            return mnemonico, dict(rd=rd, rs1=REG_SP, imm=_reunir(media, mapa))
        if funct3 in guardas_sp:
            mnemonico, mapa = guardas_sp[funct3]
            return mnemonico, dict(rs2=rs2, rs1=REG_SP, imm=_reunir(media, mapa))
        # F3_SALTO_REG: c.jr, c.mv, c.ebreak, c.jalr, c.add según bit 12 y rs2
        bit12 = campo(media, 12, 12)
        if rs2 == 0:
            if bit12 and rd == 0:
                return "ebreak", {}
            if rd == 0:
                raise _ilegal(media)
            return "jalr", dict(rd=REG_RA if bit12 else 0, rs1=rd, imm=0)
        return "add", dict(rd=rd, rs1=rd if bit12 else 0, rs2=rs2)

    raise _ilegal(media)


# --- Mnemónicos c.* escritos a mano -------------------------------------------
# Forma de 32 bits de cada uno; el ensamblador exige que se pueda comprimir.

def _mismo_rd(base: str):
    return lambda rd, operando: (base, [rd, rd, operando])


FORMAS_EXPLICITAS: dict[str, Callable[..., tuple[str, list[str]]]] = {
    "c.nop": lambda: ("addi", ["zero", "zero", "0"]),
    "c.addi": _mismo_rd("addi"),
    "c.li": lambda rd, imm: ("addi", [rd, "zero", imm]),
    "c.lui": lambda rd, imm: ("lui", [rd, imm]),
    "c.addi16sp": lambda *ops: ("addi", ["sp", "sp", ops[-1]]),
    "c.addi4spn": lambda rd, sp, imm: ("addi", [rd, sp, imm]),
    "c.mv": lambda rd, rs: ("add", [rd, "zero", rs]),
    "c.add": _mismo_rd("add"),
    "c.sub": _mismo_rd("sub"), "c.xor": _mismo_rd("xor"), "c.or": _mismo_rd("or"), "c.and": _mismo_rd("and"),
    "c.andi": _mismo_rd("andi"), "c.slli": _mismo_rd("slli"),
    "c.srli": _mismo_rd("srli"), "c.srai": _mismo_rd("srai"),
    "c.lw": lambda rd, mem: ("lw", [rd, mem]), "c.lwsp": lambda rd, mem: ("lw", [rd, mem]),
    "c.sw": lambda rs, mem: ("sw", [rs, mem]), "c.swsp": lambda rs, mem: ("sw", [rs, mem]),
    "c.flw": lambda rd, mem: ("flw", [rd, mem]), "c.flwsp": lambda rd, mem: ("flw", [rd, mem]),
    "c.fsw": lambda rs, mem: ("fsw", [rs, mem]), "c.fswsp": lambda rs, mem: ("fsw", [rs, mem]),
    "c.fld": lambda rd, mem: ("fld", [rd, mem]), "c.fldsp": lambda rd, mem: ("fld", [rd, mem]),
    "c.fsd": lambda rs, mem: ("fsd", [rs, mem]), "c.fsdsp": lambda rs, mem: ("fsd", [rs, mem]),
    "c.j": lambda destino: ("jal", ["zero", destino]),
    "c.jal": lambda destino: ("jal", ["ra", destino]),
    "c.jr": lambda rs: ("jalr", ["zero", f"0({rs})"]),
    "c.jalr": lambda rs: ("jalr", ["ra", f"0({rs})"]),
    "c.beqz": lambda rs, destino: ("beq", [rs, "zero", destino]),
    "c.bnez": lambda rs, destino: ("bne", [rs, "zero", destino]),
    "c.ebreak": lambda: ("ebreak", []),
}
