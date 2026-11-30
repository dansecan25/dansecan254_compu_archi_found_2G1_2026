"""Tabla de instrucciones de RV32GC según la greencard (opcode, funct3, funct7).

G = I + M + A + F + D + Zicsr + Zifencei. La extensión C (16 bits) no tiene
tabla propia: cada instrucción comprimida equivale a una de esta tabla
(simulador/isa/compresion.py).
"""

from typing import NamedTuple

TAMANO_INSTRUCCION = 4
TAMANO_INSTRUCCION_COMPRIMIDA = 2
MASCARA_NO_COMPRIMIDA = 0b11   # los 2 bits bajos en 11 indican instrucción de 32 bits

OPCODE_OP = 0b0110011
OPCODE_OP_IMM = 0b0010011
OPCODE_LOAD = 0b0000011
OPCODE_STORE = 0b0100011
OPCODE_BRANCH = 0b1100011
OPCODE_JAL = 0b1101111
OPCODE_JALR = 0b1100111
OPCODE_LUI = 0b0110111
OPCODE_AUIPC = 0b0010111
OPCODE_MISC_MEM = 0b0001111
OPCODE_SYSTEM = 0b1110011
OPCODE_LOAD_FP = 0b0000111
OPCODE_STORE_FP = 0b0100111
OPCODE_OP_FP = 0b1010011
OPCODE_MADD = 0b1000011
OPCODE_MSUB = 0b1000111
OPCODE_NMSUB = 0b1001011
OPCODE_NMADD = 0b1001111
OPCODE_AMO = 0b0101111

FUNCT7_BASE = 0b0000000
FUNCT7_ALTERNO = 0b0100000   # sub, sra, srai
FUNCT7_MULDIV = 0b0000001

# Formatos de la greencard. Los subtipos de I solo cambian cómo se escriben
# los operandos en ensamblador; la codificación es la del tipo I.
R = "R"
I = "I"                  # addi rd, rs1, imm
I_DESPLAZAMIENTO = "I_D" # slli rd, rs1, shamt (funct7 en imm[11:5])
I_CARGA = "I_L"          # lw rd, imm(rs1)
I_SALTO = "I_J"          # jalr rd, imm(rs1)
S = "S"
B = "B"
U = "U"
J = "J"
FENCE = "FENCE"
SISTEMA = "SYS"          # ecall/ebreak: funct12 en imm[11:0]
R2 = "R2"                # fsqrt rd, rs1: tipo R con rs2 fijo (fcvt lo usa para el tipo entero)
R4 = "R4"                # fmadd rd, rs1, rs2, rs3: rs3 en [31:27], formato en [26:25]
AMO = "A"                # amoadd.w rd, rs2, (rs1): funct5 en [31:27], aq/rl en [26:25]
CSR = "CSR"              # csrrw rd, csr, rs1: número de CSR en imm[11:0]
CSR_I = "CSR_I"          # csrrwi rd, csr, uimm: uimm de 5 bits en el campo rs1

# Bancos de cada operando (rd, rs1, rs2, rs3): x = enteros, f = flotantes.
ENTEROS = "xxxx"
FLOTANTES = "ffff"

# Modo de redondeo (campo rm = funct3 de las instrucciones de punto flotante).
RNE, RTZ, RDN, RUP, RMM, DYN = 0b000, 0b001, 0b010, 0b011, 0b100, 0b111
MODOS_REDONDEO = {"rne": RNE, "rtz": RTZ, "rdn": RDN, "rup": RUP, "rmm": RMM, "dyn": DYN}

# Formato del operando flotante: campo fmt de la greencard.
FMT_S, FMT_D = 0b00, 0b01

# aq/rl de las atómicas, escritos como sufijo del mnemónico (amoadd.w.aqrl).
SUFIJOS_ORDEN = {".aqrl": 0b11, ".aq": 0b10, ".rl": 0b01}


class Definicion(NamedTuple):
    formato: str
    opcode: int
    funct3: int = 0
    funct7: int = 0      # en SISTEMA guarda funct12; en R4, fmt; en AMO, funct5 << 2
    clase: str = "alu"
    bancos: str = ENTEROS
    rs2_fijo: int | None = None   # R2 y lr.w: valor fijo del campo rs2
    con_rm: bool = False          # funct3 es el modo de redondeo (operando opcional)
    rm_defecto: int = DYN         # si no se escribe: dinámico (CSR frm)


def _fp(funct5: int, fmt: int, funct3: int = 0, bancos: str = FLOTANTES, rs2: int | None = None,
        con_rm: bool = False, rm_defecto: int = DYN) -> Definicion:
    """Instrucción de OP-FP: funct7 = funct5 | fmt."""
    return Definicion(R2 if rs2 is not None else R, OPCODE_OP_FP, funct3, funct5 << 2 | fmt,
                      "fpu", bancos, rs2, con_rm, rm_defecto)


def _amo(funct5: int, rs2: int | None = None) -> Definicion:
    return Definicion(AMO, OPCODE_AMO, 0b010, funct5 << 2, "amo", rs2_fijo=rs2)


def _extension_fd(sufijo: str, fmt: int, otro: str, fmt_otro: int) -> dict[str, Definicion]:
    """F (sufijo s) y D (sufijo d) tienen las mismas instrucciones; cambia fmt."""
    ancho = {"s": 0b010, "d": 0b011}[sufijo]   # funct3 de flw/fsw y fld/fsd
    return {
        f"fl{'w' if sufijo == 's' else 'd'}": Definicion(I_CARGA, OPCODE_LOAD_FP, ancho, clase="load",
                                                         bancos="fxxx"),
        f"fs{'w' if sufijo == 's' else 'd'}": Definicion(S, OPCODE_STORE_FP, ancho, clase="store",
                                                         bancos="xxfx"),
        f"fmadd.{sufijo}":  Definicion(R4, OPCODE_MADD, 0, fmt, "fpu", FLOTANTES, con_rm=True),
        f"fmsub.{sufijo}":  Definicion(R4, OPCODE_MSUB, 0, fmt, "fpu", FLOTANTES, con_rm=True),
        f"fnmsub.{sufijo}": Definicion(R4, OPCODE_NMSUB, 0, fmt, "fpu", FLOTANTES, con_rm=True),
        f"fnmadd.{sufijo}": Definicion(R4, OPCODE_NMADD, 0, fmt, "fpu", FLOTANTES, con_rm=True),
        f"fadd.{sufijo}":   _fp(0b00000, fmt, con_rm=True),
        f"fsub.{sufijo}":   _fp(0b00001, fmt, con_rm=True),
        f"fmul.{sufijo}":   _fp(0b00010, fmt, con_rm=True),
        f"fdiv.{sufijo}":   _fp(0b00011, fmt, con_rm=True),
        f"fsqrt.{sufijo}":  _fp(0b01011, fmt, rs2=0, con_rm=True),
        f"fsgnj.{sufijo}":  _fp(0b00100, fmt, 0b000),
        f"fsgnjn.{sufijo}": _fp(0b00100, fmt, 0b001),
        f"fsgnjx.{sufijo}": _fp(0b00100, fmt, 0b010),
        f"fmin.{sufijo}":   _fp(0b00101, fmt, 0b000),
        f"fmax.{sufijo}":   _fp(0b00101, fmt, 0b001),
        f"feq.{sufijo}":    _fp(0b10100, fmt, 0b010, "xffx"),
        f"flt.{sufijo}":    _fp(0b10100, fmt, 0b001, "xffx"),
        f"fle.{sufijo}":    _fp(0b10100, fmt, 0b000, "xffx"),
        f"fclass.{sufijo}": _fp(0b11100, fmt, 0b001, "xfxx", rs2=0),
        f"fcvt.w.{sufijo}":  _fp(0b11000, fmt, bancos="xfxx", rs2=0, con_rm=True),
        f"fcvt.wu.{sufijo}": _fp(0b11000, fmt, bancos="xfxx", rs2=1, con_rm=True),
        # De entero a double nunca redondea: clang y binutils las codifican con rne.
        f"fcvt.{sufijo}.w":  _fp(0b11010, fmt, bancos="fxxx", rs2=0, con_rm=True,
                                 rm_defecto=RNE if sufijo == "d" else DYN),
        f"fcvt.{sufijo}.wu": _fp(0b11010, fmt, bancos="fxxx", rs2=1, con_rm=True,
                                 rm_defecto=RNE if sufijo == "d" else DYN),
        # Entre precisiones: rs2 indica el formato de origen.
        f"fcvt.{sufijo}.{otro}": _fp(0b01000, fmt, rs2=fmt_otro, con_rm=True,
                                     rm_defecto=RNE if sufijo == "d" else DYN),
    }


INSTRUCCIONES: dict[str, Definicion] = {
    # RV32I: registro-registro
    "add":  Definicion(R, OPCODE_OP, 0b000, FUNCT7_BASE),
    "sub":  Definicion(R, OPCODE_OP, 0b000, FUNCT7_ALTERNO),
    "sll":  Definicion(R, OPCODE_OP, 0b001, FUNCT7_BASE),
    "slt":  Definicion(R, OPCODE_OP, 0b010, FUNCT7_BASE),
    "sltu": Definicion(R, OPCODE_OP, 0b011, FUNCT7_BASE),
    "xor":  Definicion(R, OPCODE_OP, 0b100, FUNCT7_BASE),
    "srl":  Definicion(R, OPCODE_OP, 0b101, FUNCT7_BASE),
    "sra":  Definicion(R, OPCODE_OP, 0b101, FUNCT7_ALTERNO),
    "or":   Definicion(R, OPCODE_OP, 0b110, FUNCT7_BASE),
    "and":  Definicion(R, OPCODE_OP, 0b111, FUNCT7_BASE),
    # RV32I: inmediatos
    "addi":  Definicion(I, OPCODE_OP_IMM, 0b000),
    "slti":  Definicion(I, OPCODE_OP_IMM, 0b010),
    "sltiu": Definicion(I, OPCODE_OP_IMM, 0b011),
    "xori":  Definicion(I, OPCODE_OP_IMM, 0b100),
    "ori":   Definicion(I, OPCODE_OP_IMM, 0b110),
    "andi":  Definicion(I, OPCODE_OP_IMM, 0b111),
    "slli":  Definicion(I_DESPLAZAMIENTO, OPCODE_OP_IMM, 0b001, FUNCT7_BASE),
    "srli":  Definicion(I_DESPLAZAMIENTO, OPCODE_OP_IMM, 0b101, FUNCT7_BASE),
    "srai":  Definicion(I_DESPLAZAMIENTO, OPCODE_OP_IMM, 0b101, FUNCT7_ALTERNO),
    # RV32I: memoria
    "lb":  Definicion(I_CARGA, OPCODE_LOAD, 0b000, clase="load"),
    "lh":  Definicion(I_CARGA, OPCODE_LOAD, 0b001, clase="load"),
    "lw":  Definicion(I_CARGA, OPCODE_LOAD, 0b010, clase="load"),
    "lbu": Definicion(I_CARGA, OPCODE_LOAD, 0b100, clase="load"),
    "lhu": Definicion(I_CARGA, OPCODE_LOAD, 0b101, clase="load"),
    "sb":  Definicion(S, OPCODE_STORE, 0b000, clase="store"),
    "sh":  Definicion(S, OPCODE_STORE, 0b001, clase="store"),
    "sw":  Definicion(S, OPCODE_STORE, 0b010, clase="store"),
    # RV32I: control de flujo
    "beq":  Definicion(B, OPCODE_BRANCH, 0b000, clase="branch"),
    "bne":  Definicion(B, OPCODE_BRANCH, 0b001, clase="branch"),
    "blt":  Definicion(B, OPCODE_BRANCH, 0b100, clase="branch"),
    "bge":  Definicion(B, OPCODE_BRANCH, 0b101, clase="branch"),
    "bltu": Definicion(B, OPCODE_BRANCH, 0b110, clase="branch"),
    "bgeu": Definicion(B, OPCODE_BRANCH, 0b111, clase="branch"),
    "jal":  Definicion(J, OPCODE_JAL, clase="jump"),
    "jalr": Definicion(I_SALTO, OPCODE_JALR, 0b000, clase="jump"),
    "lui":   Definicion(U, OPCODE_LUI),
    "auipc": Definicion(U, OPCODE_AUIPC),
    # RV32I: sistema y Zifencei
    "fence":   Definicion(FENCE, OPCODE_MISC_MEM, 0b000, clase="system"),
    "fence.i": Definicion(FENCE, OPCODE_MISC_MEM, 0b001, clase="system"),
    "ecall":   Definicion(SISTEMA, OPCODE_SYSTEM, 0b000, 0, clase="system"),
    "ebreak":  Definicion(SISTEMA, OPCODE_SYSTEM, 0b000, 1, clase="system"),
    # RV32M
    "mul":    Definicion(R, OPCODE_OP, 0b000, FUNCT7_MULDIV, "mul"),
    "mulh":   Definicion(R, OPCODE_OP, 0b001, FUNCT7_MULDIV, "mul"),
    "mulhsu": Definicion(R, OPCODE_OP, 0b010, FUNCT7_MULDIV, "mul"),
    "mulhu":  Definicion(R, OPCODE_OP, 0b011, FUNCT7_MULDIV, "mul"),
    "div":    Definicion(R, OPCODE_OP, 0b100, FUNCT7_MULDIV, "div"),
    "divu":   Definicion(R, OPCODE_OP, 0b101, FUNCT7_MULDIV, "div"),
    "rem":    Definicion(R, OPCODE_OP, 0b110, FUNCT7_MULDIV, "div"),
    "remu":   Definicion(R, OPCODE_OP, 0b111, FUNCT7_MULDIV, "div"),
    # RV32F y RV32D
    **_extension_fd("s", FMT_S, "d", FMT_D),
    **_extension_fd("d", FMT_D, "s", FMT_S),
    # Movimientos de bits entre bancos (solo precisión simple en RV32)
    "fmv.x.w": _fp(0b11100, FMT_S, 0b000, "xfxx", rs2=0),
    "fmv.w.x": _fp(0b11110, FMT_S, 0b000, "fxxx", rs2=0),
    # RV32A
    "lr.w":      _amo(0b00010, rs2=0),
    "sc.w":      _amo(0b00011),
    "amoswap.w": _amo(0b00001),
    "amoadd.w":  _amo(0b00000),
    "amoxor.w":  _amo(0b00100),
    "amoand.w":  _amo(0b01100),
    "amoor.w":   _amo(0b01000),
    "amomin.w":  _amo(0b10000),
    "amomax.w":  _amo(0b10100),
    "amominu.w": _amo(0b11000),
    "amomaxu.w": _amo(0b11100),
    # Zicsr
    "csrrw":  Definicion(CSR, OPCODE_SYSTEM, 0b001, clase="csr"),
    "csrrs":  Definicion(CSR, OPCODE_SYSTEM, 0b010, clase="csr"),
    "csrrc":  Definicion(CSR, OPCODE_SYSTEM, 0b011, clase="csr"),
    "csrrwi": Definicion(CSR_I, OPCODE_SYSTEM, 0b101, clase="csr"),
    "csrrsi": Definicion(CSR_I, OPCODE_SYSTEM, 0b110, clase="csr"),
    "csrrci": Definicion(CSR_I, OPCODE_SYSTEM, 0b111, clase="csr"),
}

# Registros de control y estado que existen en el simulador (número de la greencard).
CSR_FFLAGS, CSR_FRM, CSR_FCSR = 0x001, 0x002, 0x003
CSR_CYCLE, CSR_TIME, CSR_INSTRET = 0xC00, 0xC01, 0xC02
CSR_CYCLEH, CSR_TIMEH, CSR_INSTRETH = 0xC80, 0xC81, 0xC82
CSRS = {
    "fflags": CSR_FFLAGS, "frm": CSR_FRM, "fcsr": CSR_FCSR,
    "cycle": CSR_CYCLE, "time": CSR_TIME, "instret": CSR_INSTRET,
    "cycleh": CSR_CYCLEH, "timeh": CSR_TIMEH, "instreth": CSR_INSTRETH,
}
CSRS_SOLO_LECTURA = (CSR_CYCLE, CSR_TIME, CSR_INSTRET, CSR_CYCLEH, CSR_TIMEH, CSR_INSTRETH)
BITS_UIMM_CSR = 5

# Bytes que mueve cada carga/almacenamiento y si la carga extiende el signo.
ACCESO_MEMORIA = {
    "lb": (1, True), "lh": (2, True), "lw": (4, True),
    "lbu": (1, False), "lhu": (2, False),
    "sb": (1, False), "sh": (2, False), "sw": (4, False),
    "flw": (4, False), "fld": (8, False), "fsw": (4, False), "fsd": (8, False),
}
TAMANO_ATOMICA = 4   # RV32A solo tiene la variante .w

# Cantidades de operandos válidas en ensamblador por formato.
OPERANDOS_POR_FORMATO = {
    R: (3,), I: (3,), I_DESPLAZAMIENTO: (3,), I_CARGA: (2,),
    I_SALTO: (2, 3),     # jalr rd, imm(rs1) | jalr rd, rs1, imm
    S: (2,), B: (3,), U: (2,), J: (2,),
    FENCE: (0, 2),       # fence.i | fence pred, succ
    SISTEMA: (0,),
    R2: (2,), R4: (4,),
    AMO: (2, 3),         # lr.w rd, (rs1) | amoadd.w rd, rs2, (rs1)
    CSR: (3,), CSR_I: (3,),
}

# Rangos de inmediatos (bits con signo) por formato.
BITS_INMEDIATO = {I: 12, I_CARGA: 12, I_SALTO: 12, S: 12, B: 13, J: 21}
BITS_DESPLAZAMIENTO = 5
BITS_INMEDIATO_U = 20

# fence sin operandos = fence iorw, iorw
BITS_FENCE = {"i": 0b1000, "o": 0b0100, "r": 0b0010, "w": 0b0001}
FENCE_COMPLETO = "iorw"
