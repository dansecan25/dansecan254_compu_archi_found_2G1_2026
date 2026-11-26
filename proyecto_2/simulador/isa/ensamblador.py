"""Segunda pasada: de la salida de GodBolt a un Programa binario listo para ejecutar.

1. preprocesar()    separa texto y datos (preprocesador.py)
2. expandir         pseudoinstrucciones -> instrucciones base
3. direcciones      tamaño de cada instrucción (enganche de la extensión C)
4. símbolos         etiquetas de texto y de datos -> direcciones absolutas
5. codificar        operandos -> bits según la greencard
6. decodificar      bits -> Instruccion (lo que ejecuta el procesador)
"""

import re
from dataclasses import dataclass

from constants.isa import (
    B,
    BITS_FENCE,
    FENCE,
    I,
    I_CARGA,
    I_DESPLAZAMIENTO,
    I_SALTO,
    INSTRUCCIONES,
    J,
    OPERANDOS_POR_FORMATO,
    R,
    S,
    TAMANO_INSTRUCCION_COMPRIMIDA,
    U,
)
from constants.memoria import ALINEACION_DATOS, PILA_INICIAL
from constants.registros import BANCO_ENTERO
from simulador.isa import compresion, pseudoinstrucciones
from simulador.isa.codificacion import codificar
from simulador.isa.decodificador import decodificar
from simulador.isa.errores import ErrorEnsamblador
from simulador.isa.preprocesador import SIMBOLO, ProgramaFuente, preprocesar
from simulador.nucleo.programa import Programa
from simulador.nucleo.registros import identificar_registro
from utils.bits import alinear, parte_alta, parte_baja

PUNTO_DE_ENTRADA = "main"

_RELOCALIZACION = re.compile(r"%(hi|lo|pcrel_hi|pcrel_lo)\((.+)\)")
_EXPRESION = re.compile(r"([A-Za-z_.$][\w.$]*)\s*(?:([+-])\s*(\w+))?")
_OPERANDO_MEMORIA = re.compile(r"(.*)\(\s*(\w+)\s*\)")


@dataclass
class _InstruccionBase:
    numero: int
    mnemonico: str
    operandos: list[str]
    texto: str
    direccion: int = 0
    tamano: int = 0


def ensamblar(fuente: str) -> Programa:
    programa_fuente = preprocesar(fuente)
    if not programa_fuente.instrucciones:
        raise ErrorEnsamblador(1, "El programa no tiene instrucciones")

    bases, primera_base = _expandir(programa_fuente)
    fin_texto = _asignar_direcciones(bases)
    base_datos = alinear(fin_texto, ALINEACION_DATOS)
    if base_datos + len(programa_fuente.datos) > PILA_INICIAL:
        raise ErrorEnsamblador(1, "El programa y sus datos no caben en la memoria del simulador")

    simbolos = _tabla_de_simbolos(programa_fuente, bases, primera_base, fin_texto, base_datos)
    imagen_datos = _reubicar_datos(programa_fuente, simbolos)
    instrucciones, imagen_texto = _codificar_texto(bases, simbolos)

    return Programa(
        instrucciones=instrucciones,
        imagen_texto=bytes(imagen_texto),
        imagen_datos=imagen_datos,
        base_datos=base_datos,
        entrada=simbolos.get(PUNTO_DE_ENTRADA, 0) if PUNTO_DE_ENTRADA in programa_fuente.etiquetas_texto else 0,
        simbolos=simbolos,
    )


def _expandir(programa: ProgramaFuente) -> tuple[list[_InstruccionBase], list[int]]:
    """Expande pseudoinstrucciones. primera_base[i] = índice de la primera base de la línea i."""
    bases: list[_InstruccionBase] = []
    primera_base: list[int] = []
    for linea in programa.instrucciones:
        primera_base.append(len(bases))
        try:
            expansion = pseudoinstrucciones.expandir(linea.mnemonico, linea.operandos)
        except (TypeError, ValueError) as error:
            raise ErrorEnsamblador(linea.numero, str(error)) from None
        for mnemonico, operandos in expansion:
            if mnemonico not in INSTRUCCIONES:
                raise ErrorEnsamblador(linea.numero, f"Instrucción no soportada: '{mnemonico}'")
            texto = linea.texto if len(expansion) == 1 else f"{mnemonico} {', '.join(operandos)}  ({linea.texto})"
            bases.append(_InstruccionBase(linea.numero, mnemonico, operandos, texto))
    primera_base.append(len(bases))   # etiquetas después de la última instrucción
    return bases, primera_base


def _asignar_direcciones(bases: list[_InstruccionBase]) -> int:
    direccion = 0
    for base in bases:
        base.direccion = direccion
        base.tamano = compresion.tamano_codificado(base.mnemonico, base.operandos)
        direccion += base.tamano
    return direccion


def _tabla_de_simbolos(programa: ProgramaFuente, bases: list[_InstruccionBase], primera_base: list[int],
                       fin_texto: int, base_datos: int) -> dict[str, int]:
    simbolos = {}
    for etiqueta, indice in programa.etiquetas_texto.items():
        posicion = primera_base[indice]
        simbolos[etiqueta] = bases[posicion].direccion if posicion < len(bases) else fin_texto
    for etiqueta, desplazamiento in programa.etiquetas_datos.items():
        if etiqueta in simbolos:
            raise ErrorEnsamblador(1, f"La etiqueta '{etiqueta}' está definida en texto y en datos")
        simbolos[etiqueta] = base_datos + desplazamiento
    return simbolos


def _reubicar_datos(programa: ProgramaFuente, simbolos: dict[str, int]) -> bytes:
    datos = bytearray(programa.datos)
    for r in programa.reubicaciones:
        if r.simbolo not in simbolos:
            raise ErrorEnsamblador(r.numero, f"Símbolo no definido: '{r.simbolo}'")
        datos[r.desplazamiento:r.desplazamiento + r.tamano] = simbolos[r.simbolo].to_bytes(r.tamano, "little")
    return bytes(datos)


def _codificar_texto(bases: list[_InstruccionBase], simbolos: dict[str, int]):
    instrucciones = {}
    imagen = bytearray()
    resolutor = _Resolutor(simbolos)
    for base in bases:
        try:
            palabra = codificar(base.mnemonico, **resolutor.campos(base))
        except (KeyError, ValueError, IndexError) as error:
            raise ErrorEnsamblador(base.numero, _mensaje(error)) from None
        if base.tamano == TAMANO_INSTRUCCION_COMPRIMIDA:
            palabra = compresion.comprimir(palabra)
        imagen.extend(palabra.to_bytes(base.tamano, "little"))
        instrucciones[base.direccion] = decodificar(palabra, base.direccion, base.texto)
    return instrucciones, imagen


def _mensaje(error: Exception) -> str:
    if isinstance(error, KeyError):
        return f"Símbolo no definido: {error.args[0]}"
    if isinstance(error, IndexError):
        return "Faltan operandos"
    return str(error)


class _Resolutor:
    """Convierte los operandos de texto en los campos rd, rs1, rs2, imm."""

    def __init__(self, simbolos: dict[str, int]):
        self.simbolos = simbolos
        self.pcrel_hi: dict[int, int] = {}   # dirección del auipc -> destino de %pcrel_hi

    def campos(self, base: _InstruccionBase) -> dict[str, int]:
        formato = INSTRUCCIONES[base.mnemonico].formato
        ops, pc = base.operandos, base.direccion
        self._validar_cantidad(base, formato)

        if formato == R:
            return dict(rd=self._registro(ops[0]), rs1=self._registro(ops[1]), rs2=self._registro(ops[2]))
        if formato in (I, I_DESPLAZAMIENTO):
            return dict(rd=self._registro(ops[0]), rs1=self._registro(ops[1]), imm=self._inmediato(ops[2], pc))
        if formato == I_CARGA or (formato == I_SALTO and len(ops) == 2):
            imm, rs1 = self._memoria(ops[1], pc)
            return dict(rd=self._registro(ops[0]), rs1=rs1, imm=imm)
        if formato == I_SALTO:   # jalr rd, rs1, imm
            return dict(rd=self._registro(ops[0]), rs1=self._registro(ops[1]), imm=self._inmediato(ops[2], pc))
        if formato == S:
            imm, rs1 = self._memoria(ops[1], pc)
            return dict(rs2=self._registro(ops[0]), rs1=rs1, imm=imm)
        if formato == B:
            return dict(rs1=self._registro(ops[0]), rs2=self._registro(ops[1]), imm=self._destino(ops[2], pc))
        if formato == U:
            return dict(rd=self._registro(ops[0]), imm=self._inmediato(ops[1], pc))
        if formato == J:
            return dict(rd=self._registro(ops[0]), imm=self._destino(ops[1], pc))
        if formato == FENCE:
            return dict(imm=self._bits_fence(ops[0]) << 4 | self._bits_fence(ops[1]) if ops else 0)
        return {}   # SISTEMA

    @staticmethod
    def _validar_cantidad(base: _InstruccionBase, formato: str) -> None:
        esperados = OPERANDOS_POR_FORMATO[formato]
        if len(base.operandos) not in esperados:
            raise ErrorEnsamblador(base.numero, f"'{base.mnemonico}' espera {' o '.join(map(str, esperados))} "
                                                f"operandos y recibió {len(base.operandos)}")

    @staticmethod
    def _registro(texto: str) -> int:
        banco, indice = identificar_registro(texto)
        if banco != BANCO_ENTERO:
            raise ValueError(f"Se esperaba un registro entero y se recibió '{texto}'")
        return indice

    def _memoria(self, texto: str, pc: int) -> tuple[int, int]:
        m = _OPERANDO_MEMORIA.fullmatch(texto.strip())
        if not m:
            raise ValueError(f"Operando de memoria inválido: '{texto}' (se espera desplazamiento(registro))")
        desplazamiento = m.group(1).strip()
        return (self._inmediato(desplazamiento, pc) if desplazamiento else 0), self._registro(m.group(2))

    def _inmediato(self, texto: str, pc: int) -> int:
        m = _RELOCALIZACION.fullmatch(texto.strip())
        if not m:
            return self._expresion(texto)
        tipo, argumento = m.groups()
        if tipo == "hi":
            return parte_alta(self._expresion(argumento))
        if tipo == "lo":
            return parte_baja(self._expresion(argumento))
        if tipo == "pcrel_hi":
            self.pcrel_hi[pc] = self._expresion(argumento)
            return parte_alta(self.pcrel_hi[pc] - pc)
        # %pcrel_lo(etiqueta) apunta al auipc que tiene el %pcrel_hi correspondiente.
        direccion_auipc = self._expresion(argumento)
        return parte_baja(self.pcrel_hi[direccion_auipc] - direccion_auipc)

    def _destino(self, texto: str, pc: int) -> int:
        """Desplazamiento de un salto: etiqueta -> relativo al PC; número -> ya es relativo."""
        texto = texto.strip()
        return self._expresion(texto) - pc if SIMBOLO.match(texto) else self._expresion(texto)

    def _expresion(self, texto: str) -> int:
        texto = texto.strip()
        try:
            return int(texto, 0)
        except ValueError:
            pass
        m = _EXPRESION.fullmatch(texto)
        if not m:
            raise ValueError(f"Expresión no soportada: '{texto}'")
        simbolo, signo, desplazamiento = m.groups()
        valor = self.simbolos[simbolo]
        if desplazamiento:
            valor += int(desplazamiento, 0) * (-1 if signo == "-" else 1)
        return valor

    @staticmethod
    def _bits_fence(texto: str) -> int:
        try:
            return sum(BITS_FENCE[letra] for letra in texto.strip().lower())
        except KeyError:
            raise ValueError(f"Operando de fence inválido: '{texto}'") from None
