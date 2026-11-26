"""Tabla de instrucciones de RV32GC según la greencard (opcode, funct3, funct7).

Por ahora contiene RV32I, RV32M y Zifencei. F, D, A y Zicsr se agregan aquí
mismo con su propio formato (ver docs/PLAN_DE_TRABAJO.md, tareas D1/Y3/Y4).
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


class Definicion(NamedTuple):
    formato: str
    opcode: int
    funct3: int = 0
    funct7: int = 0      # en SISTEMA guarda funct12
    clase: str = "alu"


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
}

# Bytes que mueve cada carga/almacenamiento y si la carga extiende el signo.
ACCESO_MEMORIA = {
    "lb": (1, True), "lh": (2, True), "lw": (4, True),
    "lbu": (1, False), "lhu": (2, False),
    "sb": (1, False), "sh": (2, False), "sw": (4, False),
}

# Cantidades de operandos válidas en ensamblador por formato.
OPERANDOS_POR_FORMATO = {
    R: (3,), I: (3,), I_DESPLAZAMIENTO: (3,), I_CARGA: (2,),
    I_SALTO: (2, 3),     # jalr rd, imm(rs1) | jalr rd, rs1, imm
    S: (2,), B: (3,), U: (2,), J: (2,),
    FENCE: (0, 2),       # fence.i | fence pred, succ
    SISTEMA: (0,),
}

# Rangos de inmediatos (bits con signo) por formato.
BITS_INMEDIATO = {I: 12, I_CARGA: 12, I_SALTO: 12, S: 12, B: 13, J: 21}
BITS_DESPLAZAMIENTO = 5
BITS_INMEDIATO_U = 20

# fence sin operandos = fence iorw, iorw
BITS_FENCE = {"i": 0b1000, "o": 0b0100, "r": 0b0010, "w": 0b0001}
FENCE_COMPLETO = "iorw"
