"""Registros de control y estado que usa el código que genera clang para C.

  * fflags (banderas acumuladas de punto flotante), frm (modo de redondeo)
    y fcsr (los dos juntos: frm en [7:5], fflags en [4:0]).
  * cycle, time e instret (y sus mitades altas): contadores de solo lectura.
    Salen de las métricas del procesador, así que cada modelo ve SUS ciclos.
    cycle incluye el ciclo en curso; instret, las instrucciones ya completadas
    (en un segmentado, las que pasaron por WB); time, nanosegundos simulados.
"""

from constants.isa import (
    CSR_CYCLE,
    CSR_CYCLEH,
    CSR_FCSR,
    CSR_FFLAGS,
    CSR_FRM,
    CSR_INSTRET,
    CSR_INSTRETH,
    CSR_TIME,
    CSR_TIMEH,
    CSRS_SOLO_LECTURA,
    RNE,
)
from utils.bits import MASCARA_32, mascara

BITS_FFLAGS = 5
BITS_FRM = 3
PS_POR_NS = 1000


class ArchivoCSR:
    def __init__(self, metricas):
        self.metricas = metricas    # la del procesador: fuente de cycle/time/instret
        self.fflags = 0
        self.frm = RNE

    def acumular(self, banderas: int) -> None:
        """Las banderas de fflags se acumulan (OR) hasta que el programa las borre."""
        self.fflags |= banderas

    def leer(self, numero: int) -> int:
        contadores = {
            CSR_CYCLE: self.metricas.ciclos,
            CSR_TIME: self.metricas.tiempo_ps // PS_POR_NS,
            CSR_INSTRET: self.metricas.instrucciones,
        }
        if numero == CSR_FFLAGS:
            return self.fflags
        if numero == CSR_FRM:
            return self.frm
        if numero == CSR_FCSR:
            return self.frm << BITS_FFLAGS | self.fflags
        if numero in contadores:
            return contadores[numero] & MASCARA_32
        altas = {CSR_CYCLEH: CSR_CYCLE, CSR_TIMEH: CSR_TIME, CSR_INSTRETH: CSR_INSTRET}
        if numero in altas:
            return (contadores[altas[numero]] >> 32) & MASCARA_32
        raise ValueError(f"CSR 0x{numero:03x} no existe en el simulador")

    def escribir(self, numero: int, valor: int) -> None:
        if numero in CSRS_SOLO_LECTURA:
            raise ValueError(f"El CSR 0x{numero:03x} es de solo lectura")
        if numero == CSR_FFLAGS:
            self.fflags = valor & mascara(BITS_FFLAGS)
        elif numero == CSR_FRM:
            self.frm = valor & mascara(BITS_FRM)
        elif numero == CSR_FCSR:
            self.fflags = valor & mascara(BITS_FFLAGS)
            self.frm = (valor >> BITS_FFLAGS) & mascara(BITS_FRM)
        else:
            raise ValueError(f"CSR 0x{numero:03x} no existe en el simulador")
