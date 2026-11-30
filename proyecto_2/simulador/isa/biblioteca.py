"""Enlace de las funciones de biblioteca de C que el programa llama y no define.

clang genera llamadas a funciones que en un sistema real pone la libc:
memcpy/memset para inicializar arreglos locales, __divdi3 para dividir long
long, etc. Están en ensamblador en biblioteca_c.s; aquí se agregan al
programa solo las que hacen falta (con las que ellas usan).
"""

import re
from pathlib import Path

from simulador.isa.preprocesador import RELOCALIZACION, SIMBOLO, ProgramaFuente, preprocesar

ARCHIVO = Path(__file__).with_name("biblioteca_c.s")
_INICIO_FUNCION = re.compile(r"^([A-Za-z_]\w*):", re.MULTILINE)
_SECCION_TEXTO = "\t.text\n"


def _cargar() -> dict[str, str]:
    """Nombre de cada función -> su código (de su etiqueta hasta la siguiente)."""
    texto = ARCHIVO.read_text(encoding="utf-8")
    inicios = list(_INICIO_FUNCION.finditer(texto))
    finales = [m.start() for m in inicios[1:]] + [len(texto)]
    return {m.group(1): texto[m.start():fin] for m, fin in zip(inicios, finales)}


_FUENTES = _cargar()
# Las que empiezan con __sim_ son auxiliares internas, no se anuncian.
FUNCIONES = tuple(nombre for nombre in _FUENTES if not nombre.startswith("__sim_"))


def _simbolos(textos) -> set[str]:
    return {simbolo for texto in textos for simbolo in SIMBOLO.findall(RELOCALIZACION.sub("", texto))}


def _dependencias(nombre: str) -> set[str]:
    return _simbolos([_FUENTES[nombre]]) & set(_FUENTES) - {nombre}


def necesarias(programa: ProgramaFuente) -> list[str]:
    """Funciones de la biblioteca que el programa usa sin definirlas, con sus dependencias."""
    definidas = set(programa.etiquetas_texto) | set(programa.etiquetas_datos) | set(programa.alias)
    usadas = _simbolos(o for linea in programa.instrucciones for o in linea.operandos)
    pendientes = (usadas & set(_FUENTES)) - definidas
    agregadas: set[str] = set()
    while pendientes:
        nombre = pendientes.pop()
        agregadas.add(nombre)
        pendientes |= _dependencias(nombre) - agregadas - definidas
    return [nombre for nombre in _FUENTES if nombre in agregadas]   # orden del archivo


def enlazar(fuente: str, programa: ProgramaFuente) -> ProgramaFuente:
    funciones = necesarias(programa)
    if not funciones:
        return programa
    return preprocesar(fuente + "\n" + _SECCION_TEXTO + "".join(_FUENTES[f] for f in funciones))
