"""Primera pasada del ensamblador: lee la salida de GodBolt (rv32gc clang).

Acepta las dos vistas de GodBolt:
  * filtrada (por defecto en la web): sin directivas de sección; las
    etiquetas de datos (p. ej. 'datos:' seguida de '.word') aparecen
    mezcladas con el código.
  * completa: con .text/.data/.section, .cfi_*, .loc y secciones .debug_*.

Una etiqueta pertenece al segmento de lo primero que emite después: si le
sigue una instrucción es de texto; si le sigue .word/.quad/... es de datos.
Con -O1 o más clang junta las globales en un bloque y las nombra con alias
('salida = .L_MergedGlobals+80'); el valor se calcula en la segunda pasada.
Las secciones que no son de texto ni de datos (.debug_*, .note.*, etc.) se
descartan completas.

Esta pasada no codifica instrucciones: solo las separa en mnemónico y
operandos. La segunda pasada (ensamblador.py) las codifica.
"""

import re
from dataclasses import dataclass, field

from constants.ensamblador import (
    DIRECTIVAS_ALIAS,
    DIRECTIVAS_ALINEACION,
    DIRECTIVAS_CADENA,
    DIRECTIVAS_CADENA_SIN_NULO,
    DIRECTIVAS_COMUN,
    DIRECTIVAS_RELLENO,
    DIRECTIVAS_SECCION,
    PREFIJO_TEXTO,
    PREFIJOS_DATOS,
    SECCION_DATOS,
    SECCION_IGNORADA,
    SECCION_TEXTO,
    TAMANO_DIRECTIVA,
)
from simulador.isa.errores import ErrorEnsamblador
from utils.bits import alinear, sin_signo

_ETIQUETA = re.compile(r"\s*([A-Za-z_.$][\w.$]*):")
_ASIGNACION = re.compile(r"([A-Za-z_.$][\w.$]*)\s*=\s*(.+)")
SIMBOLO = re.compile(r"[A-Za-z_.$][\w.$]*")
RELOCALIZACION = re.compile(r"%\w+")   # %hi, %lo, %pcrel_hi...: se quitan para ver el símbolo
ALINEACION_COMUN = 4


@dataclass
class LineaInstruccion:
    numero: int            # línea en el archivo fuente (para mensajes de error)
    mnemonico: str
    operandos: list[str]
    texto: str             # instrucción sin comentarios, para la interfaz


@dataclass
class Reubicacion:
    """Dato que contiene la dirección de un símbolo (p. ej. tablas de switch)."""
    desplazamiento: int    # dentro del segmento de datos
    tamano: int
    simbolo: str
    numero: int


@dataclass
class ProgramaFuente:
    instrucciones: list[LineaInstruccion] = field(default_factory=list)
    etiquetas_texto: dict[str, int] = field(default_factory=dict)   # -> índice en instrucciones
    datos: bytearray = field(default_factory=bytearray)
    etiquetas_datos: dict[str, int] = field(default_factory=dict)   # -> desplazamiento en datos
    reubicaciones: list[Reubicacion] = field(default_factory=list)
    alias: dict[str, tuple[str, int]] = field(default_factory=dict)   # nombre -> (expresión, línea)


def preprocesar(fuente: str) -> ProgramaFuente:
    programa = ProgramaFuente()
    pendientes: list[str] = []    # etiquetas que esperan saber su segmento
    seccion = None                # None = vista filtrada, sin directivas de sección

    for numero, linea in enumerate(fuente.splitlines(), start=1):
        linea = _quitar_comentario(linea).strip()

        primera_palabra = linea.split(None, 1)[0] if linea else ""
        if primera_palabra in DIRECTIVAS_SECCION:
            seccion = _clasificar_seccion(linea)
            pendientes.clear()
            continue

        if seccion == SECCION_IGNORADA:
            continue

        if (m := _ASIGNACION.fullmatch(linea)):
            programa.alias[m.group(1)] = (m.group(2).strip(), numero)
            continue

        while (m := _ETIQUETA.match(linea)):
            pendientes.append(m.group(1))
            linea = linea[m.end():].strip()

        if not linea:
            continue

        if linea.startswith("."):
            _directiva(programa, linea, pendientes, numero, seccion)
        else:
            _instruccion(programa, linea, pendientes, numero)

    # Etiquetas al final del texto (p. ej. .Lfunc_end2) apuntan tras la última instrucción.
    for etiqueta in pendientes:
        programa.etiquetas_texto[etiqueta] = len(programa.instrucciones)
    return programa


def separar_operandos(texto: str) -> list[str]:
    """Separa por comas que no estén dentro de una cadena entre comillas."""
    operandos, actual, en_cadena = [], [], False
    for i, caracter in enumerate(texto):
        if caracter == '"' and (i == 0 or texto[i - 1] != "\\"):
            en_cadena = not en_cadena
        if caracter == "," and not en_cadena:
            operandos.append("".join(actual).strip())
            actual = []
        else:
            actual.append(caracter)
    operandos.append("".join(actual).strip())
    return [o for o in operandos if o]


def _clasificar_seccion(linea: str) -> str:
    partes = linea.replace(",", " ").split()
    nombre = partes[1].strip('"') if partes[0] == ".section" and len(partes) > 1 else partes[0]
    if nombre.startswith(PREFIJO_TEXTO):
        return SECCION_TEXTO
    if nombre.startswith(PREFIJOS_DATOS):
        return SECCION_DATOS
    return SECCION_IGNORADA


def _instruccion(programa: ProgramaFuente, linea: str, pendientes: list[str], numero: int) -> None:
    for etiqueta in pendientes:
        programa.etiquetas_texto[etiqueta] = len(programa.instrucciones)
    pendientes.clear()

    partes = linea.split(None, 1)
    operandos = separar_operandos(partes[1]) if len(partes) > 1 else []
    programa.instrucciones.append(
        LineaInstruccion(numero, partes[0].lower(), operandos, " ".join(linea.split()))
    )


def _directiva(programa: ProgramaFuente, linea: str, pendientes: list[str], numero: int,
               seccion: str | None) -> None:
    partes = linea.split(None, 1)
    nombre = partes[0]
    argumentos = separar_operandos(partes[1]) if len(partes) > 1 else []

    if nombre in DIRECTIVAS_ALIAS and len(argumentos) == 2:
        programa.alias[argumentos[0]] = (argumentos[1], numero)
        return

    if nombre in DIRECTIVAS_COMUN:
        simbolo, tamano = argumentos[0], int(argumentos[1], 0)
        _rellenar_hasta(programa.datos, int(argumentos[2], 0) if len(argumentos) > 2 else ALINEACION_COMUN)
        programa.etiquetas_datos[simbolo] = len(programa.datos)
        programa.datos.extend(bytes(tamano))
        return

    if nombre in DIRECTIVAS_ALINEACION:
        # En texto no aplica: la segunda pasada decide el tamaño de cada instrucción.
        if seccion == SECCION_DATOS:
            exponente_o_bytes = int(argumentos[0], 0)
            _rellenar_hasta(programa.datos, exponente_o_bytes if nombre == ".balign" else 1 << exponente_o_bytes)
        return

    if nombre in TAMANO_DIRECTIVA:
        tamano = TAMANO_DIRECTIVA[nombre]
        if pendientes:
            _rellenar_hasta(programa.datos, tamano)  # la vista filtrada pierde los .p2align
        _asignar_datos(programa, pendientes)
        for argumento in argumentos:
            _emitir_valor(programa, argumento, tamano, numero)
        return

    if nombre in DIRECTIVAS_RELLENO:
        _asignar_datos(programa, pendientes)
        relleno = int(argumentos[1], 0) if len(argumentos) > 1 else 0
        programa.datos.extend(bytes([sin_signo(relleno, 8)]) * int(argumentos[0], 0))
        return

    if nombre in DIRECTIVAS_CADENA:
        _asignar_datos(programa, pendientes)
        for argumento in argumentos:
            programa.datos.extend(_decodificar_cadena(argumento, numero))
            if nombre not in DIRECTIVAS_CADENA_SIN_NULO:
                programa.datos.append(0)
        return

    # .globl, .type, .size, .file, .loc, .cfi_*, .attribute, .ident, .addrsig...:
    # no generan contenido.


def _asignar_datos(programa: ProgramaFuente, pendientes: list[str]) -> None:
    for etiqueta in pendientes:
        programa.etiquetas_datos[etiqueta] = len(programa.datos)
    pendientes.clear()


def _emitir_valor(programa: ProgramaFuente, argumento: str, tamano: int, numero: int) -> None:
    try:
        valor = int(argumento, 0)
    except ValueError:
        if not SIMBOLO.fullmatch(argumento):
            raise ErrorEnsamblador(numero, f"Expresión de datos no soportada: '{argumento}'") from None
        programa.reubicaciones.append(Reubicacion(len(programa.datos), tamano, argumento, numero))
        valor = 0
    programa.datos.extend(sin_signo(valor, 8 * tamano).to_bytes(tamano, "little"))


def _rellenar_hasta(datos: bytearray, alineacion: int) -> None:
    datos.extend(bytes(alinear(len(datos), alineacion) - len(datos)))


def _decodificar_cadena(argumento: str, numero: int) -> bytes:
    if len(argumento) < 2 or argumento[0] != '"' or argumento[-1] != '"':
        raise ErrorEnsamblador(numero, f"Cadena mal formada: {argumento}")
    # clang escapa todo lo que no es ASCII imprimible (\n, \303\251, ...).
    return argumento[1:-1].encode("latin-1").decode("unicode_escape").encode("latin-1")


def _quitar_comentario(linea: str) -> str:
    en_cadena = False
    for i, caracter in enumerate(linea):
        if caracter == '"' and (i == 0 or linea[i - 1] != "\\"):
            en_cadena = not en_cadena
        elif caracter == "#" and not en_cadena:
            return linea[:i]
    return linea
