"""Segunda pasada: de la salida de GodBolt a un Programa binario listo para ejecutar.

1. preprocesar()    separa texto y datos (preprocesador.py)
2. enlazar          agrega las funciones de la biblioteca de C que el programa llama
                    y no define (memcpy, memset, __divdi3...: biblioteca.py)
3. expandir         pseudoinstrucciones -> instrucciones base
4. direcciones      tamaño de cada instrucción: 2 si se puede comprimir (extensión C)
5. símbolos         etiquetas de texto y de datos -> direcciones absolutas
6. codificar        operandos -> bits según la greencard
7. decodificar      bits -> Instruccion (lo que ejecuta el procesador)

Los pasos 4 y 5 se repiten hasta que ningún tamaño cambie: comprimir acorta
los saltos y eso puede permitir comprimir otros (relajación).
"""

import re
from dataclasses import dataclass

from constants.ensamblador import AVISO_CODIGO_C, PALABRAS_DE_C
from constants.isa import (
    AMO,
    B,
    BITS_FENCE,
    CSR,
    CSR_I,
    CSRS,
    FENCE,
    I,
    I_CARGA,
    I_DESPLAZAMIENTO,
    I_SALTO,
    INSTRUCCIONES,
    J,
    MODOS_REDONDEO,
    OPERANDOS_POR_FORMATO,
    R,
    R2,
    R4,
    S,
    SUFIJOS_ORDEN,
    TAMANO_INSTRUCCION,
    TAMANO_INSTRUCCION_COMPRIMIDA,
    U,
)
from constants.memoria import ALINEACION_DATOS, PILA_INICIAL, RESERVA_SIMBOLO_SIN_TAMANO
from constants.registros import BANCO_ENTERO, BANCO_FLOTANTE
from simulador.isa import biblioteca, compresion, pseudoinstrucciones
from simulador.isa.codificacion import codificar
from simulador.isa.decodificador import decodificar
from simulador.isa.errores import ErrorEnsamblador
from simulador.isa.preprocesador import RELOCALIZACION, SIMBOLO, ProgramaFuente, preprocesar
from simulador.nucleo.programa import Programa
from simulador.nucleo.registros import identificar_registro
from utils.bits import alinear, parte_alta, parte_baja

PUNTO_DE_ENTRADA = "main"

_RELOCALIZACION = re.compile(r"%(hi|lo|pcrel_hi|pcrel_lo)\((.+)\)")
_EXPRESION = re.compile(r"([A-Za-z_.$][\w.$]*)\s*(?:([+-])\s*(\w+))?")
_OPERANDO_MEMORIA = re.compile(r"(.*)\(\s*(\w+)\s*\)")
_SUFIJO_PLT = "@plt"   # clang antiguo: 'call printf@plt'
_NOMBRE_BANCO = {BANCO_ENTERO: "entero", BANCO_FLOTANTE: "flotante"}


@dataclass
class _InstruccionBase:
    numero: int
    mnemonico: str
    operandos: list[str]
    texto: str
    direccion: int = 0
    tamano: int = TAMANO_INSTRUCCION
    orden: int = 0               # aq/rl de las atómicas
    comprimible: bool = False    # el ensamblador puede elegir la forma de 16 bits
    forzada: bool = False        # se escribió c.xxx: tiene que caber en 16 bits
    fija: bool = False           # volvió a 32 bits durante la relajación: ya no se comprime


def ensamblar(fuente: str, comprimir: bool = False) -> Programa:
    """comprimir: usar instrucciones de 16 bits donde se pueda (lo que hace clang con rv32gc)."""
    programa_fuente = biblioteca.enlazar(fuente, preprocesar(fuente))
    if not programa_fuente.instrucciones:
        raise ErrorEnsamblador(1, "El programa no tiene instrucciones")

    bases, primera_base = _expandir(programa_fuente, comprimir)
    while True:
        fin_texto = _asignar_direcciones(bases)
        base_datos = alinear(fin_texto, ALINEACION_DATOS)
        simbolos = _tabla_de_simbolos(programa_fuente, bases, primera_base, fin_texto, base_datos)
        fin_datos = _reservar_sin_definir(programa_fuente, simbolos, base_datos + len(programa_fuente.datos))
        campos = _resolver(bases, simbolos)
        if not _elegir_tamanos(bases, campos):
            break
    if fin_datos > PILA_INICIAL:
        raise ErrorEnsamblador(1, "El programa y sus datos no caben en la memoria del simulador")

    imagen_datos = _reubicar_datos(programa_fuente, simbolos)
    instrucciones, imagen_texto = _codificar_texto(bases, campos)

    return Programa(
        instrucciones=instrucciones,
        imagen_texto=bytes(imagen_texto),
        imagen_datos=imagen_datos,
        base_datos=base_datos,
        entrada=simbolos.get(PUNTO_DE_ENTRADA, 0) if PUNTO_DE_ENTRADA in programa_fuente.etiquetas_texto else 0,
        simbolos=simbolos,
    )


def _expandir(programa: ProgramaFuente, comprimir: bool) -> tuple[list[_InstruccionBase], list[int]]:
    """Expande pseudoinstrucciones. primera_base[i] = índice de la primera base de la línea i."""
    bases: list[_InstruccionBase] = []
    primera_base: list[int] = []
    for linea in programa.instrucciones:
        primera_base.append(len(bases))
        mnemonico, operandos = linea.mnemonico, [o.removesuffix(_SUFIJO_PLT) for o in linea.operandos]
        forzada = mnemonico in compresion.FORMAS_EXPLICITAS
        try:
            if forzada:
                expansion = [compresion.FORMAS_EXPLICITAS[mnemonico](*operandos)]
            else:
                expansion = pseudoinstrucciones.expandir(mnemonico, operandos)
        except (TypeError, ValueError) as error:
            mensaje = f"'{mnemonico}': cantidad de operandos inválida" if isinstance(error, TypeError) else str(error)
            raise ErrorEnsamblador(linea.numero, mensaje) from None
        for base_mnemonico, base_operandos in expansion:
            base_mnemonico, orden = _separar_orden(base_mnemonico)
            if base_mnemonico not in INSTRUCCIONES:
                mensaje = (AVISO_CODIGO_C if base_mnemonico in PALABRAS_DE_C
                           else f"Instrucción no soportada: '{base_mnemonico}'")
                raise ErrorEnsamblador(linea.numero, mensaje)
            texto = (linea.texto if len(expansion) == 1
                     else f"{base_mnemonico} {', '.join(base_operandos)}  ({linea.texto})")
            # Con relocalizaciones (%hi, %lo...) clang tampoco comprime: el valor lo fija el enlazador.
            comprimible = forzada or (comprimir and not any("%" in o for o in base_operandos))
            bases.append(_InstruccionBase(linea.numero, base_mnemonico, base_operandos, texto,
                                          orden=orden, comprimible=comprimible, forzada=forzada))
    primera_base.append(len(bases))   # etiquetas después de la última instrucción
    return bases, primera_base


def _separar_orden(mnemonico: str) -> tuple[str, int]:
    """amoadd.w.aqrl -> ('amoadd.w', bits aq/rl)."""
    for sufijo, bits in SUFIJOS_ORDEN.items():
        if mnemonico.endswith(sufijo) and mnemonico.removesuffix(sufijo) in INSTRUCCIONES:
            return mnemonico.removesuffix(sufijo), bits
    return mnemonico, 0


def _asignar_direcciones(bases: list[_InstruccionBase]) -> int:
    direccion = 0
    for base in bases:
        base.direccion = direccion
        direccion += base.tamano
    return direccion


def _resolver(bases: list[_InstruccionBase], simbolos: dict[str, int]) -> list[dict[str, int]]:
    resolutor = _Resolutor(simbolos)
    campos = []
    for base in bases:
        try:
            campos.append(resolutor.campos(base))
        except (KeyError, ValueError, IndexError) as error:
            raise ErrorEnsamblador(base.numero, _mensaje(error)) from None
    return campos


def _elegir_tamanos(bases: list[_InstruccionBase], campos: list[dict[str, int]]) -> bool:
    """Elige 2 o 4 bytes por instrucción. Devuelve True si alguna cambió (hay que repetir).

    Las que vuelven a 32 bits quedan fijas: así la relajación siempre termina.
    """
    cambio = False
    for base, campos_base in zip(bases, campos):
        cabe = base.comprimible and not base.fija and compresion.comprimir(base.mnemonico, **campos_base) is not None
        if base.forzada and not cabe:
            raise ErrorEnsamblador(base.numero, f"'{base.texto}' no tiene forma comprimida con esos operandos")
        tamano = TAMANO_INSTRUCCION_COMPRIMIDA if cabe else TAMANO_INSTRUCCION
        if tamano != base.tamano:
            base.fija = base.fija or tamano == TAMANO_INSTRUCCION
            base.tamano = tamano
            cambio = True
    return cambio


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


def _reservar_sin_definir(programa: ProgramaFuente, simbolos: dict[str, int], fin_datos: int) -> int:
    """Bloques de datos que se usan con %hi/%lo o en alias pero no se definen (vista filtrada).

    Quedan en cero después de los datos. Devuelve el nuevo fin de los datos.
    """
    referencias = [o for linea in programa.instrucciones for o in linea.operandos if "%" in o]
    referencias += [expresion for expresion, _ in programa.alias.values()]
    tamanos: dict[str, int] = {}
    for texto in referencias:
        for simbolo, _, desplazamiento in _EXPRESION.findall(RELOCALIZACION.sub("", texto)):
            if simbolo not in simbolos and simbolo not in programa.alias and not _es_registro(simbolo):
                tamanos[simbolo] = max(tamanos.get(simbolo, 0), int(desplazamiento or "0", 0))
    for simbolo, tamano in tamanos.items():
        fin_datos = alinear(fin_datos, ALINEACION_DATOS)
        simbolos[simbolo] = fin_datos
        fin_datos += tamano + RESERVA_SIMBOLO_SIN_TAMANO
    _resolver_alias(programa.alias, simbolos)
    return fin_datos


def _es_registro(texto: str) -> bool:
    try:
        identificar_registro(texto)
        return True
    except ValueError:
        return False


def _resolver_alias(alias: dict[str, tuple[str, int]], simbolos: dict[str, int]) -> None:
    """'a = b + 4': un alias puede apuntar a otro, así que se resuelven hasta que no quede ninguno."""
    pendientes = dict(alias)
    while pendientes:
        resueltos = {}
        for nombre, (expresion, _) in pendientes.items():
            try:
                resueltos[nombre] = _Resolutor(simbolos)._expresion(expresion)
            except KeyError:
                continue
        if not resueltos:
            nombre, (expresion, numero) = next(iter(pendientes.items()))
            raise ErrorEnsamblador(numero, f"No se puede calcular '{nombre} = {expresion}'")
        simbolos.update(resueltos)
        for nombre in resueltos:
            del pendientes[nombre]


def _reubicar_datos(programa: ProgramaFuente, simbolos: dict[str, int]) -> bytes:
    datos = bytearray(programa.datos)
    for r in programa.reubicaciones:
        if r.simbolo not in simbolos:
            raise ErrorEnsamblador(r.numero, f"Símbolo no definido: '{r.simbolo}'")
        datos[r.desplazamiento:r.desplazamiento + r.tamano] = simbolos[r.simbolo].to_bytes(r.tamano, "little")
    return bytes(datos)


def _codificar_texto(bases: list[_InstruccionBase], campos: list[dict[str, int]]):
    instrucciones = {}
    imagen = bytearray()
    for base, campos_base in zip(bases, campos):
        try:
            if base.tamano == TAMANO_INSTRUCCION_COMPRIMIDA:
                palabra = compresion.comprimir(base.mnemonico, **campos_base)
            else:
                palabra = codificar(base.mnemonico, **campos_base)
        except ValueError as error:
            raise ErrorEnsamblador(base.numero, str(error)) from None
        imagen.extend(palabra.to_bytes(base.tamano, "little"))
        instrucciones[base.direccion] = decodificar(palabra, base.direccion, base.texto)
    return instrucciones, imagen


def _mensaje(error: Exception) -> str:
    if isinstance(error, KeyError):
        simbolo = error.args[0]
        return (f"Símbolo no definido: '{simbolo}'. Si es una función de la biblioteca de C, "
                f"el simulador solo trae: {', '.join(biblioteca.FUNCIONES)}")
    if isinstance(error, IndexError):
        return "Faltan operandos"
    return str(error)


class _Resolutor:
    """Convierte los operandos de texto en los campos rd, rs1, rs2, imm."""

    def __init__(self, simbolos: dict[str, int]):
        self.simbolos = simbolos
        self.pcrel_hi: dict[int, int] = {}   # dirección del auipc -> destino de %pcrel_hi

    def campos(self, base: _InstruccionBase) -> dict[str, int]:
        d = INSTRUCCIONES[base.mnemonico]
        formato, pc = d.formato, base.direccion
        ops = list(base.operandos)
        rm = self._quitar_redondeo(base, ops) if d.con_rm else None
        self._validar_cantidad(base, formato, ops)
        banco_rd, banco_rs1, banco_rs2, banco_rs3 = d.bancos
        extra = {"rm": rm} if rm is not None else {}

        def registro(i: int, banco: str) -> int:
            return self._registro(ops[i], banco)

        if formato == R:
            return dict(rd=registro(0, banco_rd), rs1=registro(1, banco_rs1), rs2=registro(2, banco_rs2), **extra)
        if formato == R2:
            return dict(rd=registro(0, banco_rd), rs1=registro(1, banco_rs1), **extra)
        if formato == R4:
            return dict(rd=registro(0, banco_rd), rs1=registro(1, banco_rs1), rs2=registro(2, banco_rs2),
                        rs3=registro(3, banco_rs3), **extra)
        if formato in (I, I_DESPLAZAMIENTO):
            return dict(rd=registro(0, banco_rd), rs1=registro(1, banco_rs1), imm=self._inmediato(ops[2], pc))
        if formato == I_CARGA or (formato == I_SALTO and len(ops) == 2):
            imm, rs1 = self._memoria(ops[1], pc)
            return dict(rd=registro(0, banco_rd), rs1=rs1, imm=imm)
        if formato == I_SALTO:   # jalr rd, rs1, imm
            return dict(rd=registro(0, banco_rd), rs1=registro(1, banco_rs1), imm=self._inmediato(ops[2], pc))
        if formato == S:
            imm, rs1 = self._memoria(ops[1], pc)
            return dict(rs2=registro(0, banco_rs2), rs1=rs1, imm=imm)
        if formato == B:
            return dict(rs1=registro(0, banco_rs1), rs2=registro(1, banco_rs2), imm=self._destino(ops[2], pc))
        if formato == U:
            return dict(rd=registro(0, banco_rd), imm=self._inmediato(ops[1], pc))
        if formato == J:
            return dict(rd=registro(0, banco_rd), imm=self._destino(ops[1], pc))
        if formato == AMO:   # lr.w rd, (rs1) | amoadd.w rd, rs2, (rs1)
            desplazamiento, rs1 = self._memoria(ops[-1], pc)
            if desplazamiento:
                raise ValueError(f"{base.mnemonico}: las atómicas no llevan desplazamiento, solo (registro)")
            rs2 = registro(1, banco_rs2) if len(ops) == 3 else 0
            return dict(rd=registro(0, banco_rd), rs1=rs1, rs2=rs2, orden=base.orden)
        if formato == CSR:
            return dict(rd=registro(0, banco_rd), imm=self._csr(ops[1]), rs1=registro(2, banco_rs1))
        if formato == CSR_I:
            return dict(rd=registro(0, banco_rd), imm=self._csr(ops[1]), rs1=self._expresion(ops[2]))
        if formato == FENCE:
            return dict(imm=self._bits_fence(ops[0]) << 4 | self._bits_fence(ops[1]) if ops else 0)
        return {}   # SISTEMA

    @staticmethod
    def _quitar_redondeo(base: _InstruccionBase, ops: list[str]) -> int | None:
        """Las de punto flotante aceptan el modo de redondeo como último operando opcional."""
        esperados = max(OPERANDOS_POR_FORMATO[INSTRUCCIONES[base.mnemonico].formato])
        if len(ops) != esperados + 1:
            return None
        modo = ops.pop().strip().lower()
        if modo not in MODOS_REDONDEO:
            raise ValueError(f"Modo de redondeo desconocido: '{modo}' (válidos: {', '.join(MODOS_REDONDEO)})")
        return MODOS_REDONDEO[modo]

    @staticmethod
    def _validar_cantidad(base: _InstruccionBase, formato: str, ops: list[str]) -> None:
        esperados = OPERANDOS_POR_FORMATO[formato]
        if formato == AMO:
            esperados = (2,) if INSTRUCCIONES[base.mnemonico].rs2_fijo is not None else (3,)
        if len(ops) not in esperados:
            raise ErrorEnsamblador(base.numero, f"'{base.mnemonico}' espera {' o '.join(map(str, esperados))} "
                                                f"operandos y recibió {len(ops)}")

    @staticmethod
    def _registro(texto: str, banco_esperado: str = BANCO_ENTERO) -> int:
        banco, indice = identificar_registro(texto)
        if banco != banco_esperado:
            raise ValueError(f"Se esperaba un registro {_NOMBRE_BANCO[banco_esperado]} "
                             f"y se recibió '{texto.strip()}'")
        return indice

    def _csr(self, texto: str) -> int:
        nombre = texto.strip().lower()
        return CSRS[nombre] if nombre in CSRS else self._expresion(nombre)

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
