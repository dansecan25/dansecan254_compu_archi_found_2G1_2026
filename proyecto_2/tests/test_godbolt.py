"""Arnés de validación con programas C reales (tarea D9, especificación punto 8).

tests/datos/godbolt/ tiene programas C y su ensamblador generado por GodBolt
con "RISC-V rv32gc clang (trunk)", en -O0 y -O2 (vista filtrada, la que
muestra la web por defecto) y dos en vista completa. Cubren float/double,
conversiones, long long (__divdi3), arreglos locales (memcpy/memset),
switch, recursión, atómicas, CSR y modos de redondeo.

esperados_qemu.json se generó ejecutando el mismo binario en QEMU (vía
unicorn) y guarda a0 al terminar y un hash de toda la memoria desde el
segmento de datos (datos, globales y pila). Cada programa se corre en los
4 procesadores, con y sin la extensión C, y debe dejar exactamente eso.
"""

import hashlib
import json
import unittest
from pathlib import Path

from constants.procesadores import LIMITE_CICLOS
from simulador.isa.ensamblador import ensamblar
from simulador.procesadores import PROCESADORES

CARPETA = Path(__file__).resolve().parent / "datos" / "godbolt"
ESPERADOS = json.loads((CARPETA / "esperados_qemu.json").read_text())


class PruebasGodbolt(unittest.TestCase):
    def test_programas_c_en_los_cuatro_procesadores(self):
        self.assertTrue(ESPERADOS)
        for archivo, modos in sorted(ESPERADOS.items()):
            fuente = (CARPETA / archivo).read_text()
            for modo, esperado in modos.items():
                programa = ensamblar(fuente, comprimir=modo == "comprimido")
                for nombre, clase in PROCESADORES.items():
                    with self.subTest(programa=archivo, modo=modo, procesador=nombre):
                        cpu = clase()
                        cpu.cargar(programa)
                        cpu.ejecutar_hasta(limite_ciclos=LIMITE_CICLOS)
                        datos = bytes(cpu.memoria.datos[programa.base_datos:])
                        self.assertEqual(cpu.regs.leer(10), esperado["a0"])
                        self.assertEqual(hashlib.sha256(datos).hexdigest(), esperado["datos_sha256"])


if __name__ == "__main__":
    unittest.main()
