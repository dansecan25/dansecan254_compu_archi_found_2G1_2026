"""Representación de una instrucción ya ensamblada y decodificada.

Es el contrato entre el ensamblador/decodificador y los procesadores:
todos los modelos (uniciclo, multiciclo, segmentados) reciben Instruccion
y nunca vuelven a interpretar texto.
"""

from dataclasses import dataclass, field

from constants.isa import ENTEROS

# Clases de instrucción: definen qué unidad de hardware usa en EX y, por
# tanto, su latencia (constants/latencias.py) y su ruta en el diagrama.
CLASES = (
    "alu",      # RV32I aritméticas/lógicas, lui, auipc
    "mul",      # RV32M mul*
    "div",      # RV32M div*/rem*
    "load",     # lb, lh, lw, lbu, lhu, flw, fld
    "store",    # sb, sh, sw, fsw, fsd
    "branch",   # beq, bne, blt, bge, bltu, bgeu
    "jump",     # jal, jalr
    "fpu",      # RV32F/D aritméticas, conversiones, comparaciones
    "amo",      # RV32A lr/sc/amo*
    "csr",      # Zicsr
    "system",   # ecall, ebreak, fence, fence.i
)

Registro = tuple[str, int]  # ('x', 5) o ('f', 10)


@dataclass(frozen=True)
class Instruccion:
    mnemonico: str            # forma base: 'addi' para 'li a0, 0'; 'addi' para 'c.addi'
    texto: str                # línea original, para mostrarla en la interfaz
    clase: str
    pc: int = 0
    tamano: int = 4           # 2 si se codificó comprimida (extensión C)
    codificacion: int = 0     # bits reales de la instrucción según la greencard
    rd: int = 0
    rs1: int = 0
    rs2: int = 0
    rs3: int = 0              # solo fmadd/fmsub/fnmadd/fnmsub
    imm: int = 0              # inmediato ya extendido en signo; en Zicsr, el número de CSR
    rm: int = 0               # modo de redondeo (solo punto flotante)
    bancos: str = ENTEROS     # banco de rd, rs1, rs2, rs3: 'x', 'f' o '-' si no lo usa
    # Para la unidad de riesgos: qué registros lee y cuál escribe, con su banco.
    fuentes: tuple[Registro, ...] = field(default_factory=tuple)
    destino: Registro | None = None

    def __post_init__(self):
        if self.clase not in CLASES:
            raise ValueError(f"Clase de instrucción inválida: {self.clase}")
