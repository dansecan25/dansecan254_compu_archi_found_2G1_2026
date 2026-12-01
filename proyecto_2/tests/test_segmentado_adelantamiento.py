import unittest
from pathlib import Path

from constants.procesadores import UNIDAD_ADELANTAMIENTO
from simulador.isa.ensamblador import ensamblar
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.uniciclo import Uniciclo


class PruebasSegmentadoAdelantamiento(unittest.TestCase):
    def setUp(self):
        self.cpu = SegmentadoAdelantamiento()

    def test_adelanta_desde_ex_mem_y_mem_wb_en_el_mismo_ciclo(self):
        self.cpu.cargar(ensamblar("addi t0, x0, 5\naddi t1, x0, 3\nadd t2, t0, t1\n"))
        instante = self.cpu.ejecutar_hasta(lambda ciclo: "adelantamiento" in ciclo.eventos)
        self.assertEqual(instante.etapas["EX"], "add t2, t0, t1")
        self.assertIn(UNIDAD_ADELANTAMIENTO, instante.unidades_activas)
        self.assertEqual(instante.eventos.count("adelantamiento"), 1)
        self.assertEqual(self.cpu.metricas.adelantamientos, 2)
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.regs.leer(7), 8)
        self.assertEqual(self.cpu.metricas.stalls, 0)
        self.assertEqual(self.cpu.metricas.ciclos, 7)

    def test_ex_mem_tiene_prioridad_y_x0_no_se_adelanta(self):
        self.cpu.cargar(ensamblar("addi t0, x0, 5\naddi t0, x0, 9\nadd t1, t0, t0\n"
                                 "addi x0, x0, 7\naddi t2, x0, 3\n"))
        self.cpu.ejecutar_hasta()
        self.assertEqual((self.cpu.regs.leer(6), self.cpu.regs.leer(7)), (18, 3))
        self.assertEqual(self.cpu.metricas.adelantamientos, 2)
        self.assertEqual(self.cpu.metricas.stalls, 0)

    def test_carga_inmediata_inserta_una_burbuja_y_adelanta_dato_con_signo(self):
        self.cpu.cargar(ensamblar("addi t0, x0, -1\nsw t0, 0(sp)\nlb a0, 0(sp)\n"
                                 "addi a1, a0, 2\n"))
        riesgo = self.cpu.ejecutar_hasta(lambda ciclo: "stall" in ciclo.eventos)
        self.assertEqual(riesgo.etapas["EX"], "lb a0, 0(sp)")
        self.assertIsNone(self.cpu.paso().etapas["EX"])
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.metricas.stalls, 1)
        self.assertEqual(self.cpu.metricas.adelantamientos, 2)
        self.assertEqual(self.cpu.regs.leer(11), 1)

    def test_branch_usa_el_dato_adelantado_y_descarta_el_store(self):
        self.cpu.cargar(ensamblar("addi t0, x0, 1\nbne t0, x0, destino\nsw t0, 0(sp)\n"
                                 "addi a0, x0, 1\ndestino: addi a0, x0, 9\n"))
        riesgo = self.cpu.ejecutar_hasta(lambda ciclo: "riesgo_control" in ciclo.eventos)
        self.assertIn("adelantamiento", riesgo.eventos)
        self.assertIn("flush", riesgo.eventos)
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.regs.leer(10), 9)
        self.assertEqual(self.cpu.memoria.leer(self.cpu.regs.leer(2), 4), 0)
        self.assertEqual(self.cpu.metricas.stalls, 0)

    def test_ordenamiento_godbolt_coincide_con_uniciclo(self):
        ejemplos = Path(__file__).resolve().parent.parent / "ejemplos"
        for optimizacion in ("O0", "O1"):
            with self.subTest(optimizacion=optimizacion):
                programa = ensamblar((ejemplos / f"ordenar_enteros_godbolt_{optimizacion}.s").read_text())
                referencia = Uniciclo()
                for cpu in (referencia, self.cpu):
                    cpu.cargar(programa)
                    cpu.ejecutar_hasta(limite_ciclos=10_000)
                self.assertEqual(self.cpu.regs.enteros, referencia.regs.enteros)
                self.assertEqual(self.cpu.memoria.datos, referencia.memoria.datos)
                self.assertEqual(self.cpu.metricas.instrucciones, referencia.metricas.instrucciones)
                self.assertGreater(self.cpu.metricas.adelantamientos, 0)
