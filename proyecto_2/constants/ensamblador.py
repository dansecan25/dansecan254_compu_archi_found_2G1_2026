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

PREFIJO_TEXTO = ".text"
PREFIJOS_DATOS = (".data", ".sdata", ".rodata", ".srodata", ".bss", ".sbss")

SECCION_TEXTO = "texto"
SECCION_DATOS = "datos"
SECCION_IGNORADA = "ignorar"
