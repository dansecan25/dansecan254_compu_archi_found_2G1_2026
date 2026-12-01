"""Mapa de memoria del simulador (un solo espacio de direcciones por bytes).

    0x00000000  segmento de texto (instrucciones codificadas)
    base_datos  segmento de datos (.data/.rodata/.bss), alineado
    ...         libre
    tope        pila (sp arranca aquí y crece hacia abajo)
"""

TAMANO_MEMORIA = 64 * 1024

ALINEACION_DATOS = 16

# La vista filtrada de GodBolt quita '.comm', así que un bloque de globales en
# cero ('.L_MergedGlobals') llega usado pero sin definir y sin tamaño. Se le
# reserva su mayor desplazamiento conocido (por sus alias) más este margen.
RESERVA_SIMBOLO_SIN_TAMANO = 1024
ALINEACION_PILA = 16   # la ABI de RISC-V exige sp alineado a 16

PILA_INICIAL = TAMANO_MEMORIA - ALINEACION_PILA

# Valor inicial de ra: cuando main hace 'ret' el PC llega aquí y el programa
# termina, así el código de GodBolt se ejecuta tal cual.
DIRECCION_FIN = 0xFFFFFFFC
