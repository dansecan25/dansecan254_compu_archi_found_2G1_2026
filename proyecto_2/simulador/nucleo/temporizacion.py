"""Periodos de reloj derivados de las latencias por elemento de hardware."""

from math import ceil

from constants.latencias import ELEMENTO_EX_POR_CLASE, ELEMENTO_POR_FASE, LATENCIAS_PS, UNIDADES_LARGAS
from constants.procesadores import EX, FASES_POR_CLASE


def elemento_de_fase(clase: str, fase: str) -> str:
    return ELEMENTO_EX_POR_CLASE[clase] if fase == EX else ELEMENTO_POR_FASE[fase]


def latencia_fase(clase: str, fase: str) -> int:
    return LATENCIAS_PS[elemento_de_fase(clase, fase)]


def latencia_ruta(clase: str) -> int:
    """Tiempo en ps que tarda una instrucción de esa clase en recorrer su ruta completa."""
    return sum(latencia_fase(clase, fase) for fase in FASES_POR_CLASE[clase])


def periodo_uniciclo() -> int:
    """El reloj uniciclo debe alcanzar para la instrucción más lenta, aunque no se ejecute."""
    return max(latencia_ruta(clase) for clase in FASES_POR_CLASE)


def periodo_multiciclo() -> int:
    """La fase más lenta de la ruta de datos base (sin unidades largas)."""
    return max(
        latencia_fase(clase, fase)
        for clase, fases in FASES_POR_CLASE.items()
        for fase in fases
        if elemento_de_fase(clase, fase) not in UNIDADES_LARGAS
    )


def ciclos_de_fase(clase: str, fase: str) -> int:
    """Ciclos de reloj multiciclo que ocupa la fase (más de 1 solo en unidades largas)."""
    return ceil(latencia_fase(clase, fase) / periodo_multiciclo())


def ciclos_por_instruccion(clase: str) -> int:
    return sum(ciclos_de_fase(clase, fase) for fase in FASES_POR_CLASE[clase])
