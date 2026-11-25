"""Primera pasada del ensamblador: lee la salida de GodBolt (rv32gc clang).

Acepta las dos vistas de GodBolt:
  * filtrada (por defecto en la web): sin directivas de sección; las
    etiquetas de datos (p. ej. 'datos:' seguida de '.word') aparecen
    mezcladas con el código.
  * completa: con .text/.data/.section, .cfi_*, .loc y secciones .debug_*.

Una etiqueta pertenece al segmento de lo primero que emite después: si le
sigue una instrucción es de texto; si le sigue .word/.quad/... es de datos.
Las secciones que no son de texto ni de datos (.debug_*, .note.*, etc.) se
descartan completas.

Esta pasada no codifica instrucciones: solo las separa en mnemónico y
operandos. La codificación (greencard) la hace la segunda pasada.
"""

import re
from dataclasses import dataclass, field

_ETIQUETA = re.compile(r"\s*([A-Za-z_.$][\w.$]*):")
_SIMBOLO = re.compile(r"[A-Za-z_.$][\w.$]*")

TAMANO_DIRECTIVA = {
    ".byte": 1,
    ".half": 2, ".short": 2, ".2byte": 2,
    ".word": 4, ".long": 4, ".4byte": 4,
    ".quad": 8, ".dword": 8, ".8byte": 8,
}
_PREFIJOS_DATOS = (".data", ".sdata", ".rodata", ".srodata", ".bss", ".sbss")


class ErrorEnsamblador(Exception):
    def __init__(self, numero_linea: int, mensaje: str):
        super().__init__(f"Línea {numero_linea}: {mensaje}")
        self.numero_linea = numero_linea


@dataclass
class LineaInstruccion:
    numero: int            # línea en el archivo fuente (para mensajes de error)
    mnemonico: str
    operandos: list[str]
    texto: str             # instrucción sin comentarios, para la interfaz


@dataclass
class Reubicacion:
    """Palabra de datos que contiene la dirección de un símbolo (p. ej. tablas de switch)."""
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


def preprocesar(fuente: str) -> ProgramaFuente:
    programa = ProgramaFuente()
    pendientes: list[str] = []    # etiquetas que esperan saber su segmento
    seccion = None                # 'texto', 'datos', 'ignorar' o None (vista filtrada)

    for numero, linea in enumerate(fuente.splitlines(), start=1):
        linea = _quitar_comentario(linea).strip()

        if linea.startswith("."):
            nombre = linea.split(None, 1)[0]
            if nombre in (".text", ".data", ".bss", ".rodata", ".section"):
                seccion = _clasificar_seccion(linea)
                pendientes.clear()
                continue

        if seccion == "ignorar":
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


def _clasificar_seccion(linea: str) -> str:
    partes = linea.replace(",", " ").split()
    nombre = partes[1].strip('"') if partes[0] == ".section" and len(partes) > 1 else partes[0]
    if nombre.startswith(".text"):
        return "texto"
    if nombre.startswith(_PREFIJOS_DATOS):
        return "datos"
    return "ignorar"


def _instruccion(programa: ProgramaFuente, linea: str, pendientes: list[str], numero: int) -> None:
    for etiqueta in pendientes:
        programa.etiquetas_texto[etiqueta] = len(programa.instrucciones)
    pendientes.clear()

    partes = linea.split(None, 1)
    operandos = [op.strip() for op in partes[1].split(",")] if len(partes) > 1 else []
    programa.instrucciones.append(
        LineaInstruccion(numero, partes[0].lower(), operandos, " ".join(linea.split()))
    )


def _directiva(programa: ProgramaFuente, linea: str, pendientes: list[str], numero: int,
               seccion: str | None) -> None:
    partes = linea.split(None, 1)
    nombre = partes[0]
    argumentos = _separar_argumentos(partes[1]) if len(partes) > 1 else []
    datos = programa.datos

    if nombre in (".p2align", ".align", ".balign"):
        # En texto no aplica: la segunda pasada decide tamaños (extensión C).
        if seccion == "datos":
            alineacion = int(argumentos[0], 0)
            _alinear(datos, alineacion if nombre == ".balign" else 1 << alineacion)
        return

    if nombre in TAMANO_DIRECTIVA:
        tamano = TAMANO_DIRECTIVA[nombre]
        if pendientes:
            _alinear(datos, tamano)  # la vista filtrada pierde los .p2align
        _asignar_datos(programa, pendientes)
        for argumento in argumentos:
            _emitir_valor(programa, argumento, tamano, numero)
        return

    if nombre in (".zero", ".space"):
        _asignar_datos(programa, pendientes)
        relleno = int(argumentos[1], 0) if len(argumentos) > 1 else 0
        datos.extend(bytes([relleno & 0xFF]) * int(argumentos[0], 0))
        return

    if nombre in (".asciz", ".string", ".ascii"):
        _asignar_datos(programa, pendientes)
        for argumento in argumentos:
            datos.extend(_decodificar_cadena(argumento, numero))
            if nombre != ".ascii":
                datos.append(0)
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
        if not _SIMBOLO.fullmatch(argumento):
            raise ErrorEnsamblador(numero, f"Expresión de datos no soportada: '{argumento}'") from None
        programa.reubicaciones.append(Reubicacion(len(programa.datos), tamano, argumento, numero))
        valor = 0
    programa.datos.extend((valor & ((1 << (8 * tamano)) - 1)).to_bytes(tamano, "little"))


def _alinear(datos: bytearray, alineacion: int) -> None:
    datos.extend(bytes(-len(datos) % alineacion))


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


def _separar_argumentos(texto: str) -> list[str]:
    argumentos, actual, en_cadena = [], [], False
    for i, caracter in enumerate(texto):
        if caracter == '"' and (i == 0 or texto[i - 1] != "\\"):
            en_cadena = not en_cadena
        if caracter == "," and not en_cadena:
            argumentos.append("".join(actual).strip())
            actual = []
        else:
            actual.append(caracter)
    argumentos.append("".join(actual).strip())
    return [a for a in argumentos if a]
