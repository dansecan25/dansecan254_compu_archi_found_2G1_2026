import struct
import unittest
from pathlib import Path

from simulador.isa.errores import ErrorEnsamblador
from simulador.isa.preprocesador import preprocesar

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"


def palabra(datos: bytearray, desplazamiento: int) -> int:
    return int.from_bytes(datos[desplazamiento:desplazamiento + 4], "little")


class PruebasGodbolt(unittest.TestCase):
    """Ambas vistas de GodBolt del mismo programa deben dar el mismo resultado."""

    @classmethod
    def setUpClass(cls):
        cls.filtrado = preprocesar((EJEMPLOS / "ordenar_promedio_godbolt_filtrado.s").read_text())
        cls.completo = preprocesar((EJEMPLOS / "ordenar_promedio_godbolt_completo.s").read_text())

    def test_vistas_equivalentes(self):
        f, c = self.filtrado, self.completo
        self.assertEqual([i.texto for i in f.instrucciones], [i.texto for i in c.instrucciones])
        self.assertEqual(bytes(f.datos), bytes(c.datos))
        self.assertEqual(f.etiquetas_datos, c.etiquetas_datos)
        for etiqueta in ("suma", "ordenar", "main", ".LBB0_1", ".LBB1_10"):
            self.assertEqual(f.etiquetas_texto[etiqueta], c.etiquetas_texto[etiqueta])

    def test_etiquetas_de_datos(self):
        datos = self.filtrado.etiquetas_datos
        self.assertEqual(set(datos), {".LCPI2_0", "datos", "escala", "promedio"})
        self.assertEqual(datos["datos"] % 4, 0)
        self.assertEqual(datos["promedio"] % 8, 0)

    def test_valores_de_datos(self):
        p = self.filtrado
        base = p.etiquetas_datos["datos"]
        self.assertEqual([palabra(p.datos, base + 4 * i) for i in range(8)], [5, 3, 8, 1, 9, 2, 7, 4])
        escala = palabra(p.datos, p.etiquetas_datos["escala"])
        self.assertEqual(struct.unpack("<f", escala.to_bytes(4, "little"))[0], 1.5)
        cte = p.etiquetas_datos[".LCPI2_0"]
        self.assertEqual(struct.unpack("<d", bytes(p.datos[cte:cte + 8]))[0], 0.125)

    def test_operandos(self):
        main = self.filtrado.instrucciones[self.filtrado.etiquetas_texto["main"]]
        self.assertEqual((main.mnemonico, main.operandos), ("addi", ["sp", "sp", "-32"]))
        fld = next(i for i in self.filtrado.instrucciones if i.mnemonico == "fld")
        self.assertEqual(fld.operandos, ["fa4", "%lo(.LCPI2_0)(a0)"])
        ret = next(i for i in self.filtrado.instrucciones if i.mnemonico == "ret")
        self.assertEqual(ret.operandos, [])

    def test_no_se_cuelan_directivas_ni_debug(self):
        for ins in self.completo.instrucciones:
            self.assertFalse(ins.mnemonico.startswith("."), ins.texto)


class PruebasDirectivas(unittest.TestCase):
    def test_cadena_y_comentarios(self):
        p = preprocesar('msg: .asciz "a#b\\n"  # comentario\n  nop # otro\n')
        self.assertEqual(bytes(p.datos), b"a#b\n\x00")
        self.assertEqual(p.instrucciones[0].texto, "nop")

    def test_reubicacion_de_simbolo(self):
        p = preprocesar(".section .rodata\ntabla:\n .word .LBB0_3\n .word .LBB0_4\n")
        self.assertEqual([(r.desplazamiento, r.simbolo) for r in p.reubicaciones],
                         [(0, ".LBB0_3"), (4, ".LBB0_4")])

    def test_expresion_no_soportada(self):
        with self.assertRaises(ErrorEnsamblador):
            preprocesar(".data\nx: .word a-b\n")

    def test_alineacion_de_texto_no_afecta_datos(self):
        p = preprocesar(".data\nx: .byte 1\n.text\n.p2align 2\nf:\n ret\n")
        self.assertEqual(bytes(p.datos), b"\x01")


if __name__ == "__main__":
    unittest.main()
