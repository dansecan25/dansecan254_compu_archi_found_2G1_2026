"""Ruta de datos de cinco etapas compartida por los dos segmentados."""

from abc import abstractmethod
from dataclasses import dataclass

from constants import procesadores as hardware
from constants.isa import TAMANO_INSTRUCCION, TAMANO_INSTRUCCION_COMPRIMIDA
from constants.memoria import DIRECCION_FIN
from simulador.isa import compresion, semantica
from simulador.isa.decodificador import decodificar
from simulador.isa.instruccion import Instruccion
from simulador.nucleo.programa import Programa
from simulador.nucleo.temporizacion import ciclos_ex_segmentado, periodo_segmentado
from simulador.procesadores.base import Instantanea, Procesador


@dataclass
class RegistroSegmentacion:
    instruccion: Instruccion
    a: int = 0
    b: int = 0
    c: int = 0          # rs3: solo fmadd y familia
    resultado: int = 0
    ciclos_ex_restantes: int | None = None   # None: todavía no empieza EX


class Segmentado(Procesador):
    con_forwarding = False   # el mux de forwarding alarga EX (constants/latencias.py)

    def __init__(self):
        super().__init__()
        self.etapas: dict[str, RegistroSegmentacion | None] = dict.fromkeys(hardware.ETAPAS)
        self._texto_sincronizado: bytes | None = None
        self.periodo_ps = periodo_segmentado(self.con_forwarding)

    def cargar(self, programa: Programa) -> None:
        super().cargar(programa)
        self.etapas = dict.fromkeys(hardware.ETAPAS)
        self._texto_sincronizado = None
        self.terminado = self._es_fin(self.pc)

    def _ciclo(self) -> Instantanea:
        self.etapas["IF"] = self._buscar()
        busqueda, decodificacion, ejecucion, memoria, escritura = self.etapas.values()
        textos = {nombre: etapa.instruccion.texto if etapa else None for nombre, etapa in self.etapas.items()}
        clases = {nombre: etapa.instruccion.clase if etapa else None for nombre, etapa in self.etapas.items()}
        eventos = []

        # WB escribe antes de que ID lea el banco en este mismo ciclo.
        if escritura is not None:
            self._escribir_destino(escritura.instruccion, escritura.resultado)
            self.metricas.instrucciones += 1

        if memoria is not None and memoria.instruccion.clase in hardware.CLASES_DE_MEMORIA:
            leido = self._acceder_memoria(memoria.instruccion, memoria.resultado, memoria.b)
            if leido is not None:
                memoria.resultado = leido

        destino_salto = None
        ex_ocupada = False
        if ejecucion is not None and ejecucion.ciclos_ex_restantes is not None:
            # Unidad larga (multiplicador, divisor, FPU) que sigue trabajando: ya calculó.
            ejecucion.ciclos_ex_restantes -= 1
            ex_ocupada = ejecucion.ciclos_ex_restantes > 0
        elif ejecucion is not None:
            ins = ejecucion.instruccion
            a, b, c, adelantamientos = self._operandos_ex(ejecucion, memoria, escritura)
            self.metricas.adelantamientos += adelantamientos
            if adelantamientos:
                eventos.extend(("riesgo_datos", "adelantamiento"))
            ejecucion.b = b  # MEM usa el dato de rs2 en los stores.
            ejecucion.resultado = self._calcular(ins, a, b, c)
            ejecucion.ciclos_ex_restantes = ciclos_ex_segmentado(ins.clase, self.con_forwarding) - 1
            ex_ocupada = ejecucion.ciclos_ex_restantes > 0
            if ins.clase in ("branch", "jump"):
                eventos.append("riesgo_control")
                if ins.clase == "jump" or ejecucion.resultado:
                    destino_salto = semantica.objetivo_salto(ins, a)
                eventos.append("salto_tomado" if destino_salto is not None else "salto_no_tomado")
            elif ins.mnemonico in hardware.MNEMONICOS_FIN:
                destino_salto = DIRECCION_FIN
            elif ins.mnemonico == "fence.i":
                # MEM ya aplicó las escrituras anteriores. IF e ID pueden tener texto viejo.
                self._texto_sincronizado = bytes(self.memoria.datos[:self.programa.fin_texto])
                destino_salto = ins.pc + ins.tamano

        siguiente_id = busqueda
        siguiente_ex = None
        siguiente_mem = ejecucion
        if ex_ocupada:
            # Riesgo estructural: la unidad larga no ha terminado. EX se queda con su
            # instrucción, MEM recibe una burbuja e IF/ID esperan.
            self.metricas.stalls += 1
            eventos.append("stall")
            siguiente_id, siguiente_ex, siguiente_mem = decodificacion, ejecucion, None
        elif destino_salto is not None:
            self.pc = destino_salto
            if busqueda is not None or decodificacion is not None:
                self.metricas.flushes += 1
                eventos.append("flush")
            siguiente_id = None
        elif decodificacion is not None and self._debe_esperar(decodificacion.instruccion, ejecucion, memoria):
            # IF, ID y el PC se conservan. El hueco en EX es la burbuja.
            self.metricas.stalls += 1
            if "riesgo_datos" not in eventos:
                eventos.append("riesgo_datos")
            eventos.append("stall")
            siguiente_id = decodificacion
        else:
            if decodificacion is not None:
                decodificacion.a, decodificacion.b, decodificacion.c = self._operandos(decodificacion.instruccion)
                siguiente_ex = decodificacion
            if busqueda is not None:
                self.pc += busqueda.instruccion.tamano

        unidades = self._unidades_activas(eventos)
        self.etapas.update(IF=None, ID=siguiente_id, EX=siguiente_ex, MEM=siguiente_mem, WB=memoria)
        self.metricas.tiempo_ps += self.periodo_ps
        self.terminado = self._es_fin(self.pc) and all(etapa is None for etapa in self.etapas.values())
        return self._instantanea(textos, unidades, tuple(eventos), clases=clases)

    @staticmethod
    def _depende_de(ins: Instruccion, productor: RegistroSegmentacion | None) -> bool:
        return productor is not None and productor.instruccion.destino in ins.fuentes

    @abstractmethod
    def _debe_esperar(self, ins: Instruccion, ejecucion: RegistroSegmentacion | None,
                      memoria: RegistroSegmentacion | None) -> bool:
        """Indica si ID necesita insertar una burbuja antes de pasar a EX."""

    def _operandos_ex(self, ejecucion: RegistroSegmentacion, memoria: RegistroSegmentacion | None,
                      escritura: RegistroSegmentacion | None) -> tuple[int, int, int, int]:
        """Devuelve los operandos para EX y la cantidad de adelantamientos."""
        return ejecucion.a, ejecucion.b, ejecucion.c, 0

    def _buscar(self) -> RegistroSegmentacion | None:
        if self._es_fin(self.pc):
            return None
        try:
            return RegistroSegmentacion(self._instruccion_en(self.pc))
        except RuntimeError:
            # Una instrucción anterior aún puede redirigir la búsqueda especulativa.
            if any(self.etapas.values()):
                return None
            raise

    def _instruccion_en(self, pc: int) -> Instruccion:
        texto = self._texto_sincronizado
        if texto is None:
            return super()._instruccion_en(pc)

        breve = TAMANO_INSTRUCCION_COMPRIMIDA
        if pc % breve or not 0 <= pc <= len(texto) - breve:
            raise RuntimeError(f"El PC 0x{pc:08x} no apunta a una instrucción del programa")
        palabra = int.from_bytes(texto[pc:pc + breve], "little")
        tamano = breve if compresion.es_comprimida(palabra) else TAMANO_INSTRUCCION
        if pc + tamano > len(texto):
            raise RuntimeError(f"Instrucción truncada en PC 0x{pc:08x}")
        if tamano != breve:
            palabra = int.from_bytes(texto[pc:pc + tamano], "little")

        original = self.programa.instrucciones.get(pc)
        if original is not None and original.tamano == tamano and original.codificacion == palabra:
            return original
        try:
            return decodificar(palabra, pc, f"0x{palabra:0{2 * tamano}x}")
        except ValueError as error:
            raise RuntimeError(f"PC 0x{pc:08x}: {error}") from None

    def _unidades_activas(self, eventos: list[str]) -> frozenset[str]:
        unidades = set()
        if self.etapas["IF"] is not None:
            unidades.update(hardware.UNIDADES_POR_FASE[hardware.IF])
        if self.etapas["ID"] is not None:
            unidades.update(hardware.UNIDADES_POR_FASE[hardware.ID])
            unidades.add(hardware.UNIDAD_RIESGOS)
        if ejecucion := self.etapas["EX"]:
            unidades.update(hardware.UNIDADES_EX_POR_CLASE.get(ejecucion.instruccion.clase, ()))
        if (memoria := self.etapas["MEM"]) and memoria.instruccion.clase in hardware.CLASES_DE_MEMORIA:
            unidades.update(hardware.UNIDADES_POR_FASE[hardware.MEM])
        if (escritura := self.etapas["WB"]) and escritura.instruccion.destino is not None:
            unidades.update(hardware.UNIDADES_POR_FASE[hardware.WB])
        if "riesgo_control" in eventos:
            unidades.add(hardware.UNIDAD_RIESGOS)
        if "adelantamiento" in eventos:
            unidades.add(hardware.UNIDAD_ADELANTAMIENTO)
        return frozenset(unidades)
