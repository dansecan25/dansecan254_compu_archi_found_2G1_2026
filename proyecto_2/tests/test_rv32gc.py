"""F, D, A, Zicsr y C de punta a punta: ensamblar, decodificar y ejecutar en los 4 procesadores."""

import struct
import unittest

from constants.isa import CSR_CYCLE, CSR_FFLAGS, DYN, RNE, RTZ
from constants.registros import BANCO_ENTERO, BANCO_FLOTANTE
from simulador.isa import biblioteca, punto_flotante as pf
from simulador.isa.ensamblador import ensamblar
from simulador.isa.errores import ErrorEnsamblador
from simulador.nucleo.memoria import ErrorMemoria
from simulador.procesadores import PROCESADORES
from utils.bits import campo, con_signo


def ejecutar_en_todos(fuente: str, comprimir: bool = False) -> dict:
    programa = ensamblar(fuente, comprimir)
    resultados = {}
    for nombre, clase in PROCESADORES.items():
        cpu = clase()
        cpu.cargar(programa)
        cpu.ejecutar_hasta()
        resultados[nombre] = cpu
    return resultados


def doble(bits: int) -> float:
    return struct.unpack("<d", bits.to_bytes(8, "little"))[0]


def instruccion(fuente: str, indice: int = 0, comprimir: bool = False):
    programa = ensamblar(fuente, comprimir)
    return list(programa.instrucciones.values())[indice]


class PruebasEnsambladoFlotante(unittest.TestCase):
    def test_modo_de_redondeo_opcional(self):
        self.assertEqual(instruccion("fcvt.w.d a0, fa0, rtz\n").rm, RTZ)
        self.assertEqual(instruccion("fadd.d fa0, fa1, fa2\n").rm, DYN)
        self.assertEqual(instruccion("fcvt.d.w fa0, a0\n").rm, RNE)   # exacta: clang usa rne

    def test_bancos_de_cada_operando(self):
        ins = instruccion("fsw fa5, 8(a0)\n")
        self.assertEqual(ins.fuentes, ((BANCO_ENTERO, 10), (BANCO_FLOTANTE, 15)))
        ins = instruccion("feq.d a0, fa0, fa1\n")
        self.assertEqual(ins.destino, (BANCO_ENTERO, 10))
        ins = instruccion("fmv.d fa0, ft0\n")   # pseudo: fsgnj.d fa0, ft0, ft0
        self.assertEqual((ins.mnemonico, ins.destino), ("fsgnj.d", (BANCO_FLOTANTE, 10)))

    def test_f0_si_es_un_registro(self):
        ins = instruccion("fadd.s f0, f0, f1\n")
        self.assertEqual(ins.destino, (BANCO_FLOTANTE, 0))
        self.assertIn((BANCO_FLOTANTE, 0), ins.fuentes)

    def test_banco_equivocado(self):
        with self.assertRaises(ErrorEnsamblador) as contexto:
            ensamblar("fadd.d a0, fa1, fa2\n")
        self.assertIn("flotante", contexto.exception.mensaje)

    def test_modo_de_redondeo_desconocido(self):
        with self.assertRaises(ErrorEnsamblador):
            ensamblar("fcvt.w.d a0, fa0, hacia_arriba\n")


class PruebasEnsambladoAtomicasYCsr(unittest.TestCase):
    def test_sufijos_aq_rl(self):
        ins = instruccion("amoadd.w.aqrl a0, a1, (a2)\n")
        self.assertEqual(ins.mnemonico, "amoadd.w")
        self.assertEqual(campo(ins.codificacion, 26, 25), 0b11)
        self.assertEqual(campo(instruccion("lr.w.aq a0, (a1)\n").codificacion, 26, 25), 0b10)

    def test_atomica_sin_desplazamiento(self):
        with self.assertRaises(ErrorEnsamblador):
            ensamblar("amoswap.w a0, a1, 4(a2)\n")

    def test_csr_por_nombre_o_numero(self):
        self.assertEqual(instruccion("csrr a0, cycle\n").imm, CSR_CYCLE)
        self.assertEqual(instruccion("csrrs a0, 0xc00, zero\n").imm, CSR_CYCLE)
        self.assertEqual(instruccion("frflags a0\n").imm, CSR_FFLAGS)
        ins = instruccion("fsflagsi 3\n")
        self.assertEqual((ins.mnemonico, ins.rs1, ins.fuentes), ("csrrwi", 3, ()))


class PruebasSimbolosDeClang(unittest.TestCase):
    def test_alias_y_set(self):
        programa = ensamblar("main:\nret\nbloque:\n.word 1, 2, 3\nb = bloque+8\n.set c, b-4\n")
        base = programa.simbolos["bloque"]
        self.assertEqual((programa.simbolos["b"], programa.simbolos["c"]), (base + 8, base + 4))

    def test_comm_reserva_en_cero(self):
        programa = ensamblar("main:\nret\n.comm .L_Merged,24,8\ncontador = .L_Merged+4\n")
        self.assertEqual(programa.simbolos[".L_Merged"] % 8, 0)
        self.assertEqual(programa.simbolos["contador"], programa.simbolos[".L_Merged"] + 4)

    def test_bloque_sin_definir_de_la_vista_filtrada(self):
        # GodBolt filtrado quita '.comm': el bloque se usa pero no existe.
        fuente = ("main:\nlui a0, %hi(.L_MergedGlobals)\naddi a0, a0, %lo(.L_MergedGlobals)\n"
                  "li a1, 9\nsw a1, 4(a0)\nret\ncontador = .L_MergedGlobals+4\n")
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                programa = cpu.programa
                self.assertEqual(cpu.memoria.leer(programa.simbolos["contador"], 4), 9)

    def test_sufijo_plt(self):
        programa = ensamblar("main:\ncall f@plt\nret\nf:\nret\n")
        self.assertEqual(len(programa.instrucciones), 3)


class PruebasBiblioteca(unittest.TestCase):
    def test_solo_se_agrega_lo_que_se_usa(self):
        programa = ensamblar("main:\ncall memset\nret\n")
        self.assertIn("memset", programa.simbolos)
        self.assertNotIn("memcpy", programa.simbolos)

    def test_dependencias(self):
        programa = ensamblar("main:\ncall __divdi3\nret\n")
        self.assertIn("__sim_udivmod64", programa.simbolos)

    def test_la_del_programa_tiene_prioridad(self):
        programa = ensamblar("main:\ncall memcpy\nret\nmemcpy:\nli a0, 5\nret\n")
        self.assertEqual(sum(1 for s in programa.simbolos if s == "memcpy"), 1)
        self.assertEqual(ejecutar_en_todos("main:\nmv s1, ra\ncall memcpy\nmv ra, s1\nret\n"
                                           "memcpy:\nli a0, 5\nret\n")["Uniciclo"].regs.leer(10), 5)

    def test_division_de_64_bits(self):
        fuente = ("main:\naddi sp, sp, -16\nsw ra, 12(sp)\n"
                  "li a0, -1000000\nli a1, -1\nli a2, 7\nli a3, 0\ncall __divdi3\n"
                  "mv s2, a0\nmv s3, a1\n"
                  "li a0, -1000000\nli a1, -1\nli a2, 7\nli a3, 0\ncall __moddi3\n"
                  "lw ra, 12(sp)\naddi sp, sp, 16\nret\n")
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                cociente = cpu.regs.leer(19) << 32 | cpu.regs.leer(18)
                self.assertEqual(con_signo(cociente, 64), -142857)         # C trunca hacia cero
                self.assertEqual(con_signo(cpu.regs.leer(10)), -1)          # -1000000 % 7

    def test_lista_publica(self):
        self.assertIn("memcpy", biblioteca.FUNCIONES)
        self.assertNotIn("__sim_udivmod64", biblioteca.FUNCIONES)


class PruebasEjecucionFlotante(unittest.TestCase):
    def test_programa_double_en_los_cuatro(self):
        fuente = ("main:\nli a0, 7\nfcvt.d.w fa0, a0\nli a1, 2\nfcvt.d.w fa1, a1\n"
                  "fdiv.d fa2, fa0, fa1\nfmul.d fa3, fa2, fa2\nfsqrt.d fa4, fa3\n"
                  "fcvt.s.d fa5, fa4\nflt.d a2, fa1, fa0\nfcvt.w.d a3, fa2, rtz\nret\n")
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                self.assertEqual(doble(cpu.regs.leer_f(12)), 3.5)
                self.assertEqual(doble(cpu.regs.leer_f(14)), 3.5)
                self.assertEqual(cpu.regs.leer_f(15) >> 32, 0xFFFFFFFF)   # simple con NaN-boxing
                self.assertEqual((cpu.regs.leer(12), cpu.regs.leer(13)), (1, 3))

    def test_frm_cambia_el_redondeo_dinamico(self):
        fuente = ("main:\nli a0, 1\nfcvt.d.w fa0, a0\nli a0, 3\nfcvt.d.w fa1, a0\n"
                  "fdiv.d fa2, fa0, fa1\nfsrmi 3\nfdiv.d fa3, fa0, fa1\nret\n")   # 3 = rup
        cpu = ejecutar_en_todos(fuente)["Uniciclo"]
        self.assertEqual(cpu.regs.leer_f(13) - cpu.regs.leer_f(12), 1)

    def test_fflags_se_acumulan_y_se_borran(self):
        fuente = ("main:\nli a0, 1\nfcvt.d.w fa0, a0\nfcvt.d.w fa1, zero\n"
                  "fdiv.d fa2, fa0, fa1\nfrflags s2\nfsflags zero\nfrflags s3\nret\n")
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                self.assertEqual((cpu.regs.leer(18), cpu.regs.leer(19)), (pf.DZ, 0))

    def test_cargas_y_guardas_flotantes(self):
        fuente = ("main:\nlui a0, %hi(v)\naddi a0, a0, %lo(v)\nflw ft0, 0(a0)\nfld ft1, 8(a0)\n"
                  "fcvt.d.s ft0, ft0\nfadd.d ft2, ft0, ft1\nfsd ft2, 16(a0)\nret\n"
                  "v:\n.word 0x3fc00000\n.word 0\n.quad 0x4004000000000000\n.quad 0\n")
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                direccion = cpu.programa.simbolos["v"] + 16
                self.assertEqual(doble(cpu.memoria.leer(direccion, 8)), 4.0)   # 1.5 + 2.5


class PruebasEjecucionAtomicaYCsr(unittest.TestCase):
    PREPARAR = "main:\nlui a0, %hi(v)\naddi a0, a0, %lo(v)\n"
    DATOS = "ret\nv:\n.word 10\n"

    def test_amo_devuelve_el_valor_anterior(self):
        fuente = self.PREPARAR + "li a1, 5\namoadd.w s2, a1, (a0)\namomax.w s3, a1, (a0)\nlw s4, 0(a0)\n" + self.DATOS
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                self.assertEqual([cpu.regs.leer(r) for r in (18, 19, 20)], [10, 15, 15])

    def test_lr_sc(self):
        fuente = (self.PREPARAR + "lr.w s2, (a0)\naddi s2, s2, 1\nsc.w s3, s2, (a0)\n"
                  "sc.w s4, s2, (a0)\nlw s5, 0(a0)\n" + self.DATOS)
        for nombre, cpu in ejecutar_en_todos(fuente).items():
            with self.subTest(procesador=nombre):
                # el primer sc escribe (0); el segundo ya no tiene reserva (1)
                self.assertEqual([cpu.regs.leer(r) for r in (19, 20, 21)], [0, 1, 11])

    def test_amo_desalineada(self):
        cpu = next(iter(PROCESADORES.values()))()
        cpu.cargar(ensamblar(self.PREPARAR + "amoadd.w a1, a1, (a0)\naddi a0, a0, 2\namoadd.w a1, a1, (a0)\n"
                             + self.DATOS))
        with self.assertRaises(ErrorMemoria):
            cpu.ejecutar_hasta()

    def test_contadores_son_de_cada_procesador(self):
        resultados = ejecutar_en_todos("main:\nnop\nnop\nnop\nrdcycle s2\nrdinstret s3\nret\n")
        uniciclo, multiciclo = resultados["Uniciclo"], resultados["Multiciclo"]
        # cycle cuenta el ciclo en curso; instret, las instrucciones ya completadas.
        self.assertEqual((uniciclo.regs.leer(18), uniciclo.regs.leer(19)), (4, 4))
        self.assertGreater(multiciclo.regs.leer(18), multiciclo.regs.leer(19))      # varios ciclos por instrucción

    def test_unimp_falla_al_ejecutarse(self):
        cpu = next(iter(PROCESADORES.values()))()
        cpu.cargar(ensamblar("main:\nunimp\n"))
        with self.assertRaises(ValueError):
            cpu.ejecutar_hasta()


class PruebasCompresion(unittest.TestCase):
    # a0 y a1 son registros "prima" (x8-x15): c.bnez solo los acepta.
    FUENTE = ("main:\nli a0, 0\nli a1, 10\nciclo:\nadd a0, a0, a1\naddi a1, a1, -1\nbnez a1, ciclo\n"
              "addi sp, sp, -16\nsw a0, 12(sp)\nlw a2, 12(sp)\naddi sp, sp, 16\nret\n")

    def test_tamanos_y_pc_mas_dos(self):
        programa = ensamblar(self.FUENTE, comprimir=True)
        tamanos = [ins.tamano for ins in programa.instrucciones.values()]
        self.assertEqual(set(tamanos), {2})
        self.assertEqual(programa.fin_texto, 2 * len(tamanos))

    def test_mismo_resultado_comprimido_o_no(self):
        normal = ejecutar_en_todos(self.FUENTE)
        comprimido = ejecutar_en_todos(self.FUENTE, comprimir=True)
        for nombre in PROCESADORES:
            with self.subTest(procesador=nombre):
                self.assertEqual(comprimido[nombre].regs.enteros, normal[nombre].regs.enteros)
                self.assertEqual(comprimido[nombre].metricas.instrucciones, normal[nombre].metricas.instrucciones)

    def test_salto_lejano_no_se_comprime(self):
        # c.beqz alcanza +-256 bytes: con 200 instrucciones en medio queda en 32 bits.
        fuente = "main:\nbeqz a0, fin\n" + "add a1, a1, a2\n" * 200 + "fin:\nret\n"
        programa = ensamblar(fuente, comprimir=True)
        self.assertEqual(programa.instrucciones[0].tamano, 4)
        self.assertEqual(programa.instrucciones[4].tamano, 2)

    def test_relocalizaciones_no_se_comprimen(self):
        programa = ensamblar("main:\nlui a0, %hi(v)\nli a1, 1\nret\nv:\n.word 0\n", comprimir=True)
        self.assertEqual([i.tamano for i in programa.instrucciones.values()], [4, 2, 2])

    def test_mnemonico_c_explicito(self):
        programa = ensamblar("c.li a0, 5\nc.addi a0, -1\nc.mv a1, a0\n")
        self.assertEqual([i.tamano for i in programa.instrucciones.values()], [2, 2, 2])
        with self.assertRaises(ErrorEnsamblador) as contexto:
            ensamblar("c.li a0, 100\n")   # 6 bits con signo
        self.assertIn("comprimida", contexto.exception.mensaje)


if __name__ == "__main__":
    unittest.main()
