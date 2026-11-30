import unittest

from simulador.isa.ensamblador import ensamblar
from simulador.isa.errores import ErrorEnsamblador


def mnemonicos(programa) -> list[str]:
    return [ins.mnemonico for _, ins in sorted(programa.instrucciones.items())]


class PruebasEnsamblador(unittest.TestCase):
    def test_pseudoinstrucciones(self):
        p = ensamblar("nop\nmv a0, a1\nnot a0, a0\nneg a0, a0\nseqz a0, a0\nj fin\nfin:\nret\n")
        self.assertEqual(mnemonicos(p), ["addi", "addi", "xori", "sub", "sltiu", "jal", "jalr"])

    def test_li_grande_ocupa_dos_instrucciones_y_mueve_etiquetas(self):
        p = ensamblar("li a0, 0x12345678\netiqueta:\nret\n")
        self.assertEqual(mnemonicos(p), ["lui", "addi", "jalr"])
        self.assertEqual(p.simbolos["etiqueta"], 8)

    def test_li_con_parte_baja_cero_usa_solo_lui(self):
        self.assertEqual(mnemonicos(ensamblar("li a0, 0x1000\n")), ["lui"])

    def test_texto_de_expansion_conserva_la_original(self):
        p = ensamblar("li a0, 0x12345678\n")
        self.assertIn("li a0, 0x12345678", p.instrucciones[0].texto)

    def test_hi_lo_con_desplazamiento(self):
        p = ensamblar("lui a0, %hi(v+8)\naddi a0, a0, %lo(v+8)\nret\nv:\n .word 1, 2, 3\n")
        destino = p.simbolos["v"] + 8
        self.assertEqual(p.instrucciones[0].imm + p.instrucciones[4].imm, destino)

    def test_datos_despues_del_texto_alineados(self):
        p = ensamblar("ret\nv:\n .word 7\n")
        self.assertEqual(p.base_datos % 16, 0)
        self.assertGreaterEqual(p.base_datos, len(p.imagen_texto))
        self.assertEqual(p.simbolos["v"], p.base_datos)

    def test_reubicacion_de_datos_con_direccion_de_texto(self):
        p = ensamblar("main:\nret\n.section .rodata\ntabla:\n .word main\n")
        self.assertEqual(int.from_bytes(p.imagen_datos[:4], "little"), p.simbolos["main"])

    def test_entrada_en_main_aunque_no_sea_la_primera(self):
        p = ensamblar("f:\nret\nmain:\ncall f\nret\n")
        self.assertEqual(p.entrada, 4)

    def test_entrada_sin_main(self):
        self.assertEqual(ensamblar("nop\n").entrada, 0)

    def test_pcrel(self):
        p = ensamblar("nop\n.Lpcrel_hi0:\nauipc a0, %pcrel_hi(v)\naddi a0, a0, %pcrel_lo(.Lpcrel_hi0)\nret\nv:\n .word 1\n")
        auipc, addi = p.instrucciones[4], p.instrucciones[8]
        self.assertEqual(auipc.pc + auipc.imm + addi.imm, p.simbolos["v"])


class PruebasErrores(unittest.TestCase):
    def assertErrorEnLinea(self, fuente: str, linea: int, fragmento: str):
        with self.assertRaises(ErrorEnsamblador) as contexto:
            ensamblar(fuente)
        self.assertEqual(contexto.exception.numero_linea, linea)
        self.assertIn(fragmento, contexto.exception.mensaje)

    def test_simbolo_no_definido(self):
        self.assertErrorEnLinea("nop\ncall funcion_inexistente\n", 2, "funcion_inexistente")

    def test_instruccion_no_soportada(self):
        self.assertErrorEnLinea("nop\nnop\nvadd.vv v1, v2, v3\n", 3, "vadd.vv")   # vectorial: no es RV32GC

    def test_codigo_c_sin_compilar_avisa_que_hay_que_compilarlo(self):
        self.assertErrorEnLinea("int datos[2] = {1, 2};\nint main(void) { return 0; }\n", 1, "godbolt")

    def test_cantidad_de_operandos(self):
        self.assertErrorEnLinea("add a0, a1\n", 1, "3")

    def test_registro_flotante_en_instruccion_entera(self):
        self.assertErrorEnLinea("add a0, fa1, a2\n", 1, "fa1")

    def test_inmediato_fuera_de_rango(self):
        self.assertErrorEnLinea("addi a0, a0, 5000\n", 1, "5000")

    def test_programa_vacio(self):
        with self.assertRaises(ErrorEnsamblador):
            ensamblar("# solo un comentario\n")


if __name__ == "__main__":
    unittest.main()
