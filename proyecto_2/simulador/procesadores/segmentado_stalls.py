"""Segmentado que resuelve las dependencias esperando a WB (especificación 5c)."""

from simulador.isa.instruccion import Instruccion
from simulador.procesadores.segmentado import RegistroSegmentacion, Segmentado


class SegmentadoStalls(Segmentado):
    nombre = "Segmentado con stalls"

    def _debe_esperar(self, ins: Instruccion, ejecucion: RegistroSegmentacion | None,
                      memoria: RegistroSegmentacion | None) -> bool:
        return self._depende_de(ins, ejecucion) or self._depende_de(ins, memoria)
