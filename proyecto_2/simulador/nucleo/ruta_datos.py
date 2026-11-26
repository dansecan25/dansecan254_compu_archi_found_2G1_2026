"""Qué bloques del diagrama usa cada clase de instrucción, por fase o completa."""

from constants.procesadores import (
    EX,
    FASES_POR_CLASE,
    REGISTROS_INTERNOS_POR_FASE,
    UNIDADES_EX_POR_CLASE,
    UNIDADES_POR_FASE,
)


def unidades_de_fase(clase: str, fase: str) -> frozenset[str]:
    if fase == EX:
        return UNIDADES_EX_POR_CLASE[clase]
    return UNIDADES_POR_FASE[fase]


def unidades_de_clase(clase: str) -> frozenset[str]:
    """Uniciclo: todas las fases ocurren en el mismo ciclo."""
    return frozenset().union(*(unidades_de_fase(clase, fase) for fase in FASES_POR_CLASE[clase]))


def unidades_de_fase_multiciclo(clase: str, fase: str) -> frozenset[str]:
    """Multiciclo: además, el registro interno que guarda el resultado de la fase."""
    return unidades_de_fase(clase, fase) | REGISTROS_INTERNOS_POR_FASE[fase]
