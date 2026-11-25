import unittest

from simulador.isa import semantica
from simulador.isa.instruccion import Instruccion


class PruebasSemantica(unittest.TestCase):
    def test_registro_y_calculo(self):
        @semantica.semantica("prueba.suma")
        def _suma(ins, a, b, c):
            return a + b + ins.imm

        ins = Instruccion("prueba.suma", "prueba.suma", "alu", imm=1)
        self.assertEqual(semantica.calcular(ins, 2, 3), 6)
        self.assertIn("prueba.suma", semantica.soportadas())

    def test_sin_semantica(self):
        with self.assertRaises(NotImplementedError):
            semantica.calcular(Instruccion("inexistente", "inexistente", "alu"))

    def test_duplicado(self):
        semantica.semantica("prueba.dup")(lambda ins, a, b, c: 0)
        with self.assertRaises(ValueError):
            semantica.semantica("prueba.dup")(lambda ins, a, b, c: 0)


if __name__ == "__main__":
    unittest.main()
