"""Semántica de RV32A (tarea Y4): instrucciones atómicas sobre palabras de 32 bits.

En EX la ALU solo entrega la dirección (rs1, sin desplazamiento). La lectura,
la operación y la escritura ocurren juntas en MEM (procesadores/base.py), y
rd recibe el valor que había en memoria. Con un solo núcleo, aq/rl no cambian
el resultado: se codifican pero no se simulan.

lr.w reserva la dirección; sc.w escribe solo si la reserva sigue vigente y
devuelve 0 si escribió o 1 si no.
"""

from simulador.isa.semantica import semantica
from utils.bits import con_signo

LR, SC = "lr.w", "sc.w"
SC_EXITO, SC_FALLO = 0, 1

# Valor nuevo en memoria a partir del anterior y de rs2.
OPERACIONES_AMO = {
    "amoswap.w": lambda viejo, b: b,
    "amoadd.w":  lambda viejo, b: viejo + b,
    "amoxor.w":  lambda viejo, b: viejo ^ b,
    "amoand.w":  lambda viejo, b: viejo & b,
    "amoor.w":   lambda viejo, b: viejo | b,
    "amomin.w":  lambda viejo, b: viejo if con_signo(viejo) <= con_signo(b) else b,
    "amomax.w":  lambda viejo, b: viejo if con_signo(viejo) >= con_signo(b) else b,
    "amominu.w": lambda viejo, b: min(viejo, b),
    "amomaxu.w": lambda viejo, b: max(viejo, b),
}

semantica(LR, SC, *OPERACIONES_AMO)(lambda ins, a, b, c: a)
