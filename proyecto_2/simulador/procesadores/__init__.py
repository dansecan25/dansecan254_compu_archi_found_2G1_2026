"""Procesadores que la interfaz ofrece en sus selectores, por nombre visible.

Cada modelo nuevo (los segmentados) se agrega aquí y aparece solo en la interfaz.
"""

from simulador.procesadores.multiciclo import Multiciclo
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.segmentado_stalls import SegmentadoStalls
from simulador.procesadores.uniciclo import Uniciclo

PROCESADORES = {
    clase.nombre: clase
    for clase in (Uniciclo, Multiciclo, SegmentadoStalls, SegmentadoAdelantamiento)
}
