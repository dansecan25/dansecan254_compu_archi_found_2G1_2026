import unittest
from pathlib import Path

from constants.procesadores import ETAPAS, MEMORIA_DATOS
from simulador.isa.ensamblador import ensamblar
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.segmentado_stalls import SegmentadoStalls
from simulador.procesadores.uniciclo import Uniciclo


class PruebasSegmentadoStalls(unittest.TestCase):
    def setUp(self):
        self.cpu = SegmentadoStalls()

    def test_raw_detiene_if_e_id_sin_cambiar_el_programa(self):
        programa = ensamblar("addi t0, x0, 7\nadd t1, t0, t0\naddi t2, t1, 1\n")
        self.cpu.cargar(programa)

        riesgo = self.cpu.ejecutar_hasta(lambda ciclo: "riesgo_datos" in ciclo.eventos)
        burbuja = self.cpu.paso()
        self.assertEqual(set(riesgo.etapas), set(ETAPAS))
        for etapa in ("IF", "ID"):
            self.assertIsNotNone(riesgo.etapas[etapa])
            self.assertEqual(burbuja.etapas[etapa], riesgo.etapas[etapa])
        self.assertEqual(burbuja.pc, riesgo.pc)
        self.assertIsNone(burbuja.etapas["EX"])
        self.assertEqual(riesgo.registros[5], 0)
        self.assertIn("stall", riesgo.eventos)
        self.assertIn("unidad_riesgos", riesgo.unidades_activas)

        self.cpu.ejecutar_hasta()
        self.assertEqual((self.cpu.regs.leer(6), self.cpu.regs.leer(7)), (14, 15))
        self.assertEqual(self.cpu.metricas.stalls, 4)
        self.assertEqual(self.cpu.metricas.instrucciones, len(programa.instrucciones))
        self.assertEqual(self.cpu.metricas.ciclos, 11)
        self.assertEqual(self.cpu.metricas.tiempo_ps, 11 * self.cpu.periodo_ps)

    def test_load_use_espera_hasta_wb(self):
        self.cpu.cargar(ensamblar("lw a0, 0(sp)\naddi a1, a0, 3\n"))
        self.cpu.memoria.escribir(self.cpu.regs.leer(2), 12, 4)
        en_memoria = self.cpu.ejecutar_hasta(lambda ciclo: ciclo.etapas["MEM"] is not None)
        self.assertIn(MEMORIA_DATOS, en_memoria.unidades_activas)
        self.assertEqual(en_memoria.registros[10], 0)
        en_wb = self.cpu.paso()
        self.assertEqual(en_wb.etapas["WB"], en_memoria.etapas["MEM"])
        self.assertEqual(en_wb.registros[10], 12)
        self.assertIsNotNone(self.cpu.paso().etapas["EX"])
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.regs.leer(11), 15)
        self.assertEqual(self.cpu.metricas.stalls, 2)

    def test_salto_tomado_descarta_escrituras_del_camino_incorrecto(self):
        self.cpu.cargar(ensamblar("addi t0, x0, 1\nbeq t0, t0, destino\n"
                                 "sw t0, 0(sp)\naddi t1, x0, 1\n"
                                 "destino: addi t2, x0, 9\n"))
        riesgo = self.cpu.ejecutar_hasta(lambda ciclo: "riesgo_control" in ciclo.eventos)
        self.assertIn("flush", riesgo.eventos)
        self.assertIsNone(self.cpu.paso().etapas["ID"])
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.memoria.leer(self.cpu.regs.leer(2), 4), 0)
        self.assertEqual((self.cpu.regs.leer(7), self.cpu.regs.leer(6)), (9, 0))
        self.assertEqual((self.cpu.metricas.flushes, self.cpu.metricas.instrucciones), (1, 3))

    def test_x0_no_genera_riesgo_y_cargar_reinicia_el_pipeline(self):
        programa = ensamblar("addi x0, x0, 7\naddi a0, x0, 3\n")
        self.cpu.cargar(programa)
        self.cpu.paso()
        self.cpu.cargar(programa)
        self.cpu.ejecutar_hasta()
        self.assertEqual(self.cpu.regs.leer(0), 0)
        self.assertEqual(self.cpu.regs.leer(10), 3)
        self.assertEqual(self.cpu.metricas.stalls, 0)
        self.assertEqual(self.cpu.metricas.ciclos, 6)

    def test_ordenamiento_godbolt_coincide_con_uniciclo(self):
        ejemplos = Path(__file__).resolve().parent.parent / "ejemplos"
        for optimizacion in ("O0", "O1"):
            with self.subTest(optimizacion=optimizacion):
                fuente = (ejemplos / f"ordenar_enteros_godbolt_{optimizacion}.s").read_text()
                programa = ensamblar(fuente)
                referencia = Uniciclo()
                for cpu in (referencia, self.cpu):
                    cpu.cargar(programa)
                    cpu.ejecutar_hasta(limite_ciclos=10_000)
                self.assertEqual(self.cpu.regs.enteros, referencia.regs.enteros)
                self.assertEqual(self.cpu.memoria.datos, referencia.memoria.datos)
                self.assertEqual(self.cpu.metricas.instrucciones, referencia.metricas.instrucciones)
                self.assertGreater(self.cpu.metricas.stalls, 0)
                self.assertGreater(self.cpu.metricas.flushes, 0)


class PruebasSincronizacionSegmentados(unittest.TestCase):
    def test_fence_i_vuelve_a_buscar_el_texto_modificado(self):
        for reemplazo, esperado in (("addi a0, zero, 9", 9), ("c.li a0, 9\nc.addi a0, 1", 10)):
            imagen = ensamblar(reemplazo, comprimir=False).imagen_texto
            self.assertEqual(len(imagen), 4)
            binario = int.from_bytes(imagen, "little")
            programa = ensamblar(f"""
                la t0, cambiar
                li t1, {binario}
                sw t1, 0(t0)
                fence.i
            cambiar:
                addi a0, zero, 1
            """, comprimir=False)
            for modelo in (SegmentadoStalls, SegmentadoAdelantamiento):
                with self.subTest(modelo=modelo.nombre, reemplazo=reemplazo):
                    cpu = modelo()
                    cpu.cargar(programa)
                    sincronizacion = cpu.ejecutar_hasta(lambda ciclo: "flush" in ciclo.eventos)
                    self.assertEqual(sincronizacion.etapas["EX"], "fence.i")
                    self.assertEqual(sincronizacion.pc, programa.simbolos["cambiar"])
                    cpu.ejecutar_hasta()
                    self.assertEqual(cpu.regs.leer(10), esperado)
