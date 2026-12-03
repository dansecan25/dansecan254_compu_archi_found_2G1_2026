"""Los ejemplos de riesgos (especificación punto 7, tarea Y9) muestran lo que dicen sus comentarios."""

import struct
import unittest
from pathlib import Path

from simulador.isa.ensamblador import ensamblar
from simulador.procesadores import PROCESADORES
from simulador.procesadores.segmentado_adelantamiento import SegmentadoAdelantamiento
from simulador.procesadores.segmentado_stalls import SegmentadoStalls

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"


def ejecutar(archivo: str) -> dict:
    programa = ensamblar((EJEMPLOS / archivo).read_text())
    resultado = {}
    for nombre, clase in PROCESADORES.items():
        cpu = clase()
        cpu.cargar(programa)
        cpu.ejecutar_hasta()
        resultado[nombre] = cpu
    return resultado


class PruebasEjemplosDeRiesgos(unittest.TestCase):
    def comparar(self, archivo: str, stalls: tuple[int, int], flushes: int, adelantamientos: int) -> dict:
        cpus = ejecutar(archivo)
        uniciclo = cpus["Uniciclo"]
        for nombre, cpu in cpus.items():
            with self.subTest(procesador=nombre):
                self.assertEqual(cpu.regs.enteros, uniciclo.regs.enteros)
                self.assertEqual(cpu.memoria.datos, uniciclo.memoria.datos)
        con_stalls, con_adelantamiento = cpus[SegmentadoStalls.nombre], cpus[SegmentadoAdelantamiento.nombre]
        self.assertEqual((con_stalls.metricas.stalls, con_adelantamiento.metricas.stalls), stalls)
        self.assertEqual((con_stalls.metricas.flushes, con_adelantamiento.metricas.flushes), (flushes, flushes))
        self.assertEqual(con_adelantamiento.metricas.adelantamientos, adelantamientos)
        self.assertLess(con_adelantamiento.metricas.ciclos, con_stalls.metricas.ciclos)
        return cpus

    def test_datos_se_resuelve_en_uno_y_en_el_otro_no(self):
        cpus = self.comparar("riesgos_datos.s", stalls=(10, 0), flushes=0, adelantamientos=7)
        self.assertEqual(cpus["Uniciclo"].regs.leer(11), 31)

    def test_carga_uso(self):
        cpus = self.comparar("riesgos_carga_uso.s", stalls=(12, 1), flushes=0, adelantamientos=7)
        cpu = cpus["Uniciclo"]
        base = cpu.programa.simbolos["datos"]
        self.assertEqual((cpu.memoria.leer(base, 4), cpu.memoria.leer(base + 4, 4)), (42, 42))

    def test_control_cuesta_lo_mismo_en_ambos(self):
        cpus = self.comparar("riesgos_control.s", stalls=(15, 0), flushes=6, adelantamientos=10)
        self.assertEqual(cpus["Uniciclo"].regs.leer(10), 30)   # (5+4+3+2+1) * 2

    def test_flotantes_distingue_bancos(self):
        cpus = self.comparar("riesgos_flotantes.s", stalls=(21, 10), flushes=0, adelantamientos=7)   # 9 de la FPU
        cpu = cpus[SegmentadoAdelantamiento.nombre]
        resultado = cpu.memoria.leer(cpu.programa.simbolos["valores"] + 16, 8)
        self.assertEqual(struct.unpack("<d", resultado.to_bytes(8, "little"))[0], 8.25)

    def test_instantanea_dice_la_clase_de_cada_etapa(self):
        cpu = SegmentadoAdelantamiento()
        cpu.cargar(ensamblar((EJEMPLOS / "riesgos_carga_uso.s").read_text()))
        vistas = [cpu.paso() for _ in range(5)]
        self.assertTrue(all(set(i.clases) == set(i.etapas) for i in vistas))
        ultima = vistas[-1]
        for etapa, texto in ultima.etapas.items():
            self.assertEqual(texto is None, ultima.clases[etapa] is None)


if __name__ == "__main__":
    unittest.main()
