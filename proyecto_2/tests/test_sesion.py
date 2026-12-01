import unittest
from pathlib import Path

from constants.interfaz import HISTORIAL_EJECUCIONES
from interfaz.sesion import Sesion
from simulador.isa.errores import ErrorEnsamblador
from simulador.procesadores import PROCESADORES
from simulador.procesadores.base import Instantanea
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.segmentado_stalls import SegmentadoStalls
from simulador.procesadores.uniciclo import Uniciclo
from utils.bits import con_signo

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"
AMBOS = ("Uniciclo", "Multiciclo")


class UnicicloConEventos(Uniciclo):
    """Reporta riesgo de control en cada branch, como lo harán los segmentados."""
    nombre = "Con eventos"

    def _ciclo(self) -> Instantanea:
        clase = self._instruccion_en(self.pc).clase
        instantanea = super()._ciclo()
        if clase == "branch":
            instantanea.eventos = ("riesgo_control",)
        return instantanea


class PruebasSesion(unittest.TestCase):
    def test_catalogo_ofrece_los_modelos_hechos(self):
        self.assertEqual(tuple(PROCESADORES), (*AMBOS, SegmentadoStalls.nombre, SegmentadoAdelantamiento.nombre))

    def test_comparar_segmentados_hasta_adelantamiento(self):
        sesion = Sesion()
        sesion.cargar("addi t0, x0, 7\nadd t1, t0, t0\n",
                      (SegmentadoStalls.nombre, SegmentadoAdelantamiento.nombre))
        self.assertTrue(sesion.ejecutar_hasta("adelantamiento"))
        self.assertIn("adelantamiento", sesion.instantaneas[1].eventos)
        self.assertNotIn("adelantamiento", sesion.instantaneas[0].eventos)

        sesion.ejecutar_todo()
        stalls, adelantamiento = sesion.procesadores
        self.assertEqual((stalls.regs.leer(6), adelantamiento.regs.leer(6)), (14, 14))
        self.assertEqual((stalls.metricas.stalls, adelantamiento.metricas.stalls), (2, 0))
        self.assertEqual((stalls.metricas.adelantamientos, adelantamiento.metricas.adelantamientos), (0, 2))
        self.assertEqual(len(sesion.historial[0].resumenes), 2)

    def test_ejecutar_todo_con_dos_procesadores(self):
        sesion = Sesion()
        sesion.cargar((EJEMPLOS / "ordenar_enteros_godbolt_O1.s").read_text(), AMBOS)
        sesion.ejecutar_todo()
        self.assertTrue(sesion.terminada)
        for cpu in sesion.procesadores:
            self.assertEqual(con_signo(cpu.regs.leer(10)), -7)
        (ejecucion,) = sesion.historial
        fila = ejecucion.resumenes
        self.assertEqual(ejecucion.fuente, (EJEMPLOS / "ordenar_enteros_godbolt_O1.s").read_text())
        self.assertEqual([r.procesador for r in fila], list(AMBOS))
        self.assertEqual(fila[0].instrucciones, fila[1].instrucciones)
        self.assertLess(fila[0].ciclos, fila[1].ciclos)

    def test_paso_sigue_al_que_no_termino(self):
        sesion = Sesion()
        sesion.cargar("li a0, 1\nli a1, 2\n", AMBOS)
        uni, multi = sesion.paso()
        self.assertEqual((uni.ciclo, multi.ciclo), (1, 1))
        sesion.paso()
        self.assertTrue(sesion.procesadores[0].terminado)
        uni, multi = sesion.paso()
        self.assertEqual((uni.ciclo, multi.ciclo), (2, 3))   # el uniciclo conserva su última
        self.assertFalse(sesion.historial)
        sesion.ejecutar_todo()
        self.assertEqual(len(sesion.historial), 1)
        sesion.paso()                                     # terminada: no falla ni duplica
        self.assertEqual(len(sesion.historial), 1)

    def test_historial_guarda_las_ultimas_diez(self):
        sesion = Sesion()
        for n in range(HISTORIAL_EJECUCIONES + 2):
            sesion.cargar("nop\n" * (n + 1), AMBOS)
            sesion.ejecutar_todo()
        self.assertEqual(len(sesion.historial), HISTORIAL_EJECUCIONES)
        self.assertEqual(sesion.historial[0].resumenes[0].instrucciones, HISTORIAL_EJECUCIONES + 2)

    def test_reiniciar_vuelve_al_inicio(self):
        sesion = Sesion()
        sesion.cargar("li a0, 5\n", AMBOS)
        sesion.ejecutar_todo()
        sesion.reiniciar()
        self.assertFalse(sesion.terminada)
        self.assertEqual(sesion.instantaneas, [None, None])
        self.assertEqual(sesion.procesadores[0].regs.leer(10), 0)

    def test_hasta_evento(self):
        sesion = Sesion({**PROCESADORES, UnicicloConEventos.nombre: UnicicloConEventos})
        sesion.cargar("li a0, 3\nciclo:\naddi a0, a0, -1\nbnez a0, ciclo\nli a1, 9\n",
                      ("Con eventos", "Multiciclo"))
        self.assertTrue(sesion.ejecutar_hasta("riesgo_control"))
        self.assertEqual(sesion.instantaneas[0].ciclo, 3)
        self.assertEqual(sesion.instantaneas[0].eventos, ("riesgo_control",))
        self.assertTrue(sesion.ejecutar_hasta("riesgo_control"))
        self.assertTrue(sesion.ejecutar_hasta("riesgo_control"))
        self.assertFalse(sesion.ejecutar_hasta("riesgo_control"))   # terminó sin otro branch
        self.assertTrue(sesion.terminada)

    def test_retroceder_deja_el_estado_del_paso_anterior(self):
        sesion = Sesion()
        sesion.cargar((EJEMPLOS / "ordenar_enteros_godbolt_O1.s").read_text(), AMBOS)
        for _ in range(30):
            sesion.paso()
        esperado = [(i.ciclo, i.pc, i.registros, i.etapas) for i in sesion.instantaneas]
        memoria = [bytes(cpu.memoria.datos) for cpu in sesion.procesadores]
        sesion.paso()
        sesion.retroceder()
        self.assertEqual([(i.ciclo, i.pc, i.registros, i.etapas) for i in sesion.instantaneas], esperado)
        self.assertEqual([bytes(cpu.memoria.datos) for cpu in sesion.procesadores], memoria)

    def test_retroceder_al_inicio_y_tras_terminar(self):
        sesion = Sesion()
        sesion.cargar("li a0, 1\nli a1, 2\n", AMBOS)
        sesion.retroceder()                         # sin pasos: no hace nada
        self.assertEqual(sesion.instantaneas, [None, None])
        sesion.paso()
        sesion.retroceder()
        self.assertEqual(sesion.instantaneas, [None, None])
        sesion.ejecutar_todo()
        sesion.retroceder()
        self.assertFalse(sesion.terminada)
        sesion.ejecutar_todo()
        self.assertEqual(len(sesion.historial), 1)   # no se registra dos veces

    def test_error_de_ensamblado_con_linea(self):
        with self.assertRaises(ErrorEnsamblador) as contexto:
            Sesion().cargar("nop\ninstruccion_rara a0\n", AMBOS)
        self.assertEqual(contexto.exception.numero_linea, 2)

    def test_limite_de_ciclos(self):
        sesion = Sesion()
        sesion.cargar("ciclo:\nj ciclo\n", AMBOS)
        with self.assertRaises(RuntimeError):
            sesion.ejecutar_todo(limite_ciclos=50)


if __name__ == "__main__":
    unittest.main()
