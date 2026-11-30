"""Etapas, eventos y unidades de hardware que comparten procesadores e interfaz."""

IF, ID, EX, MEM, WB = "IF", "ID", "EX", "MEM", "WB"
ETAPAS = (IF, ID, EX, MEM, WB)

# Eventos que un procesador puede reportar en un ciclo. La interfaz permite
# "ejecutar hasta" cualquiera de ellos (especificación, punto 9).
EVENTOS = (
    "riesgo_datos",
    "riesgo_control",
    "salto_tomado",
    "salto_no_tomado",
    "stall",
    "flush",
    "adelantamiento",
)

LIMITE_CICLOS = 1_000_000   # evita colgar la interfaz con un ciclo infinito

# Instrucciones que detienen la simulación (no hay sistema operativo que las atienda).
MNEMONICOS_FIN = ("ecall", "ebreak")

# Fases que recorre cada clase de instrucción. Es la máquina de estados del
# multiciclo y, recorrida de corrido, la ruta del uniciclo.
FASES_POR_CLASE = {
    "alu":    (IF, ID, EX, WB),
    "mul":    (IF, ID, EX, WB),
    "div":    (IF, ID, EX, WB),
    "load":   (IF, ID, EX, MEM, WB),
    "store":  (IF, ID, EX, MEM),
    "branch": (IF, ID, EX),
    "jump":   (IF, ID, EX, WB),     # WB escribe la dirección de retorno en rd
    "fpu":    (IF, ID, EX, WB),
    "amo":    (IF, ID, EX, MEM, WB),  # MEM lee, opera y escribe; WB guarda el valor anterior
    "csr":    (IF, ID, EX, WB),     # EX lee y escribe el CSR; WB guarda el valor anterior
    "system": (IF, ID),
}

# Clases que pasan por la memoria de datos y las que traen de ella el valor de rd
# (este último solo está disponible al final de MEM: no se puede adelantar desde EX).
CLASES_DE_MEMORIA = ("load", "store", "amo")
CLASES_CON_DATO_DE_MEMORIA = ("load", "amo")
# Clases cuyo valor de rd sale de EX (ALU, MUL/DIV, FPU o CSR) y no de la memoria.
CLASES_CON_RESULTADO_DE_EX = ("alu", "mul", "div", "fpu", "jump", "csr")

# Bloques del diagrama. Los diagramas usan exactamente estos nombres.
PC = "pc"
MEMORIA_INSTRUCCIONES = "memoria_instrucciones"
CONTROL = "control"
BANCO_REGISTROS = "banco_registros"
EXTENSOR_SIGNO = "extensor_signo"
ALU = "alu"
MUL_DIV = "mul_div"
FPU = "fpu"
MEMORIA_DATOS = "memoria_datos"
SUMADOR_PC = "sumador_pc"
SUMADOR_SALTO = "sumador_salto"
MUX_ALU = "mux_alu"
MUX_WB = "mux_wb"
MUX_PC = "mux_pc"
UNIDAD_RIESGOS = "unidad_riesgos"
UNIDAD_ADELANTAMIENTO = "unidad_adelantamiento"
# Solo en el diagrama del segmentado: se encienden junto con la unidad de adelantamiento.
MUX_ADELANTO_A = "mux_adelanto_a"
MUX_ADELANTO_B = "mux_adelanto_b"

# Registros de segmentación, por la etapa que los lee (IF/ID lo lee ID, etc.).
REGISTRO_IF_ID = "registro_if_id"
REGISTRO_ID_EX = "registro_id_ex"
REGISTRO_EX_MEM = "registro_ex_mem"
REGISTRO_MEM_WB = "registro_mem_wb"
REGISTRO_QUE_LEE = {ID: REGISTRO_IF_ID, EX: REGISTRO_ID_EX, MEM: REGISTRO_EX_MEM, WB: REGISTRO_MEM_WB}

# Bloques que usa cada fase, comunes a todas las clases (EX depende de la clase).
UNIDADES_POR_FASE = {
    IF:  frozenset((PC, MEMORIA_INSTRUCCIONES, SUMADOR_PC)),
    ID:  frozenset((CONTROL, BANCO_REGISTROS)),
    MEM: frozenset((MEMORIA_DATOS,)),
    WB:  frozenset((BANCO_REGISTROS, MUX_WB)),
}

_CALCULO_CON_INMEDIATO = frozenset((EXTENSOR_SIGNO, MUX_ALU, ALU))
_CALCULO_DE_SALTO = frozenset((EXTENSOR_SIGNO, ALU, SUMADOR_SALTO, MUX_PC))

UNIDADES_EX_POR_CLASE = {
    "alu":    _CALCULO_CON_INMEDIATO,
    "mul":    frozenset((MUL_DIV,)),
    "div":    frozenset((MUL_DIV,)),
    "load":   _CALCULO_CON_INMEDIATO,
    "store":  _CALCULO_CON_INMEDIATO,
    "branch": _CALCULO_DE_SALTO,
    "jump":   _CALCULO_DE_SALTO,
    "fpu":    frozenset((FPU,)),
    "amo":    frozenset((ALU,)),           # dirección = rs1, sin inmediato
    "csr":    frozenset((ALU,)),
}

# Registros internos del multiciclo: guardan el resultado de una fase para la
# siguiente (Patterson & Hennessy, ruta de datos multiciclo).
REGISTRO_INSTRUCCION = "registro_instruccion"   # IR
REGISTRO_A = "registro_a"
REGISTRO_B = "registro_b"
REGISTRO_SALIDA_ALU = "registro_salida_alu"     # ALUOut
REGISTRO_DATO_MEMORIA = "registro_dato_memoria" # MDR

REGISTROS_INTERNOS = (
    REGISTRO_INSTRUCCION,
    REGISTRO_A,
    REGISTRO_B,
    REGISTRO_SALIDA_ALU,
    REGISTRO_DATO_MEMORIA,
)

REGISTROS_INTERNOS_POR_FASE = {
    IF:  frozenset((REGISTRO_INSTRUCCION,)),
    ID:  frozenset((REGISTRO_A, REGISTRO_B)),
    EX:  frozenset((REGISTRO_SALIDA_ALU,)),
    MEM: frozenset((REGISTRO_DATO_MEMORIA,)),
    WB:  frozenset(),
}
