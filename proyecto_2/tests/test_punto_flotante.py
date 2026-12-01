import struct
import unittest

from constants.isa import RDN, RMM, RNE, RTZ, RUP
from simulador.isa import punto_flotante as pf

INF_D = 0x7FF0000000000000
MENOS_CERO_D = 0x8000000000000000


def doble(x: float) -> int:
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def simple(x: float) -> int:
    """Bits de un float de 32 bits tal como queda en un registro f (NaN-boxing)."""
    return struct.unpack("<I", struct.pack("<f", x))[0] | pf.CAJA_NAN


def bits_simple(x: float) -> int:
    return struct.unpack("<I", struct.pack("<f", x))[0]


class PruebasRedondeo(unittest.TestCase):
    def test_un_tercio_en_los_cinco_modos(self):
        # 1/3 = 0x3FD5555555555555 truncado; el siguiente es ...56.
        abajo, arriba = 0x3FD5555555555555, 0x3FD5555555555556
        esperado = {RNE: abajo, RTZ: abajo, RDN: abajo, RUP: arriba, RMM: abajo}
        for rm, bits in esperado.items():
            with self.subTest(rm=rm):
                self.assertEqual(pf.dividir(doble(1.0), doble(3.0), pf.DOBLE, rm), (bits, pf.NX))

    def test_negativo_redondea_hacia_el_lado_correcto(self):
        resultado, _ = pf.dividir(doble(-1.0), doble(3.0), pf.DOBLE, RDN)
        self.assertEqual(resultado, 0xBFD5555555555556)   # más negativo
        resultado, _ = pf.dividir(doble(-1.0), doble(3.0), pf.DOBLE, RUP)
        self.assertEqual(resultado, 0xBFD5555555555555)   # hacia cero

    def test_desborde_segun_el_modo(self):
        maximo = doble(1.7976931348623157e308)
        self.assertEqual(pf.sumar(maximo, maximo, pf.DOBLE, RNE), (INF_D, pf.OF | pf.NX))
        self.assertEqual(pf.sumar(maximo, maximo, pf.DOBLE, RTZ), (maximo, pf.OF | pf.NX))

    def test_subnormal_y_subdesborde(self):
        minimo = doble(5e-324)
        self.assertEqual(pf.dividir(minimo, doble(2.0), pf.DOBLE, RNE), (0, pf.UF | pf.NX))   # empate al par: 0
        self.assertEqual(pf.dividir(minimo, doble(2.0), pf.DOBLE, RUP), (1, pf.UF | pf.NX))
        self.assertEqual(pf.multiplicar(minimo, doble(3.0), pf.DOBLE, RNE), (3, 0))           # exacto

    def test_precision_simple_redondea_a_24_bits(self):
        bits, banderas = pf.sumar(simple(16777216.0), simple(1.0), pf.SIMPLE, RNE)
        self.assertEqual((bits, banderas), (bits_simple(16777216.0), pf.NX))   # 2^24 + 1 no cabe


class PruebasCasosEspeciales(unittest.TestCase):
    def test_operaciones_invalidas_dan_nan_canonico(self):
        nan = pf.DOBLE.nan_canonico
        self.assertEqual(pf.sumar(INF_D, INF_D | (1 << 63), pf.DOBLE, RNE), (nan, pf.NV))   # inf - inf
        self.assertEqual(pf.multiplicar(0, INF_D, pf.DOBLE, RNE), (nan, pf.NV))             # 0 * inf
        self.assertEqual(pf.dividir(0, 0, pf.DOBLE, RNE), (nan, pf.NV))
        self.assertEqual(pf.raiz(doble(-4.0), pf.DOBLE, RNE), (nan, pf.NV))

    def test_division_por_cero(self):
        self.assertEqual(pf.dividir(doble(-2.0), 0, pf.DOBLE, RNE), (INF_D | (1 << 63), pf.DZ))

    def test_signo_del_cero(self):
        self.assertEqual(pf.sumar(doble(1.0), doble(-1.0), pf.DOBLE, RNE)[0], 0)
        self.assertEqual(pf.sumar(doble(1.0), doble(-1.0), pf.DOBLE, RDN)[0], MENOS_CERO_D)
        self.assertEqual(pf.raiz(MENOS_CERO_D, pf.DOBLE, RNE), (MENOS_CERO_D, 0))

    def test_simple_mal_empacado_se_lee_como_nan(self):
        sin_caja = bits_simple(1.0)                     # 32 bits altos en 0
        self.assertEqual(pf.clasificar(sin_caja, pf.SIMPLE), 1 << 9)   # NaN silencioso
        self.assertEqual(pf.clasificar(simple(1.0), pf.SIMPLE), 1 << 6)

    def test_raiz_exacta_e_inexacta(self):
        self.assertEqual(pf.raiz(doble(2.25), pf.DOBLE, RNE), (doble(1.5), 0))
        self.assertEqual(pf.raiz(doble(2.0), pf.DOBLE, RNE), (doble(2.0 ** 0.5), pf.NX))


class PruebasFusionadas(unittest.TestCase):
    def test_fmadd_redondea_una_sola_vez(self):
        # 0.1 * 10 - 1: con dos redondeos da 0; fusionada conserva el error de representar 0.1.
        bits, _ = pf.fusionar(doble(0.1), doble(10.0), doble(1.0), pf.DOBLE, RNE, negar_sumando=True)
        self.assertEqual(bits, doble(5.551115123125783e-17))

    def test_variantes_de_signo(self):
        a, b, c = doble(2.0), doble(3.0), doble(1.0)
        casos = {(False, False): 7.0, (False, True): 5.0, (True, False): -5.0, (True, True): -7.0}
        for (negar_producto, negar_sumando), esperado in casos.items():
            with self.subTest(negar_producto=negar_producto, negar_sumando=negar_sumando):
                bits, _ = pf.fusionar(a, b, c, pf.DOBLE, RNE, negar_producto, negar_sumando)
                self.assertEqual(bits, doble(esperado))

    def test_cero_por_infinito_es_invalido_aunque_c_sea_nan(self):
        self.assertEqual(pf.fusionar(0, INF_D, pf.DOBLE.nan_canonico, pf.DOBLE, RNE),
                         (pf.DOBLE.nan_canonico, pf.NV))


class PruebasComparacionesYSigno(unittest.TestCase):
    def test_feq_es_silenciosa_y_flt_no(self):
        nan = pf.DOBLE.nan_canonico
        self.assertEqual(pf.comparar(nan, doble(1.0), pf.DOBLE, "eq"), (0, 0))
        self.assertEqual(pf.comparar(nan, doble(1.0), pf.DOBLE, "lt"), (0, pf.NV))
        self.assertEqual(pf.comparar(0, MENOS_CERO_D, pf.DOBLE, "eq"), (1, 0))   # +0 == -0
        self.assertEqual(pf.comparar(doble(-1.0), INF_D, pf.DOBLE, "le"), (1, 0))

    def test_min_max_con_ceros_y_nan(self):
        self.assertEqual(pf.minimo_maximo(0, MENOS_CERO_D, pf.DOBLE, maximo=False)[0], MENOS_CERO_D)
        self.assertEqual(pf.minimo_maximo(0, MENOS_CERO_D, pf.DOBLE, maximo=True)[0], 0)
        self.assertEqual(pf.minimo_maximo(pf.DOBLE.nan_canonico, doble(3.0), pf.DOBLE, False), (doble(3.0), 0))

    def test_inyectar_signo(self):
        self.assertEqual(pf.inyectar_signo(doble(2.0), doble(-1.0), pf.DOBLE, "j"), doble(-2.0))
        self.assertEqual(pf.inyectar_signo(doble(-2.0), doble(-1.0), pf.DOBLE, "jn"), doble(2.0))
        self.assertEqual(pf.inyectar_signo(doble(-2.0), doble(-1.0), pf.DOBLE, "jx"), doble(2.0))


class PruebasConversiones(unittest.TestCase):
    def test_a_entero_con_los_cinco_modos(self):
        casos = {2.5: (2, 2, 2, 3, 3), -2.5: (-2, -2, -3, -2, -3), -0.7: (-1, 0, -1, 0, -1)}
        for valor, esperados in casos.items():
            for rm, esperado in zip((RNE, RTZ, RDN, RUP, RMM), esperados):
                with self.subTest(valor=valor, rm=rm):
                    resultado, banderas = pf.a_entero(doble(valor), pf.DOBLE, rm, con_signo=True)
                    self.assertEqual(resultado, esperado & 0xFFFFFFFF)
                    self.assertEqual(banderas, pf.NX)

    def test_saturacion(self):
        self.assertEqual(pf.a_entero(doble(1e10), pf.DOBLE, RTZ, True), (0x7FFFFFFF, pf.NV))
        self.assertEqual(pf.a_entero(doble(-1e10), pf.DOBLE, RTZ, True), (0x80000000, pf.NV))
        self.assertEqual(pf.a_entero(pf.DOBLE.nan_canonico, pf.DOBLE, RTZ, True), (0x7FFFFFFF, pf.NV))
        self.assertEqual(pf.a_entero(doble(-1.5), pf.DOBLE, RTZ, False), (0, pf.NV))
        self.assertEqual(pf.a_entero(doble(-0.5), pf.DOBLE, RTZ, False), (0, pf.NX))   # redondea a 0: válido

    def test_de_entero(self):
        self.assertEqual(pf.de_entero(0xFFFFFFFF, pf.DOBLE, RNE, con_signo=True), (doble(-1.0), 0))
        self.assertEqual(pf.de_entero(0xFFFFFFFF, pf.DOBLE, RNE, con_signo=False), (doble(4294967295.0), 0))
        self.assertEqual(pf.de_entero(16777217, pf.SIMPLE, RNE, True), (bits_simple(16777216.0), pf.NX))

    def test_entre_precisiones(self):
        self.assertEqual(pf.convertir(simple(1.5), pf.SIMPLE, pf.DOBLE, RNE), (doble(1.5), 0))
        self.assertEqual(pf.convertir(doble(0.1), pf.DOBLE, pf.SIMPLE, RNE), (bits_simple(0.1), pf.NX))


class PruebasTexto(unittest.TestCase):
    def test_simple_y_doble(self):
        self.assertEqual(pf.texto_flotante(simple(1.5)), "1.5f")
        self.assertEqual(pf.texto_flotante(doble(-0.25)), "-0.25")


if __name__ == "__main__":
    unittest.main()
