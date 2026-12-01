import unittest

from constants.memoria import DIRECCION_FIN
from simulador.isa.instruccion import Instruccion
from simulador.nucleo.programa import Programa
from simulador.procesadores.base import Instantanea, Procesador


class ProcesadorDePrueba(Procesador):
    """Ejecuta una instrucción por ciclo sin semántica: solo avanza el PC."""
    nombre = "prueba"

    def _ciclo(self) -> Instantanea:
        ins = self._instruccion_en(self.pc)
        self.pc += ins.tamano
        self.metricas.instrucciones += 1
        self.terminado = self._es_fin(self.pc)
        return self._instantanea({"EX": ins.texto}, frozenset(),
                                 ("riesgo_control",) if ins.clase == "branch" else ())


def programa(*clases: str) -> Programa:
    instrucciones, pc = {}, 0
    for clase in clases:
        instrucciones[pc] = Instruccion("nop", clase, clase, pc=pc)
        pc += instrucciones[pc].tamano
    return Programa(instrucciones, bytes(pc), b"\x2a", base_datos=0x100, entrada=0)


class PruebasProcesadorBase(unittest.TestCase):
    def test_cargar_inicializa_pila_retorno_y_datos(self):
        cpu = ProcesadorDePrueba()
        cpu.cargar(programa("alu"))
        self.assertEqual(cpu.regs.leer(1), DIRECCION_FIN)
        self.assertEqual(cpu.regs.leer(2) % 16, 0)
        self.assertEqual(cpu.memoria.leer(0x100, 1), 0x2A)

    def test_ejecutar_todo(self):
        cpu = ProcesadorDePrueba()
        cpu.cargar(programa("alu", "alu", "store"))
        ultima = cpu.ejecutar_hasta()
        self.assertTrue(cpu.terminado)
        self.assertEqual((cpu.metricas.ciclos, cpu.metricas.instrucciones), (3, 3))
        self.assertEqual(cpu.metricas.cpi, 1.0)
        self.assertEqual(ultima.ciclo, 3)

    def test_ejecutar_hasta_evento(self):
        cpu = ProcesadorDePrueba()
        cpu.cargar(programa("alu", "branch", "alu"))
        ultima = cpu.ejecutar_hasta(lambda inst: "riesgo_control" in inst.eventos)
        self.assertFalse(cpu.terminado)
        self.assertEqual(ultima.etapas["EX"], "branch")

    def test_paso_despues_de_terminar(self):
        cpu = ProcesadorDePrueba()
        cpu.cargar(programa("alu"))
        cpu.paso()
        with self.assertRaises(RuntimeError):
            cpu.paso()

    def test_instruccion_con_clase_invalida(self):
        with self.assertRaises(ValueError):
            Instruccion("add", "add", "inventada")


if __name__ == "__main__":
    unittest.main()
