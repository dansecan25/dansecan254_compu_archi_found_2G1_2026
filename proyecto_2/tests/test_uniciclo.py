import struct
import unittest
from pathlib import Path

from constants.memoria import DIRECCION_FIN
from constants.procesadores import ETAPAS, MEMORIA_DATOS
from simulador.isa.ensamblador import ensamblar
from simulador.nucleo.temporizacion import latencia_ruta, periodo_uniciclo
from simulador.procesadores.uniciclo import Uniciclo
from utils.bits import con_signo

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"


def ejecutar(fuente: str) -> Uniciclo:
    cpu = Uniciclo()
    cpu.cargar(ensamblar(fuente))
    cpu.ejecutar_hasta()
    return cpu


def registro(cpu: Uniciclo, indice: int) -> int:
    return con_signo(cpu.regs.leer(indice))


class PruebasProgramasGodbolt(unittest.TestCase):
    """ejemplos/ordenar_enteros.c: main devuelve 39*3/2 % 7 - 1*9 = -7 y deja el arreglo ordenado."""

    def verificar(self, archivo: str):
        fuente = (EJEMPLOS / archivo).read_text()
        programa = ensamblar(fuente)
        cpu = ejecutar(fuente)
        self.assertEqual(registro(cpu, 10), -7)
        base = programa.simbolos["datos"]
        arreglo = [cpu.memoria.leer(base + 4 * i, 4) for i in range(8)]
        self.assertEqual(arreglo, [1, 2, 3, 4, 5, 7, 8, 9])
        self.assertEqual(cpu.metricas.cpi, 1.0)
        self.assertEqual(cpu.metricas.tiempo_ps, cpu.metricas.ciclos * periodo_uniciclo())
        return programa

    def test_O0(self):
        programa = self.verificar("ordenar_enteros_godbolt_O0.s")
        self.assertGreater(len(programa.instrucciones), 64)   # el anterior solo admitía 64

    def test_O1(self):
        self.verificar("ordenar_enteros_godbolt_O1.s")

    def test_programa_con_flotantes(self):
        """ordenar_promedio.c: promedio = 39 / 8 * 1.5 en double; main devuelve 39*3/2 % 7 = 2."""
        for archivo in ("ordenar_promedio_godbolt_filtrado.s", "ordenar_promedio_godbolt_completo.s"):
            with self.subTest(archivo=archivo):
                programa = ensamblar((EJEMPLOS / archivo).read_text())
                cpu = Uniciclo()
                cpu.cargar(programa)
                cpu.ejecutar_hasta()
                self.assertEqual(registro(cpu, 10), 2)
                promedio = cpu.memoria.leer(programa.simbolos["promedio"], 8)
                self.assertEqual(struct.unpack("<d", promedio.to_bytes(8, "little"))[0], 7.3125)


class PruebasErroresDelProyectoAnterior(unittest.TestCase):
    def test_inmediato_negativo(self):
        self.assertEqual(registro(ejecutar("addi x1, x0, -5\n"), 1), -5)

    def test_nombres_abi_no_se_confunden_con_xN(self):
        # El anterior leía 'a0' como x0 y 't1' como x1 (segundo carácter del nombre).
        cpu = ejecutar("li a0, 7\nli t1, 3\n")
        self.assertEqual((cpu.regs.leer(10), cpu.regs.leer(6)), (7, 3))
        self.assertEqual((cpu.regs.leer(0), cpu.regs.leer(1)), (0, DIRECCION_FIN))

    def test_resultado_se_trunca_a_32_bits(self):
        cpu = ejecutar("li a0, 0x7fffffff\naddi a0, a0, 1\n")
        self.assertEqual(cpu.regs.leer(10), 0x80000000)

    def test_directivas_no_consumen_ciclos(self):
        cpu = ejecutar(".text\n.globl main\nmain:\n.cfi_startproc\nnop\n.loc 1 2 3\nnop\n")
        self.assertEqual(cpu.metricas.ciclos, 2)

    def test_memoria_por_bytes(self):
        cpu = ejecutar("la a0, v\nlw a1, 4(a0)\nlbu a2, 4(a0)\nlb a3, 8(a0)\nsh a3, 0(a0)\nlh a4, 0(a0)\n"
                       "ret\nv:\n .word 1, 0x1234, 0x80\n")
        self.assertEqual(cpu.regs.leer(11), 0x1234)
        self.assertEqual(cpu.regs.leer(12), 0x34)
        self.assertEqual(registro(cpu, 13), -128)
        self.assertEqual(registro(cpu, 14), -128)


class PruebasUniciclo(unittest.TestCase):
    def test_llamada_y_retorno(self):
        cpu = ejecutar("doble:\nadd a0, a0, a0\nret\nmain:\naddi sp, sp, -16\nsw ra, 12(sp)\n"
                       "li a0, 21\ncall doble\nlw ra, 12(sp)\naddi sp, sp, 16\nret\n")
        self.assertEqual(cpu.regs.leer(10), 42)
        self.assertTrue(cpu.terminado)

    def test_ecall_termina(self):
        cpu = ejecutar("li a0, 1\necall\nli a0, 2\n")
        self.assertEqual(cpu.regs.leer(10), 1)

    def test_salto_fuera_del_programa(self):
        cpu = Uniciclo()
        cpu.cargar(ensamblar("li t0, 0x400\njr t0\n"))
        with self.assertRaises(RuntimeError):
            cpu.ejecutar_hasta()

    def test_instantanea(self):
        cpu = Uniciclo()
        cpu.cargar(ensamblar("la a0, v\nlw a1, 0(a0)\nret\nv:\n .word 9\n"))
        cpu.paso()
        cpu.paso()
        inst = cpu.paso()
        self.assertEqual(inst.ciclo, 3)
        self.assertEqual(inst.tiempo_ps, 3 * periodo_uniciclo())
        self.assertEqual(set(inst.etapas), set(ETAPAS))
        self.assertEqual(inst.etapas["MEM"], "lw a1, 0(a0)")
        self.assertIn(MEMORIA_DATOS, inst.unidades_activas)
        self.assertEqual(inst.registros[11], 9)
        self.assertEqual(inst.pc, 12)

    def test_periodo_lo_fija_la_ruta_mas_lenta(self):
        self.assertEqual(latencia_ruta("load"), 800)   # Patterson & Hennessy, sección 4.6
        self.assertEqual(periodo_uniciclo(), latencia_ruta("div"))   # con RV32M manda el divisor


if __name__ == "__main__":
    unittest.main()
