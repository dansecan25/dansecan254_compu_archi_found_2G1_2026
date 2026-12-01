import unittest
from unittest.mock import patch

from constants.isa import INSTRUCCIONES
from constants.latencias import LATENCIAS_PS, MUL_DIV
from constants.procesadores import (
    ALU, BANCO_REGISTROS, CONTROL, EX, EXTENSOR_SIGNO, FASES_POR_CLASE, IF, MEM, MEMORIA_DATOS,
    MEMORIA_INSTRUCCIONES, MUX_ALU, MUX_PC, MUX_WB, PC, REGISTRO_INSTRUCCION, REGISTRO_SALIDA_ALU,
    SUMADOR_PC, SUMADOR_SALTO,
)
from constants.procesadores import MUL_DIV as BLOQUE_MUL_DIV
from simulador.nucleo.ruta_datos import transiciones_fsm, unidades_de_clase, unidades_de_fase_multiciclo
from simulador.nucleo.temporizacion import (
    ciclos_de_fase, ciclos_por_instruccion, latencia_ruta, periodo_multiciclo, periodo_uniciclo,
)

_BUSQUEDA = {PC, MEMORIA_INSTRUCCIONES, SUMADOR_PC, CONTROL, BANCO_REGISTROS}


class PruebasFases(unittest.TestCase):
    def test_toda_clase_de_la_isa_tiene_fases(self):
        for mnemonico, definicion in INSTRUCCIONES.items():
            with self.subTest(mnemonico=mnemonico):
                self.assertIn(definicion.clase, FASES_POR_CLASE)

    def test_unidades_uniciclo_derivadas_de_las_fases(self):
        """Mismos bloques que la tabla escrita a mano en la versión anterior del uniciclo."""
        esperado = {
            "alu":    _BUSQUEDA | {EXTENSOR_SIGNO, MUX_ALU, ALU, MUX_WB},
            "mul":    _BUSQUEDA | {BLOQUE_MUL_DIV, MUX_WB},
            "div":    _BUSQUEDA | {BLOQUE_MUL_DIV, MUX_WB},
            "load":   _BUSQUEDA | {EXTENSOR_SIGNO, MUX_ALU, ALU, MEMORIA_DATOS, MUX_WB},
            "store":  _BUSQUEDA | {EXTENSOR_SIGNO, MUX_ALU, ALU, MEMORIA_DATOS},
            "branch": _BUSQUEDA | {EXTENSOR_SIGNO, ALU, SUMADOR_SALTO, MUX_PC},
            "jump":   _BUSQUEDA | {EXTENSOR_SIGNO, ALU, SUMADOR_SALTO, MUX_PC, MUX_WB},
            "system": _BUSQUEDA,
        }
        for clase, unidades in esperado.items():
            with self.subTest(clase=clase):
                self.assertEqual(unidades_de_clase(clase), unidades)

    def test_unidades_multiciclo_incluyen_registro_interno(self):
        self.assertIn(REGISTRO_INSTRUCCION, unidades_de_fase_multiciclo("alu", IF))
        self.assertIn(REGISTRO_SALIDA_ALU, unidades_de_fase_multiciclo("load", EX))
        self.assertNotIn(MEMORIA_DATOS, unidades_de_fase_multiciclo("load", EX))
        self.assertIn(MEMORIA_DATOS, unidades_de_fase_multiciclo("load", MEM))


class PruebasFSM(unittest.TestCase):
    def test_cada_clase_recorre_sus_fases_y_vuelve_a_if(self):
        aristas = transiciones_fsm()
        for clase, fases in FASES_POR_CLASE.items():
            for arista in zip(fases, fases[1:] + (IF,)):
                self.assertIn(clase, aristas[arista])

    def test_vueltas_a_if(self):
        aristas = transiciones_fsm()
        self.assertEqual(aristas[("ID", "IF")], ("system",))
        self.assertEqual(aristas[("EX", "IF")], ("branch",))
        self.assertEqual(aristas[("MEM", "IF")], ("store",))
        self.assertEqual(set(aristas[("WB", "IF")]),
                         {"alu", "mul", "div", "load", "jump", "fpu", "amo", "csr"})


class PruebasTemporizacion(unittest.TestCase):
    def test_rutas_de_patterson_hennessy(self):
        """Sección 4.6: tipo R 600 ps, lw 800, sw 700, beq 500."""
        self.assertEqual(
            {clase: latencia_ruta(clase) for clase in ("alu", "load", "store", "branch")},
            {"alu": 600, "load": 800, "store": 700, "branch": 500},
        )
        self.assertEqual(periodo_uniciclo(), 800)

    def test_periodo_multiciclo_es_la_fase_mas_lenta(self):
        self.assertEqual(periodo_multiciclo(), 200)

    def test_ciclos_por_instruccion(self):
        esperado = {"alu": 4, "mul": 4, "div": 4, "load": 5, "store": 4, "branch": 3, "jump": 4, "system": 2}
        self.assertEqual({clase: ciclos_por_instruccion(clase) for clase in esperado}, esperado)

    def test_unidad_larga_ocupa_varios_ciclos_sin_alargar_el_reloj(self):
        with patch.dict(LATENCIAS_PS, {MUL_DIV: 700}):
            self.assertEqual(periodo_multiciclo(), 200)
            self.assertEqual(ciclos_de_fase("mul", EX), 4)
            self.assertEqual(ciclos_por_instruccion("mul"), 7)
            self.assertEqual(ciclos_de_fase("load", MEM), 1)
            # En uniciclo, en cambio, la unidad lenta alarga el reloj de TODAS las instrucciones.
            self.assertEqual(periodo_uniciclo(), 1100)


if __name__ == "__main__":
    unittest.main()
