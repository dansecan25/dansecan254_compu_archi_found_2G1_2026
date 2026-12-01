import unittest

from simulador.isa import semantica
from simulador.isa.instruccion import Instruccion
from utils.bits import sin_signo

MENOS_UNO = 0xFFFFFFFF
MINIMO = 0x80000000


def calcular(mnemonico: str, a: int, b: int = 0, imm: int = 0) -> int:
    return semantica.calcular(Instruccion(mnemonico, mnemonico, "alu", imm=imm), sin_signo(a), sin_signo(b))


class PruebasRV32I(unittest.TestCase):
    def test_desbordamiento_de_32_bits(self):
        self.assertEqual(calcular("add", 0x7FFFFFFF, 1), MINIMO)
        self.assertEqual(calcular("addi", 0, imm=-5), sin_signo(-5))

    def test_comparaciones_con_y_sin_signo(self):
        self.assertEqual(calcular("slt", -1, 0), 1)
        self.assertEqual(calcular("sltu", -1, 0), 0)
        self.assertEqual(calcular("sltiu", 5, imm=-1), 1)   # -1 se compara como 0xFFFFFFFF

    def test_desplazamientos(self):
        self.assertEqual(calcular("sra", MINIMO, 31), MENOS_UNO)
        self.assertEqual(calcular("srl", MINIMO, 31), 1)
        self.assertEqual(calcular("sll", 1, 33), 2)   # solo cuentan 5 bits
        self.assertEqual(calcular("srai", -8, imm=1), sin_signo(-4))

    def test_saltos(self):
        self.assertEqual(calcular("blt", -1, 0), 1)
        self.assertEqual(calcular("bltu", -1, 0), 0)
        self.assertEqual(calcular("bge", 3, 3), 1)

    def test_objetivo_de_jalr_limpia_bit_cero(self):
        ins = Instruccion("jalr", "jalr", "jump", imm=3)
        self.assertEqual(semantica.objetivo_salto(ins, 0x100), 0x102)


class PruebasRV32M(unittest.TestCase):
    def test_multiplicaciones_altas(self):
        self.assertEqual(calcular("mulh", -1, -1), 0)
        self.assertEqual(calcular("mulhu", -1, -1), 0xFFFFFFFE)
        self.assertEqual(calcular("mulhsu", -1, -1), MENOS_UNO)

    def test_division_trunca_hacia_cero(self):
        self.assertEqual(calcular("div", -7, 2), sin_signo(-3))
        self.assertEqual(calcular("rem", -7, 2), sin_signo(-1))

    def test_division_por_cero(self):
        self.assertEqual(calcular("div", 5, 0), MENOS_UNO)
        self.assertEqual(calcular("divu", 5, 0), MENOS_UNO)
        self.assertEqual(calcular("rem", -5, 0), sin_signo(-5))
        self.assertEqual(calcular("remu", 5, 0), 5)

    def test_desbordamiento_de_division(self):
        self.assertEqual(calcular("div", MINIMO, -1), MINIMO)
        self.assertEqual(calcular("rem", MINIMO, -1), 0)


if __name__ == "__main__":
    unittest.main()
