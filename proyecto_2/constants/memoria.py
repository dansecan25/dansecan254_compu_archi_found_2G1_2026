"""Mapa de memoria del simulador (un solo espacio de direcciones por bytes).

    0x00000000  segmento de texto (instrucciones codificadas)
    base_datos  segmento de datos (.data/.rodata/.bss), alineado
    ...         libre
    tope        pila (sp arranca aquí y crece hacia abajo)
"""

TAMANO_MEMORIA = 64 * 1024

ALINEACION_DATOS = 16
ALINEACION_PILA = 16   # la ABI de RISC-V exige sp alineado a 16

PILA_INICIAL = TAMANO_MEMORIA - ALINEACION_PILA

# Valor inicial de ra: cuando main hace 'ret' el PC llega aquí y el programa
# termina, así el código de GodBolt se ejecuta tal cual.
DIRECCION_FIN = 0xFFFFFFFC
