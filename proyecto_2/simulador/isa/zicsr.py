"""Semántica de Zicsr (tarea Y4): leer y modificar registros de control y estado.

Todas leen el valor anterior del CSR hacia rd y escriben uno nuevo:
  csrrw: el operando          csrrs: anterior | operando   csrrc: anterior & ~operando
El operando es rs1 o, en las variantes con i, el inmediato de 5 bits (que
el decodificador deja en ins.rs1). csrrs/csrrc con operando x0 (o 0) no
escriben: así csrr lee cycle sin intentar escribir un CSR de solo lectura.

En EX la semántica solo entrega el operando; el procesador hace la lectura
y la escritura en su ArchivoCSR (simulador/nucleo/csr.py).
"""

from constants.registros import REGISTRO_CERO
from simulador.isa.instruccion import Instruccion
from simulador.isa.semantica import semantica

INMEDIATAS = ("csrrwi", "csrrsi", "csrrci")

semantica("csrrw", "csrrs", "csrrc")(lambda ins, a, b, c: a)
semantica(*INMEDIATAS)(lambda ins, a, b, c: ins.rs1)


def nuevo_valor(ins: Instruccion, anterior: int, operando: int) -> int | None:
    """Valor a escribir en el CSR, o None si la instrucción no escribe."""
    operacion = ins.mnemonico.removesuffix("i")
    if operacion == "csrrw":
        return operando
    if ins.rs1 == REGISTRO_CERO:   # rs1 = x0 o uimm = 0
        return None
    return anterior | operando if operacion == "csrrs" else anterior & ~operando
