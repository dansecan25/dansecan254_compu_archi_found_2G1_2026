"""Semántica de RV32I y Zifencei (columna 'Description' de la greencard).

Las de tipo I leen el inmediato de ins.imm; a y b son los valores de rs1 y rs2.
"""

from simulador.isa.semantica import semantica
from utils.bits import con_signo, sin_signo

_DESPLAZAMIENTO = 0x1F   # solo los 5 bits bajos de rs2 cuentan en sll/srl/sra


semantica("add")(lambda ins, a, b, c: sin_signo(a + b))
semantica("sub")(lambda ins, a, b, c: sin_signo(a - b))
semantica("sll")(lambda ins, a, b, c: sin_signo(a << (b & _DESPLAZAMIENTO)))
semantica("slt")(lambda ins, a, b, c: int(con_signo(a) < con_signo(b)))
semantica("sltu")(lambda ins, a, b, c: int(a < b))
semantica("xor")(lambda ins, a, b, c: a ^ b)
semantica("srl")(lambda ins, a, b, c: a >> (b & _DESPLAZAMIENTO))
semantica("sra")(lambda ins, a, b, c: sin_signo(con_signo(a) >> (b & _DESPLAZAMIENTO)))
semantica("or")(lambda ins, a, b, c: a | b)
semantica("and")(lambda ins, a, b, c: a & b)

semantica("addi")(lambda ins, a, b, c: sin_signo(a + ins.imm))
semantica("slti")(lambda ins, a, b, c: int(con_signo(a) < ins.imm))
semantica("sltiu")(lambda ins, a, b, c: int(a < sin_signo(ins.imm)))   # imm se extiende y compara sin signo
semantica("xori")(lambda ins, a, b, c: sin_signo(a ^ ins.imm))
semantica("ori")(lambda ins, a, b, c: sin_signo(a | ins.imm))
semantica("andi")(lambda ins, a, b, c: sin_signo(a & ins.imm))
semantica("slli")(lambda ins, a, b, c: sin_signo(a << ins.imm))
semantica("srli")(lambda ins, a, b, c: a >> ins.imm)
semantica("srai")(lambda ins, a, b, c: sin_signo(con_signo(a) >> ins.imm))

# Cargas y almacenamientos: la ALU calcula la dirección efectiva rs1 + imm.
semantica("lb", "lh", "lw", "lbu", "lhu", "sb", "sh", "sw")(lambda ins, a, b, c: sin_signo(a + ins.imm))

# Saltos condicionales: 1 = tomado.
semantica("beq")(lambda ins, a, b, c: int(a == b))
semantica("bne")(lambda ins, a, b, c: int(a != b))
semantica("blt")(lambda ins, a, b, c: int(con_signo(a) < con_signo(b)))
semantica("bge")(lambda ins, a, b, c: int(con_signo(a) >= con_signo(b)))
semantica("bltu")(lambda ins, a, b, c: int(a < b))
semantica("bgeu")(lambda ins, a, b, c: int(a >= b))

# jal/jalr escriben en rd la dirección de retorno; el destino lo da objetivo_salto().
semantica("jal", "jalr")(lambda ins, a, b, c: sin_signo(ins.pc + ins.tamano))

semantica("lui")(lambda ins, a, b, c: sin_signo(ins.imm))
semantica("auipc")(lambda ins, a, b, c: sin_signo(ins.pc + ins.imm))

# Sin efecto en un procesador de un solo núcleo sin cachés.
semantica("fence", "fence.i", "ecall", "ebreak")(lambda ins, a, b, c: 0)
