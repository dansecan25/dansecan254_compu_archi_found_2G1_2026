"""Semántica de RV32F y RV32D (tarea Y3).

F y D tienen las mismas instrucciones y solo cambia el formato (sufijo .s o
.d), así que se registran juntas con el formato como parámetro. Los cálculos
están en punto_flotante.py; aquí se decide qué operación hace cada
mnemónico y se empaqueta el resultado (NaN-boxing si es precisión simple).

Los valores llegan como bits: a, b, c de rs1, rs2, rs3 (64 bits si son
registros f, 32 si son x). rm ya viene resuelto (estático o el del CSR frm).
"""

from simulador.isa import punto_flotante as pf
from simulador.isa.semantica import semantica, semantica_fp
from utils.bits import MASCARA_32

FORMATOS = {"s": pf.SIMPLE, "d": pf.DOBLE}
OTRO = {"s": "d", "d": "s"}


def _a_registro_f(f: pf.Formato):
    """Envuelve una operación que da (bits, banderas) para escribirla en un registro f."""
    def envolver(operacion):
        def ejecutar(ins, a, b, c, rm):
            bits, banderas = operacion(ins, a, b, c, rm)
            return pf.empacar(bits, f), banderas
        return ejecutar
    return envolver


def _registrar(sufijo: str) -> None:
    f = FORMATOS[sufijo]
    al_registro = _a_registro_f(f)

    semantica_fp(f"fadd.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.sumar(a, b, f, rm)))
    semantica_fp(f"fsub.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.sumar(a, b, f, rm, restar=True)))
    semantica_fp(f"fmul.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.multiplicar(a, b, f, rm)))
    semantica_fp(f"fdiv.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.dividir(a, b, f, rm)))
    semantica_fp(f"fsqrt.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.raiz(a, f, rm)))

    # fmadd: a*b+c, fmsub: a*b-c, fnmsub: -(a*b)+c, fnmadd: -(a*b)-c
    for nombre, negar_producto, negar_sumando in (("fmadd", False, False), ("fmsub", False, True),
                                                  ("fnmsub", True, False), ("fnmadd", True, True)):
        semantica_fp(f"{nombre}.{sufijo}")(al_registro(
            lambda ins, a, b, c, rm, np=negar_producto, ns=negar_sumando:
                pf.fusionar(a, b, c, f, rm, np, ns)))

    for modo in ("j", "jn", "jx"):
        semantica(f"fsgn{modo}.{sufijo}")(
            lambda ins, a, b, c, m=modo: pf.empacar(pf.inyectar_signo(a, b, f, m), f))

    semantica_fp(f"fmin.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.minimo_maximo(a, b, f, False)))
    semantica_fp(f"fmax.{sufijo}")(al_registro(lambda ins, a, b, c, rm: pf.minimo_maximo(a, b, f, True)))

    for operacion in ("eq", "lt", "le"):
        semantica_fp(f"f{operacion}.{sufijo}")(lambda ins, a, b, c, rm, o=operacion: pf.comparar(a, b, f, o))
    semantica(f"fclass.{sufijo}")(lambda ins, a, b, c: pf.clasificar(a, f))

    semantica_fp(f"fcvt.w.{sufijo}")(lambda ins, a, b, c, rm: pf.a_entero(a, f, rm, con_signo=True))
    semantica_fp(f"fcvt.wu.{sufijo}")(lambda ins, a, b, c, rm: pf.a_entero(a, f, rm, con_signo=False))
    semantica_fp(f"fcvt.{sufijo}.w")(al_registro(lambda ins, a, b, c, rm: pf.de_entero(a, f, rm, True)))
    semantica_fp(f"fcvt.{sufijo}.wu")(al_registro(lambda ins, a, b, c, rm: pf.de_entero(a, f, rm, False)))
    origen = FORMATOS[OTRO[sufijo]]
    semantica_fp(f"fcvt.{sufijo}.{OTRO[sufijo]}")(al_registro(
        lambda ins, a, b, c, rm: pf.convertir(a, origen, f, rm)))


for _sufijo in FORMATOS:
    _registrar(_sufijo)

# Cargas y almacenamientos: la ALU calcula la dirección; el NaN-boxing de flw
# lo hace el procesador al escribir el dato leído (procesadores/base.py).
semantica("flw", "fld", "fsw", "fsd")(lambda ins, a, b, c: (a + ins.imm) & MASCARA_32)

# Copian bits sin interpretarlos: no hay redondeo ni banderas.
semantica("fmv.x.w")(lambda ins, a, b, c: a & MASCARA_32)
semantica("fmv.w.x")(lambda ins, a, b, c: pf.empacar(a & MASCARA_32, pf.SIMPLE))
