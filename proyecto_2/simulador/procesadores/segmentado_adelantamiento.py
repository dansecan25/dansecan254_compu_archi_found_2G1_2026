"""Segmentado con unidad de riesgos y adelantamiento (especificación 5d)."""

from constants.procesadores import CLASES_CON_DATO_DE_MEMORIA
from constants.registros import BANCO_FLOTANTE
from simulador.isa.instruccion import Instruccion
from simulador.procesadores.segmentado import RegistroSegmentacion, Segmentado
from utils.bits import sin_signo


class SegmentadoAdelantamiento(Segmentado):
    nombre = "Segmentado con forwarding"
    con_forwarding = True

    def _debe_esperar(self, ins: Instruccion, ejecucion: RegistroSegmentacion | None,
                      memoria: RegistroSegmentacion | None) -> bool:
        # Una carga (o atómica) en EX entrega su dato al final del siguiente ciclo (MEM).
        return (ejecucion is not None and ejecucion.instruccion.clase in CLASES_CON_DATO_DE_MEMORIA
                and self._depende_de(ins, ejecucion))

    def _operandos_ex(self, ejecucion: RegistroSegmentacion, memoria: RegistroSegmentacion | None,
                      escritura: RegistroSegmentacion | None) -> tuple[int, int, int, int]:
        resultados = {}
        # MEM/WB se considera primero para que EX/MEM tenga prioridad.
        for productor in (escritura, memoria):
            if productor is None:
                continue
            if productor is memoria and productor.instruccion.clase in CLASES_CON_DATO_DE_MEMORIA:
                continue  # El dato de una carga solo se adelanta desde MEM/WB.
            destino = productor.instruccion.destino
            if destino in ejecucion.instruccion.fuentes:
                # Las cargas leen con signo; un entero se adelanta como lo guardaría el banco x.
                # Un flotante ocupa 64 bits: no se recorta.
                banco, _ = destino
                resultados[destino] = (productor.resultado if banco == BANCO_FLOTANTE
                                       else sin_signo(productor.resultado))

        # Cada operando con su banco: x5 y f5 son registros distintos.
        ins = ejecucion.instruccion
        leidos = tuple(zip(ins.bancos[1:], (ins.rs1, ins.rs2, ins.rs3)))
        a, b, c = (resultados.get(registro, valor)
                   for registro, valor in zip(leidos, (ejecucion.a, ejecucion.b, ejecucion.c)))
        return a, b, c, sum(registro in resultados for registro in leidos)
