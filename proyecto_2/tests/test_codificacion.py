import unittest
from pathlib import Path

from simulador.isa.codificacion import codificar
from simulador.isa.decodificador import decodificar
from simulador.isa.ensamblador import ensamblar

REFERENCIA = Path(__file__).resolve().parent / "datos" / "codificaciones_clang_rv32im.txt"


def pares_de_referencia() -> list[tuple[int, str]]:
    pares = []
    for linea in REFERENCIA.read_text().splitlines():
        if linea and not linea.startswith("#"):
            hexadecimal, texto = linea.split(None, 1)
            pares.append((int(hexadecimal, 16), texto))
    return pares


class PruebasContraClang(unittest.TestCase):
    """Cada instrucción debe codificarse igual que lo hace clang (objeto binario de GodBolt)."""

    def test_codificaciones_iguales_a_clang(self):
        pares = pares_de_referencia()
        self.assertGreater(len(pares), 90)
        for esperado, texto in pares:
            with self.subTest(texto=texto):
                programa = ensamblar(texto)
                palabra = int.from_bytes(programa.imagen_texto[:4], "little")
                self.assertEqual(f"{palabra:08x}", f"{esperado:08x}")


class PruebasFormatos(unittest.TestCase):
    """Formatos que la referencia de clang no cubre (saltos resueltos, fence, sistema)."""

    CASOS = {
        "bne a2, a1, -12": 0xFEB61AE3,   # resuelto por clang en el objeto binario
        "bne a0, a2, -12": 0xFEC51AE3,
        "beq a0, a1, 8": 0x00B50463,
        "jal ra, 8": 0x008000EF,
        "jal zero, -4": 0xFFDFF06F,
        "fence": 0x0FF0000F,
        "fence.i": 0x0000100F,
        "ecall": 0x00000073,
        "ebreak": 0x00100073,
        "sb a0, -1(sp)": 0xFEA10FA3,
        "lbu a0, 2047(a1)": 0x7FF5C503,
        "auipc a0, 1": 0x00001517,
    }

    def test_casos(self):
        for texto, esperado in self.CASOS.items():
            with self.subTest(texto=texto):
                palabra = int.from_bytes(ensamblar(texto).imagen_texto[:4], "little")
                self.assertEqual(f"{palabra:08x}", f"{esperado:08x}")

    def test_inmediato_fuera_de_rango(self):
        with self.assertRaises(ValueError):
            codificar("addi", rd=1, rs1=0, imm=2048)
        with self.assertRaises(ValueError):
            codificar("beq", imm=3)


class PruebasDecodificador(unittest.TestCase):
    def test_ida_y_vuelta(self):
        for esperado, texto in pares_de_referencia() + [(v, k) for k, v in PruebasFormatos.CASOS.items()]:
            with self.subTest(texto=texto):
                ins = decodificar(esperado, 0, texto)
                campos = dict(rd=ins.rd, rs1=ins.rs1, rs2=ins.rs2, imm=ins.imm)
                if ins.mnemonico in ("lui", "auipc"):
                    campos["imm"] >>= 12
                self.assertEqual(codificar(ins.mnemonico, **campos), esperado)

    def test_fuentes_y_destino_para_riesgos(self):
        ins = decodificar(0x00B50533, 0, "add a0, a0, a1")
        self.assertEqual(ins.fuentes, (("x", 10), ("x", 11)))
        self.assertEqual(ins.destino, ("x", 10))
        store = decodificar(0x00112E23, 0, "sw ra, 28(sp)")
        self.assertEqual((store.fuentes, store.destino), ((("x", 2), ("x", 1)), None))
        nop = decodificar(0x00000013, 0, "nop")
        self.assertEqual((nop.fuentes, nop.destino), ((), None))

    def test_inmediatos_con_signo(self):
        self.assertEqual(decodificar(0xFE010113, 0, "addi sp, sp, -32").imm, -32)
        self.assertEqual(decodificar(0xFEB61AE3, 0, "bne").imm, -12)
        self.assertEqual(decodificar(0xFFDFF06F, 0, "j").imm, -4)

    def test_instruccion_ilegal(self):
        with self.assertRaises(ValueError):
            decodificar(0xFFFFFFFF, 0, "")

    def test_comprimida_se_expande(self):
        ins = decodificar(0x0505, 0x10, "c.addi a0, 1")   # c.addi a0, 1
        self.assertEqual((ins.mnemonico, ins.rd, ins.rs1, ins.imm), ("addi", 10, 10, 1))
        self.assertEqual((ins.tamano, ins.codificacion), (2, 0x0505))   # IR guarda los 16 bits reales

    def test_comprimida_ilegal(self):
        with self.assertRaises(ValueError):
            decodificar(0x0000, 0, "")   # todo en cero está reservado como ilegal


if __name__ == "__main__":
    unittest.main()
