"""Etapas, eventos y unidades de hardware que comparten procesadores e interfaz."""

ETAPAS = ("IF", "ID", "EX", "MEM", "WB")

# Eventos que un procesador puede reportar en un ciclo. La interfaz permite
# "ejecutar hasta" cualquiera de ellos (especificación, punto 9).
EVENTOS = (
    "riesgo_datos",
    "riesgo_control",
    "stall",
    "flush",
    "adelantamiento",
)

LIMITE_CICLOS = 1_000_000   # evita colgar la interfaz con un ciclo infinito

# Bloques del diagrama. Los diagramas usan exactamente estos nombres.
PC = "pc"
MEMORIA_INSTRUCCIONES = "memoria_instrucciones"
CONTROL = "control"
BANCO_REGISTROS = "banco_registros"
EXTENSOR_SIGNO = "extensor_signo"
ALU = "alu"
MUL_DIV = "mul_div"
MEMORIA_DATOS = "memoria_datos"
SUMADOR_PC = "sumador_pc"
SUMADOR_SALTO = "sumador_salto"
MUX_ALU = "mux_alu"
MUX_WB = "mux_wb"
MUX_PC = "mux_pc"

_BUSQUEDA = (PC, MEMORIA_INSTRUCCIONES, SUMADOR_PC, CONTROL, BANCO_REGISTROS)

# Bloques que usa cada clase de instrucción en la ruta de datos uniciclo.
UNIDADES_POR_CLASE = {
    "alu":    frozenset(_BUSQUEDA + (EXTENSOR_SIGNO, MUX_ALU, ALU, MUX_WB)),
    "mul":    frozenset(_BUSQUEDA + (MUL_DIV, MUX_WB)),
    "div":    frozenset(_BUSQUEDA + (MUL_DIV, MUX_WB)),
    "load":   frozenset(_BUSQUEDA + (EXTENSOR_SIGNO, MUX_ALU, ALU, MEMORIA_DATOS, MUX_WB)),
    "store":  frozenset(_BUSQUEDA + (EXTENSOR_SIGNO, MUX_ALU, ALU, MEMORIA_DATOS)),
    "branch": frozenset(_BUSQUEDA + (EXTENSOR_SIGNO, ALU, SUMADOR_SALTO, MUX_PC)),
    "jump":   frozenset(_BUSQUEDA + (EXTENSOR_SIGNO, ALU, SUMADOR_SALTO, MUX_PC, MUX_WB)),
    "system": frozenset(_BUSQUEDA),
}
