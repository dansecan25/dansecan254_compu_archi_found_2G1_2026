"""Procesador uniciclo (especificación 5a): una instrucción completa por ciclo.

Migrado de proyecto_2/Simulador/cpuUniciclo.py del semestre anterior,
reescrito sobre el ensamblador y la semántica compartidos. Corrige:
  * registros ABI leídos como xN por su segundo carácter (a0 -> x0, sp -> error);
  * PC y memoria contados por instrucción/celda en vez de por byte;
  * inmediatos negativos mal extendidos (addi x1, x0, -5 daba -4101);
  * resultados sin truncar a 32 bits;
  * directivas y líneas vacías que consumían ciclos;
  * máximo de 64 instrucciones;
  * tiempo medido con el reloj de Python en vez del periodo del hardware;
  * errores tragados por 'except Exception' que detenían la ejecución en silencio.
"""

from constants.procesadores import ETAPAS
from simulador.isa import semantica
from simulador.nucleo.ruta_datos import unidades_de_clase
from simulador.nucleo.temporizacion import periodo_uniciclo
from simulador.procesadores.base import Instantanea, Procesador


class Uniciclo(Procesador):
    nombre = "Uniciclo"

    def __init__(self):
        super().__init__()
        self.periodo_ps = periodo_uniciclo()

    def _ciclo(self) -> Instantanea:
        ins = self._instruccion_en(self.pc)
        a, b = self._operandos(ins)
        resultado = semantica.calcular(ins, a, b)
        siguiente = self.pc + ins.tamano

        if ins.clase in ("load", "store"):
            leido = self._acceder_memoria(ins, resultado, b)
            if leido is not None:
                self._escribir_destino(ins, leido)
        elif ins.clase == "branch":
            if resultado:
                siguiente = semantica.objetivo_salto(ins, a)
        elif ins.clase == "jump":
            siguiente = semantica.objetivo_salto(ins, a)
            self._escribir_destino(ins, resultado)
        else:
            self._escribir_destino(ins, resultado)

        self.pc = siguiente
        self.metricas.instrucciones += 1
        self.metricas.tiempo_ps += self.periodo_ps
        self.terminado = self._es_fin(siguiente) or ins.mnemonico in ("ecall", "ebreak")
        # En uniciclo la instrucción ocupa todas las etapas en el mismo ciclo.
        return self._instantanea(dict.fromkeys(ETAPAS, ins.texto), unidades_de_clase(ins.clase))
