"""Periodos de reloj derivados de las latencias por elemento de hardware."""

from constants.latencias import LATENCIAS_PS, RUTA_POR_CLASE


def latencia_ruta(clase: str) -> int:
    """Tiempo en ps que tarda una instrucción de esa clase en recorrer su ruta completa."""
    return sum(LATENCIAS_PS[elemento] for elemento in RUTA_POR_CLASE[clase])


def periodo_uniciclo() -> int:
    """El reloj uniciclo debe alcanzar para la instrucción más lenta, aunque no se ejecute."""
    return max(latencia_ruta(clase) for clase in RUTA_POR_CLASE)
