"""Aritmética IEEE 754 de precisión simple (F) y doble (D), como la exige RISC-V.

El float de Python es un double con redondeo al par más cercano: no tiene
precisión simple, ni los otros cuatro modos de redondeo, ni fmadd con un
solo redondeo, ni las banderas de excepción. Por eso cada operación se
calcula EXACTA con Fraction y se redondea una sola vez al formato y modo
pedidos, que es lo que define el estándar.

Los valores entran y salen como patrones de bits. Un float de precisión
simple en un registro f de 64 bits va con NaN-boxing (32 bits altos en 1);
si no lo está, se lee como el NaN canónico (manual de RISC-V, sección 13.2).
Cada operación devuelve (bits, banderas) con las banderas de fflags.
"""

import struct
from fractions import Fraction
from math import floor, isqrt
from typing import NamedTuple

from constants.isa import RDN, RMM, RNE, RTZ, RUP
from utils.bits import MASCARA_32, mascara

# Banderas de fflags (greencard: NV DZ OF UF NX).
NV, DZ, OF, UF, NX = 0b10000, 0b01000, 0b00100, 0b00010, 0b00001

CAJA_NAN = MASCARA_32 << 32   # 32 bits altos de un float simple guardado en un registro f

BITS_EXTRA_RAIZ = 4
DIGITOS_SIMPLE, DIGITOS_DOBLE = 7, 10   # cifras significativas al mostrar un registro f
SUFIJO_SIMPLE = "f"   # bits de más al calcular la raíz entera: decide el redondeo sin ambigüedad


class Formato(NamedTuple):
    bits_exponente: int
    bits_fraccion: int

    @property
    def ancho(self) -> int:
        return 1 + self.bits_exponente + self.bits_fraccion

    @property
    def sesgo(self) -> int:
        return (1 << (self.bits_exponente - 1)) - 1

    @property
    def exponente_maximo(self) -> int:
        return mascara(self.bits_exponente)

    @property
    def nan_canonico(self) -> int:
        return (self.exponente_maximo << self.bits_fraccion) | (1 << (self.bits_fraccion - 1))


SIMPLE = Formato(8, 23)
DOBLE = Formato(11, 52)


class Numero(NamedTuple):
    """Valor decodificado: signo y magnitud exacta, o un especial."""
    signo: int
    magnitud: Fraction       # 0 para cero e infinito
    infinito: bool = False
    nan: bool = False
    senalizador: bool = False   # sNaN: genera NV al usarse


# --- Bits <-> valor ---------------------------------------------------------

def desempacar(bits: int, f: Formato) -> Numero:
    if _mal_empacado(bits, f):
        return Numero(0, Fraction(0), nan=True)   # se lee como el NaN canónico (silencioso)
    bits &= mascara(f.ancho)
    signo = bits >> (f.ancho - 1)
    exponente = (bits >> f.bits_fraccion) & f.exponente_maximo
    fraccion = bits & mascara(f.bits_fraccion)
    if exponente == f.exponente_maximo:
        if fraccion == 0:
            return Numero(signo, Fraction(0), infinito=True)
        return Numero(signo, Fraction(0), nan=True, senalizador=not fraccion >> (f.bits_fraccion - 1))
    if exponente == 0:   # cero o subnormal
        return Numero(signo, Fraction(fraccion, 1 << (f.sesgo - 1 + f.bits_fraccion)))
    mantisa = (1 << f.bits_fraccion) | fraccion
    return Numero(signo, Fraction(mantisa) * Fraction(2) ** (exponente - f.sesgo - f.bits_fraccion))


def _mal_empacado(bits: int, f: Formato) -> bool:
    return f is SIMPLE and bits >> 32 != MASCARA_32


def empacar(bits: int, f: Formato) -> int:
    """Lo que se escribe en el registro f: NaN-boxing para precisión simple."""
    return bits | CAJA_NAN if f is SIMPLE else bits


def _infinito(signo: int, f: Formato) -> int:
    return (signo << (f.ancho - 1)) | (f.exponente_maximo << f.bits_fraccion)


def _mayor_finito(signo: int, f: Formato) -> int:
    return _infinito(signo, f) - 1


def _cero(signo: int, f: Formato) -> int:
    return signo << (f.ancho - 1)


def _redondear_entero(signo: int, valor: Fraction, rm: int) -> tuple[int, bool]:
    """Redondea una magnitud positiva a entero según rm. Devuelve (entero, inexacto)."""
    entero = floor(valor)
    resto = valor - entero
    if resto == 0:
        return entero, False
    medio = Fraction(1, 2)
    sube = {
        RNE: resto > medio or (resto == medio and entero % 2 == 1),
        RTZ: False,
        RDN: signo == 1,
        RUP: signo == 0,
        RMM: resto >= medio,
    }[rm]
    return entero + sube, True


def redondear(signo: int, valor: Fraction, f: Formato, rm: int) -> tuple[int, int]:
    """Bits del número de formato f más cercano (según rm) a (-1)^signo * valor, valor > 0."""
    exponente_minimo = 1 - f.sesgo
    # Exponente e tal que 2^e <= valor < 2^(e+1), sin bajar del mínimo (subnormales).
    e = valor.numerator.bit_length() - valor.denominator.bit_length()
    if Fraction(2) ** e > valor:
        e -= 1
    e = max(e, exponente_minimo)
    escalado = valor / Fraction(2) ** (e - f.bits_fraccion)   # mantisa con fracción
    mantisa, inexacto = _redondear_entero(signo, escalado, rm)
    if mantisa >> (f.bits_fraccion + 1):   # el redondeo llevó a la siguiente potencia de 2
        mantisa >>= 1
        e += 1

    banderas = NX if inexacto else 0
    if e > f.sesgo:
        hacia_infinito = rm in (RNE, RMM) or (rm == RUP and signo == 0) or (rm == RDN and signo == 1)
        return (_infinito(signo, f) if hacia_infinito else _mayor_finito(signo, f)), OF | NX
    if mantisa >> f.bits_fraccion == 0:   # subnormal (o cero por redondeo)
        if inexacto:
            banderas |= UF
        return (signo << (f.ancho - 1)) | mantisa, banderas
    exponente = e + f.sesgo
    return ((signo << (f.ancho - 1)) | (exponente << f.bits_fraccion)
            | (mantisa & mascara(f.bits_fraccion))), banderas


def _resultado(signo: int, valor: Fraction, f: Formato, rm: int, signo_cero: int | None = None):
    """Redondea un resultado exacto con signo; el cero lleva signo_cero (o signo)."""
    if valor == 0:
        return _cero(signo if signo_cero is None else signo_cero, f), 0
    return redondear(signo, valor, f, rm)


def _nan(f: Formato, *operandos: Numero, invalido: bool = False) -> tuple[int, int]:
    nv = invalido or any(o.senalizador for o in operandos)
    return f.nan_canonico, NV if nv else 0


def _valor(n: Numero) -> Fraction:
    return -n.magnitud if n.signo else n.magnitud


def texto_flotante(bits: int) -> str:
    """Valor de un registro f para la interfaz: simple (con NaN-boxing) o doble."""
    if bits >> 32 == MASCARA_32:
        valor = struct.unpack("<f", (bits & MASCARA_32).to_bytes(4, "little"))[0]
        return f"{valor:.{DIGITOS_SIMPLE}g}{SUFIJO_SIMPLE}"
    valor = struct.unpack("<d", bits.to_bytes(8, "little"))[0]
    return f"{valor:.{DIGITOS_DOBLE}g}"


# --- Operaciones aritméticas -------------------------------------------------

def sumar(a: int, b: int, f: Formato, rm: int, restar: bool = False) -> tuple[int, int]:
    x, y = desempacar(a, f), desempacar(b, f)
    if restar:
        y = y._replace(signo=y.signo ^ (not y.nan))
    if x.nan or y.nan:
        return _nan(f, x, y)
    if x.infinito or y.infinito:
        if x.infinito and y.infinito and x.signo != y.signo:
            return _nan(f, invalido=True)       # inf - inf
        return _infinito((x if x.infinito else y).signo, f), 0
    exacto = _valor(x) + _valor(y)
    # Cero exacto: mismo signo si ambos lo tienen; si no, +0 (o -0 redondeando hacia abajo).
    signo_cero = x.signo if x.signo == y.signo else int(rm == RDN)
    return _resultado(int(exacto < 0), abs(exacto), f, rm, signo_cero)


def multiplicar(a: int, b: int, f: Formato, rm: int) -> tuple[int, int]:
    x, y = desempacar(a, f), desempacar(b, f)
    signo = x.signo ^ y.signo
    if x.nan or y.nan:
        return _nan(f, x, y)
    if x.infinito or y.infinito:
        if (x.magnitud == 0 and not x.infinito) or (y.magnitud == 0 and not y.infinito):
            return _nan(f, invalido=True)       # 0 * inf
        return _infinito(signo, f), 0
    return _resultado(signo, x.magnitud * y.magnitud, f, rm)


def dividir(a: int, b: int, f: Formato, rm: int) -> tuple[int, int]:
    x, y = desempacar(a, f), desempacar(b, f)
    signo = x.signo ^ y.signo
    if x.nan or y.nan:
        return _nan(f, x, y)
    if x.infinito:
        return _nan(f, invalido=True) if y.infinito else (_infinito(signo, f), 0)
    if y.infinito:
        return _cero(signo, f), 0
    if y.magnitud == 0:
        if x.magnitud == 0:
            return _nan(f, invalido=True)       # 0 / 0
        return _infinito(signo, f), DZ
    return _resultado(signo, x.magnitud / y.magnitud, f, rm)


def raiz(a: int, f: Formato, rm: int) -> tuple[int, int]:
    x = desempacar(a, f)
    if x.nan:
        return _nan(f, x)
    if x.magnitud == 0 and not x.infinito:
        return _cero(x.signo, f), 0            # sqrt(-0) = -0
    if x.signo:
        return _nan(f, invalido=True)
    if x.infinito:
        return _infinito(0, f), 0
    # sqrt(x) = sqrt(x * 4^k) / 2^k con suficientes bits para decidir el redondeo:
    # si no es exacta, cualquier valor estrictamente entre r y r+1 redondea igual.
    k = f.bits_fraccion + BITS_EXTRA_RAIZ + max(0, x.magnitud.denominator.bit_length())
    escalado = x.magnitud * 4 ** k
    r = isqrt(floor(escalado))
    aproximada = Fraction(r) if r * r == escalado else Fraction(2 * r + 1, 2)
    return redondear(0, aproximada / 2 ** k, f, rm)


def fusionar(a: int, b: int, c: int, f: Formato, rm: int,
             negar_producto: bool = False, negar_sumando: bool = False) -> tuple[int, int]:
    """fmadd: (+-a*b) + (+-c) con un solo redondeo."""
    x, y, z = desempacar(a, f), desempacar(b, f), desempacar(c, f)
    producto_invalido = ((x.infinito and y.magnitud == 0 and not y.infinito and not y.nan)
                         or (y.infinito and x.magnitud == 0 and not x.infinito and not x.nan))
    if producto_invalido:
        return _nan(f, invalido=True)           # 0 * inf, aunque c sea NaN
    if x.nan or y.nan or z.nan:
        return _nan(f, x, y, z)
    signo_producto = x.signo ^ y.signo ^ negar_producto
    signo_sumando = z.signo ^ negar_sumando
    if x.infinito or y.infinito:
        if z.infinito and signo_producto != signo_sumando:
            return _nan(f, invalido=True)
        return _infinito(signo_producto, f), 0
    if z.infinito:
        return _infinito(signo_sumando, f), 0
    producto = x.magnitud * y.magnitud * (-1 if signo_producto else 1)
    exacto = producto + (-z.magnitud if signo_sumando else z.magnitud)
    signo_cero = signo_producto if signo_producto == signo_sumando else int(rm == RDN)
    return _resultado(int(exacto < 0), abs(exacto), f, rm, signo_cero)


# --- Comparaciones, signo y clasificación -----------------------------------

def _clave(n: Numero) -> tuple[int, Fraction]:
    """Ordena -inf < finitos < +inf (+0 y -0 quedan iguales)."""
    if n.infinito:
        return (-1 if n.signo else 1), Fraction(0)
    return 0, _valor(n)


def _menor(x: Numero, y: Numero) -> bool:
    return _clave(x) < _clave(y)


def comparar(a: int, b: int, f: Formato, operacion: str) -> tuple[int, int]:
    """feq (silenciosa: NV solo con sNaN), flt y fle (NV con cualquier NaN)."""
    x, y = desempacar(a, f), desempacar(b, f)
    if x.nan or y.nan:
        nv = operacion != "eq" or x.senalizador or y.senalizador
        return 0, NV if nv else 0
    iguales = not _menor(x, y) and not _menor(y, x)   # +0 == -0
    resultado = {"eq": iguales, "lt": _menor(x, y), "le": _menor(x, y) or iguales}[operacion]
    return int(resultado), 0


def minimo_maximo(a: int, b: int, f: Formato, maximo: bool) -> tuple[int, int]:
    x, y = desempacar(a, f), desempacar(b, f)
    banderas = NV if x.senalizador or y.senalizador else 0
    if x.nan and y.nan:
        return f.nan_canonico, banderas
    if x.nan or y.nan:
        return (b if x.nan else a) & mascara(f.ancho), banderas
    # -0 es menor que +0 en fmin/fmax.
    x_menor = _menor(x, y) or (x.magnitud == y.magnitud == 0 and x.signo > y.signo)
    elegido = (b if x_menor else a) if maximo else (a if x_menor else b)
    return elegido & mascara(f.ancho), banderas


def inyectar_signo(a: int, b: int, f: Formato, modo: str) -> int:
    """fsgnj (copia el signo de b), fsgnjn (el opuesto), fsgnjx (xor de signos)."""
    bits_a = f.nan_canonico if _mal_empacado(a, f) else a
    bits_b = f.nan_canonico if _mal_empacado(b, f) else b
    posicion = f.ancho - 1
    signo_a, signo_b = (bits_a >> posicion) & 1, (bits_b >> posicion) & 1
    signo = {"j": signo_b, "jn": signo_b ^ 1, "jx": signo_a ^ signo_b}[modo]
    return (bits_a & mascara(posicion)) | (signo << posicion)


def clasificar(a: int, f: Formato) -> int:
    """fclass: un bit encendido según la clase del valor (tabla de la greencard)."""
    x = desempacar(a, f)
    if x.nan:
        return 1 << (8 if x.senalizador else 9)
    if x.infinito:
        return 1 << (0 if x.signo else 7)
    if x.magnitud == 0:
        return 1 << (3 if x.signo else 4)
    subnormal = x.magnitud < Fraction(2) ** (1 - f.sesgo)
    if x.signo:
        return 1 << (2 if subnormal else 1)
    return 1 << (5 if subnormal else 6)


# --- Conversiones -----------------------------------------------------------

def a_entero(a: int, f: Formato, rm: int, con_signo: bool) -> tuple[int, int]:
    """fcvt.w / fcvt.wu: satura y marca NV fuera de rango (tabla 13.4 del manual)."""
    minimo, maximo = (-(1 << 31), (1 << 31) - 1) if con_signo else (0, MASCARA_32)
    x = desempacar(a, f)
    if x.nan:
        return maximo & MASCARA_32, NV
    if x.infinito:
        return (minimo if x.signo else maximo) & MASCARA_32, NV
    entero, inexacto = _redondear_entero(x.signo, x.magnitud, rm)
    entero = -entero if x.signo else entero
    if entero < minimo or entero > maximo:
        return (minimo if entero < minimo else maximo) & MASCARA_32, NV
    return entero & MASCARA_32, NX if inexacto else 0


def de_entero(valor: int, f: Formato, rm: int, con_signo: bool) -> tuple[int, int]:
    """fcvt.s.w / fcvt.d.w: el entero exacto, redondeado al formato."""
    if con_signo and valor >> 31:
        valor -= 1 << 32
    return _resultado(int(valor < 0), Fraction(abs(valor)), f, rm, 0)


def convertir(a: int, origen: Formato, destino: Formato, rm: int) -> tuple[int, int]:
    """fcvt.s.d / fcvt.d.s."""
    x = desempacar(a, origen)
    if x.nan:
        return _nan(destino, x)
    if x.infinito:
        return _infinito(x.signo, destino), 0
    return _resultado(x.signo, x.magnitud, destino, rm)
