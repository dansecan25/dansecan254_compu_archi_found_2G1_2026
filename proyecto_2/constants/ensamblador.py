"""Directivas que entiende el preprocesador."""

TAMANO_DIRECTIVA = {
    ".byte": 1,
    ".half": 2, ".short": 2, ".2byte": 2,
    ".word": 4, ".long": 4, ".4byte": 4,
    ".quad": 8, ".dword": 8, ".8byte": 8,
}

DIRECTIVAS_SECCION = (".text", ".data", ".bss", ".rodata", ".section")
DIRECTIVAS_ALINEACION = (".p2align", ".align", ".balign")
DIRECTIVAS_RELLENO = (".zero", ".space")
DIRECTIVAS_CADENA = (".asciz", ".string", ".ascii")
DIRECTIVAS_CADENA_SIN_NULO = (".ascii",)
DIRECTIVAS_ALIAS = (".set", ".equ")      # .set nombre, expresión (igual que 'nombre = expresión')
DIRECTIVAS_COMUN = (".comm", ".lcomm")   # .comm nombre, tamaño[, alineación]: bloque en cero

PREFIJO_TEXTO = ".text"
PREFIJOS_DATOS = (".data", ".sdata", ".rodata", ".srodata", ".bss", ".sbss")

SECCION_TEXTO = "texto"
SECCION_DATOS = "datos"
SECCION_IGNORADA = "ignorar"

# Si una "instrucción" desconocida es una de estas palabras, lo pegado es C sin compilar.
PALABRAS_DE_C = frozenset((
    "int", "void", "char", "short", "long", "float", "double", "unsigned", "signed",
    "static", "const", "struct", "union", "enum", "typedef", "return", "if", "else",
    "for", "while", "do", "switch", "uint8_t", "uint16_t", "uint32_t", "int32_t", "int64_t",
))
AVISO_CODIGO_C = ("esto es código C. El simulador ejecuta ensamblador: compílelo en "
                  "godbolt.org con 'RISC-V rv32gc clang (trunk)' y pegue la salida")
