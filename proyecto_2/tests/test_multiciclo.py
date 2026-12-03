import unittest
from pathlib import Path
from unittest.mock import patch

from constants.latencias import LATENCIAS_PS, MULTIPLICADOR
from constants.procesadores import (
    EX,
    ID,
    IF,
    MEM,
    MEMORIA_DATOS,
    REGISTRO_A,
    REGISTRO_DATO_MEMORIA,
    REGISTRO_INSTRUCCION,
    REGISTRO_SALIDA_ALU,
    WB,
)
from simulador.isa.ensamblador import ensamblar
from simulador.nucleo.memoria import ErrorMemoria
from simulador.nucleo.temporizacion import ciclos_por_instruccion, periodo_multiciclo
from simulador.procesadores.multiciclo import Multiciclo
from simulador.procesadores.uniciclo import Uniciclo
from utils.bits import con_signo

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"


def cargar(fuente: str) -> Multiciclo:
    cpu = Multiciclo()
    cpu.cargar(ensamblar(fuente))
    return cpu


def pasos(cpu: Multiciclo, n: int) -> list:
    return [cpu.paso() for _ in range(n)]


def fase_de(instantanea) -> str:
    (fase,) = instantanea.etapas
    return fase


class PruebasEquivalenciaConUniciclo(unittest.TestCase):
    """Mismo programa, mismo resultado; solo cambian ciclos y tiempo."""

    def comparar(self, archivo: str):
        programa = ensamblar((EJEMPLOS / archivo).read_text())
        uni, multi = Uniciclo(), Multiciclo()
        uni.cargar(programa)
        multi.cargar(programa)

        clases = []
        while not uni.terminado:
            clases.append(uni._instruccion_en(uni.pc).clase)
            uni.paso()
        multi.ejecutar_hasta()

        self.assertEqual(con_signo(multi.regs.leer(10)), -7)
        self.assertEqual(multi.regs.enteros, uni.regs.enteros)
        self.assertEqual(multi.memoria.datos, uni.memoria.datos)   # datos y pila
        self.assertEqual(multi.metricas.instrucciones, uni.metricas.instrucciones)
        self.assertEqual(multi.metricas.ciclos, sum(map(ciclos_por_instruccion, clases)))
        self.assertEqual(multi.metricas.tiempo_ps, multi.metricas.ciclos * periodo_multiciclo())
        self.assertTrue(3 <= multi.metricas.cpi <= 5)

    def test_O0(self):
        self.comparar("ordenar_enteros_godbolt_O0.s")

    def test_O1(self):
        self.comparar("ordenar_enteros_godbolt_O1.s")


class PruebasMaquinaDeEstados(unittest.TestCase):
    def test_lw_recorre_las_cinco_fases(self):
        cpu = cargar("la a0, v\nlw a1, 4(a0)\nret\nv:\n .word 3, 9\n")
        pasos(cpu, 8)   # lui + addi de 'la'
        direccion = cpu.regs.leer(10)
        fetch, decode, execute, memory, writeback = pasos(cpu, 5)

        self.assertEqual([fase_de(i) for i in (fetch, decode, execute, memory, writeback)],
                         [IF, ID, EX, MEM, WB])
        self.assertEqual(fetch.etapas[IF], "lw a1, 4(a0)")
        self.assertEqual(fetch.registros_internos[REGISTRO_INSTRUCCION],
                         cpu.programa.instrucciones[8].codificacion)
        self.assertEqual(fetch.pc, 12)   # PC + 4 en IF
        self.assertEqual(decode.registros_internos[REGISTRO_A], direccion)
        self.assertEqual(execute.registros_internos[REGISTRO_SALIDA_ALU], direccion + 4)
        self.assertEqual(memory.registros_internos[REGISTRO_DATO_MEMORIA], 9)
        self.assertIn(MEMORIA_DATOS, memory.unidades_activas)
        self.assertEqual(memory.registros[11], 0)   # rd no cambia antes de WB
        self.assertEqual(writeback.registros[11], 9)

    def test_salto_tomado_cambia_el_pc_en_ex(self):
        cpu = cargar("beq x0, x0, fin\nli a0, 1\nfin:\nli a1, 2\n")
        fetch, decode, execute = pasos(cpu, 3)
        self.assertEqual((fetch.pc, decode.pc, execute.pc), (4, 4, 8))
        cpu.ejecutar_hasta()
        self.assertEqual((cpu.regs.leer(10), cpu.regs.leer(11)), (0, 2))
        self.assertEqual(cpu.metricas.ciclos, 3 + 4)

    def test_llamada_y_retorno(self):
        cpu = cargar("doble:\nadd a0, a0, a0\nret\nmain:\naddi sp, sp, -16\nsw ra, 12(sp)\n"
                     "li a0, 21\ncall doble\nlw ra, 12(sp)\naddi sp, sp, 16\nret\n")
        cpu.ejecutar_hasta()
        self.assertEqual(cpu.regs.leer(10), 42)
        self.assertTrue(cpu.terminado)

    def test_ecall_termina_tras_id(self):
        cpu = cargar("li a0, 1\necall\nli a0, 2\n")
        cpu.ejecutar_hasta()
        self.assertEqual(cpu.regs.leer(10), 1)
        self.assertEqual(cpu.metricas.ciclos, 4 + 2)

    def test_salto_fuera_del_programa(self):
        cpu = cargar("li t0, 0x400\njr t0\n")
        with self.assertRaises(RuntimeError):
            cpu.ejecutar_hasta()

    def test_cargar_reinicia_la_maquina_de_estados(self):
        programa = ensamblar("li a0, 5\nli a1, 6\n")
        cpu = Multiciclo()
        cpu.cargar(programa)
        pasos(cpu, 2)
        cpu.cargar(programa)
        self.assertEqual(cpu.fase, IF)
        self.assertEqual(fase_de(cpu.paso()), IF)


class PruebasEstadoFSM(unittest.TestCase):
    def test_instantanea_trae_estado_y_clase(self):
        cpu = cargar("la a0, v\nsw a0, 0(a0)\nret\nv:\n .word 0\n")
        pasos(cpu, 8)
        estados = [i.fsm for i in pasos(cpu, 4)]
        self.assertEqual([e.fase for e in estados], [IF, ID, EX, MEM])
        self.assertEqual({e.clase for e in estados}, {"store"})
        self.assertEqual({(e.ciclo, e.ciclos) for e in estados}, {(1, 1)})

    def test_fase_que_falla_no_desfasa_la_maquina(self):
        cpu = cargar("li a0, -4\nlw a1, 0(a0)\n")
        pasos(cpu, 4 + 3)   # li completo + IF, ID, EX del lw
        for _ in range(2):  # MEM falla siempre igual: no avanza ni salta la fase
            with self.assertRaises(ErrorMemoria):
                cpu.paso()
            self.assertEqual(cpu.fase, MEM)


class PruebasUnidadesLargas(unittest.TestCase):
    def test_mul_ocupa_varios_ciclos_en_ex(self):
        with patch.dict(LATENCIAS_PS, {MULTIPLICADOR: 700}):
            cpu = cargar("li a0, 6\nli a1, 7\nmul a2, a0, a1\n")
            pasos(cpu, 8)
            fases = [fase_de(i) for i in pasos(cpu, 7)]
            self.assertEqual(fases, [IF, ID, EX, EX, EX, EX, WB])
            self.assertTrue(cpu.terminado)
        self.assertEqual(cpu.regs.leer(12), 42)
        self.assertEqual(cpu.metricas.ciclos, 4 + 4 + 7)
        self.assertEqual(cpu.periodo_ps, 200)   # el reloj no se alarga


if __name__ == "__main__":
    unittest.main()
