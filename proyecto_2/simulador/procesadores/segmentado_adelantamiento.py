"""Segmentado con unidad de riesgos y adelantamiento (especificación 5d)."""

from constants.registros import BANCO_ENTERO
from simulador.isa.instruccion import Instruccion
from simulador.procesadores.segmentado import RegistroSegmentacion, Segmentado
from utils.bits import sin_signo


class SegmentadoAdelantamiento(Segmentado):
    nombre = "Segmentado con adelantamiento"

    def _debe_esperar(self, ins: Instruccion, ejecucion: RegistroSegmentacion | None,
                      memoria: RegistroSegmentacion | None) -> bool:
        # Una carga en EX entrega su dato al final del siguiente ciclo (MEM).
        return (ejecucion is not None and ejecucion.instruccion.clase == "load"
                and self._depende_de(ins, ejecucion))

    def _operandos_ex(self, ejecucion: RegistroSegmentacion, memoria: RegistroSegmentacion | None,
                      escritura: RegistroSegmentacion | None) -> tuple[int, int, int]:
        resultados = {}
        # MEM/WB se considera primero para que EX/MEM tenga prioridad.
        for productor in (escritura, memoria):
            if productor is None:
                continue
            if productor is memoria and productor.instruccion.clase == "load":
                continue  # El dato de una carga solo se adelanta desde MEM/WB.
            destino = productor.instruccion.destino
            if destino in ejecucion.instruccion.fuentes:
                resultados[destino] = sin_signo(productor.resultado)

        rs1 = (BANCO_ENTERO, ejecucion.instruccion.rs1)
        rs2 = (BANCO_ENTERO, ejecucion.instruccion.rs2)
        return (resultados.get(rs1, ejecucion.a), resultados.get(rs2, ejecucion.b),
                (rs1 in resultados) + (rs2 in resultados))
