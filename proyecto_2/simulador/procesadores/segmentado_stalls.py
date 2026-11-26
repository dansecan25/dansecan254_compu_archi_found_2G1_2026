"""Procesador segmentado de cinco etapas con stalls (especificación 5c)."""

from dataclasses import dataclass

from constants import latencias
from constants import procesadores as hardware
from constants.memoria import DIRECCION_FIN
from simulador.isa import semantica
from simulador.isa.instruccion import Instruccion
from simulador.nucleo.programa import Programa
from simulador.procesadores.base import Instantanea, Procesador


@dataclass
class _RegistroSegmentacion:
    instruccion: Instruccion
    a: int = 0
    b: int = 0
    resultado: int = 0


class SegmentadoStalls(Procesador):
    nombre = "Segmentado con stalls"

    def __init__(self):
        super().__init__()
        self.etapas: dict[str, _RegistroSegmentacion | None] = dict.fromkeys(hardware.ETAPAS)
        self.periodo_ps = max(latencias.LATENCIAS_PS[elemento] for elemento in (
            latencias.MEMORIA_INSTRUCCIONES, latencias.LECTURA_REGISTROS,
            latencias.ALU, latencias.MUL_DIV, latencias.MEMORIA_DATOS,
            latencias.ESCRITURA_REGISTROS,
        ))

    def cargar(self, programa: Programa) -> None:
        super().cargar(programa)
        self.etapas = dict.fromkeys(hardware.ETAPAS)
        self.terminado = self._es_fin(self.pc)

    def _ciclo(self) -> Instantanea:
        self.etapas["IF"] = self._buscar()
        busqueda, decodificacion, ejecucion, memoria, escritura = self.etapas.values()
        textos = {nombre: etapa.instruccion.texto if etapa else None for nombre, etapa in self.etapas.items()}
        eventos = []

        # WB escribe antes de que ID lea el banco en este mismo ciclo.
        if escritura is not None:
            self._escribir_destino(escritura.instruccion, escritura.resultado)
            self.metricas.instrucciones += 1

        if memoria is not None and memoria.instruccion.clase in ("load", "store"):
            leido = self._acceder_memoria(memoria.instruccion, memoria.resultado, memoria.b)
            if leido is not None:
                memoria.resultado = leido

        destino_salto = None
        if ejecucion is not None:
            ins = ejecucion.instruccion
            ejecucion.resultado = semantica.calcular(ins, ejecucion.a, ejecucion.b)
            if ins.clase in ("branch", "jump"):
                eventos.append("riesgo_control")
                if ins.clase == "jump" or ejecucion.resultado:
                    destino_salto = semantica.objetivo_salto(ins, ejecucion.a)
            elif ins.mnemonico in ("ecall", "ebreak"):
                destino_salto = DIRECCION_FIN

        siguiente_id = busqueda
        siguiente_ex = None
        if destino_salto is not None:
            self.pc = destino_salto
            if busqueda is not None or decodificacion is not None:
                self.metricas.flushes += 1
                eventos.append("flush")
            siguiente_id = None
        elif decodificacion is not None and any(
            etapa.instruccion.destino in decodificacion.instruccion.fuentes
            for etapa in (ejecucion, memoria) if etapa is not None
        ):
            # IF, ID y el PC se conservan. El hueco en EX es la burbuja.
            self.metricas.stalls += 1
            eventos.extend(("riesgo_datos", "stall"))
            siguiente_id = decodificacion
        else:
            if decodificacion is not None:
                decodificacion.a, decodificacion.b = self._operandos(decodificacion.instruccion)
                siguiente_ex = decodificacion
            if busqueda is not None:
                self.pc += busqueda.instruccion.tamano

        unidades = self._unidades_activas(eventos)
        self.etapas.update(IF=None, ID=siguiente_id, EX=siguiente_ex, MEM=ejecucion, WB=memoria)
        self.metricas.tiempo_ps += self.periodo_ps
        self.terminado = self._es_fin(self.pc) and all(etapa is None for etapa in self.etapas.values())
        return self._instantanea(textos, unidades, tuple(eventos))

    def _buscar(self) -> _RegistroSegmentacion | None:
        if self._es_fin(self.pc):
            return None
        if self.pc not in self.programa.instrucciones and any(
            self.etapas[nombre] is not None for nombre in ("ID", "EX", "MEM", "WB")
        ):
            # Una instrucción anterior aún puede redirigir esta búsqueda.
            return None
        return _RegistroSegmentacion(self._instruccion_en(self.pc))

    def _unidades_activas(self, eventos: list[str]) -> frozenset[str]:
        unidades = set()
        if self.etapas["IF"] is not None:
            unidades.update((hardware.PC, hardware.MEMORIA_INSTRUCCIONES, hardware.SUMADOR_PC))
        if self.etapas["ID"] is not None:
            unidades.update((hardware.CONTROL, hardware.BANCO_REGISTROS, "unidad_riesgos"))
        if ejecucion := self.etapas["EX"]:
            unidades.update(hardware.UNIDADES_POR_CLASE[ejecucion.instruccion.clase] - {
                hardware.PC, hardware.MEMORIA_INSTRUCCIONES, hardware.SUMADOR_PC,
                hardware.CONTROL, hardware.BANCO_REGISTROS, hardware.MEMORIA_DATOS, hardware.MUX_WB,
            })
        if (memoria := self.etapas["MEM"]) and memoria.instruccion.clase in ("load", "store"):
            unidades.add(hardware.MEMORIA_DATOS)
        if (escritura := self.etapas["WB"]) and escritura.instruccion.destino is not None:
            unidades.update((hardware.MUX_WB, hardware.BANCO_REGISTROS))
        if "riesgo_control" in eventos:
            unidades.add("unidad_riesgos")
        return frozenset(unidades)
