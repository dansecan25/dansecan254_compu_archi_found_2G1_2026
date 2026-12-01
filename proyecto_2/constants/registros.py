"""Nombres de registros según la tabla de convención de llamadas de la greencard."""

NOMBRES_ABI_ENTEROS = (
    "zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2",
    "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5",
    "a6", "a7", "s2", "s3", "s4", "s5", "s6", "s7",
    "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6",
)

NOMBRES_ABI_FLOTANTES = (
    "ft0", "ft1", "ft2", "ft3", "ft4", "ft5", "ft6", "ft7",
    "fs0", "fs1", "fa0", "fa1", "fa2", "fa3", "fa4", "fa5",
    "fa6", "fa7", "fs2", "fs3", "fs4", "fs5", "fs6", "fs7",
    "fs8", "fs9", "fs10", "fs11", "ft8", "ft9", "ft10", "ft11",
)

ALIAS_ENTEROS = {"fp": 8}   # fp es otro nombre de s0

BANCO_ENTERO = "x"
BANCO_FLOTANTE = "f"
SIN_BANCO = "-"   # operando que la instrucción no usa (en Instruccion.bancos)

REGISTRO_CERO = 0
REGISTRO_RA = 1
REGISTRO_SP = 2
