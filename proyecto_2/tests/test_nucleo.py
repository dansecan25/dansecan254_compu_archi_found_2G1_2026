import unittest

from simulador.nucleo.memoria import ErrorMemoria, Memoria
from simulador.nucleo.registros import BancoRegistros, identificar_registro
from utils.bits import con_signo


class PruebasRegistros(unittest.TestCase):
    def test_nombres_abi_de_la_greencard(self):
        self.assertEqual(identificar_registro("zero"), ("x", 0))
        self.assertEqual(identificar_registro("sp"), ("x", 2))
        self.assertEqual(identificar_registro("fp"), ("x", 8))
        self.assertEqual(identificar_registro("s0"), ("x", 8))
        self.assertEqual(identificar_registro("a0"), ("x", 10))
        self.assertEqual(identificar_registro("t6"), ("x", 31))
        self.assertEqual(identificar_registro("fa5"), ("f", 15))
        self.assertEqual(identificar_registro("ft11"), ("f", 31))
        self.assertEqual(identificar_registro("X5"), ("x", 5))

    def test_registro_desconocido(self):
        with self.assertRaises(ValueError):
            identificar_registro("x32")

    def test_x0_siempre_cero(self):
        regs = BancoRegistros()
        regs.escribir(0, 123)
        self.assertEqual(regs.leer(0), 0)

    def test_escritura_se_trunca_a_32_bits(self):
        regs = BancoRegistros()
        regs.escribir(5, -1)
        self.assertEqual(regs.leer(5), 0xFFFFFFFF)
        self.assertEqual(con_signo(regs.leer(5)), -1)


class PruebasMemoria(unittest.TestCase):
    def test_little_endian(self):
        mem = Memoria(16)
        mem.escribir(0, 0x11223344, 4)
        self.assertEqual(mem.leer(0, 1), 0x44)
        self.assertEqual(mem.leer(3, 1), 0x11)
        self.assertEqual(mem.leer(0, 2), 0x3344)

    def test_lectura_con_signo(self):
        mem = Memoria(16)
        mem.escribir(4, 0x80, 1)
        self.assertEqual(mem.leer(4, 1), 0x80)
        self.assertEqual(mem.leer(4, 1, con_signo=True), -128)

    def test_ultima_direccion(self):
        mem = Memoria(64)
        mem.escribir(8, 1, 4)
        self.assertEqual(mem.ultima_direccion, 11)

    def test_fuera_de_rango(self):
        mem = Memoria(8)
        with self.assertRaises(ErrorMemoria):
            mem.leer(6, 4)


if __name__ == "__main__":
    unittest.main()
