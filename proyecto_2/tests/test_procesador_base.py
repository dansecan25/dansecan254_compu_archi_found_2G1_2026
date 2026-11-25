import unittest

from simulador.isa.instruccion import Instruccion
from simulador.nucleo.programa import DIRECCION_FIN, Programa
from simulador.procesadores.base import Instantanea, Procesador


class ProcesadorDePrueba(Procesador):
    """Ejecuta una instrucción por ciclo sin semántica: solo avanza el PC."""
    nombre = "prueba"

    def _ciclo(self) -> Instantanea:
        ins = self.programa.instrucciones[self.pc]
        self.pc += ins.tamano
        self.metricas.instrucciones += 1
        self.terminado = self.pc not in self.programa.instrucciones
        return Instantanea(self.metricas.ciclos, 0, self.pc, self.regs.enteros.copy(),
                           self.regs.flotantes.copy(), {"EX": ins.texto}, frozenset(),
                           ("riesgo_control",) if ins.clase == "branch" else ())


def programa(*clases: str) -> Programa:
    instrucciones, pc = {}, 0
    for clase in clases:
        instrucciones[pc] = Instruccion("nop", clase, clase, pc=pc, tamano=2 if clase == "alu" else 4)
        pc += instrucciones[pc].tamano
    return Programa(instrucciones, b"", b"\x2a", base_datos=0x100, entrada=0)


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
        cpu.ejecutar_hasta()
        self.assertTrue(cpu.terminado)
        self.assertEqual((cpu.metricas.ciclos, cpu.metricas.instrucciones), (3, 3))
        self.assertEqual(cpu.metricas.cpi, 1.0)

    def test_ejecutar_hasta_evento(self):
        cpu = ProcesadorDePrueba()
        cpu.cargar(programa("alu", "branch", "alu"))
        ultima = cpu.ejecutar_hasta(lambda inst: "riesgo_control" in inst.eventos)
        self.assertFalse(cpu.terminado)
        self.assertEqual(ultima.etapas["EX"], "branch")

    def test_instruccion_con_clase_invalida(self):
        with self.assertRaises(ValueError):
            Instruccion("add", "add", "inventada")


if __name__ == "__main__":
    unittest.main()
