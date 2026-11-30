# Proyecto Grupal 2 — Simulación de procesadores básicos

CE 1107 Fundamentos de Arquitectura de Computadores, II semestre 2026.
Especificación: [docs/especificacion.md](docs/especificacion.md) · Plan: [docs/PLAN_DE_TRABAJO.md](docs/PLAN_DE_TRABAJO.md)

Simulador de un procesador RV32GC en cuatro versiones (uniciclo, multiciclo,
segmentado con stalls y segmentado con unidad de riesgos y adelantamiento)
que ejecuta directamente el ensamblador que genera GodBolt con
`RISC-V rv32gc clang (trunk)`.

## Correr un programa en C

1. En [GodBolt](https://godbolt.org/) elija `RISC-V rv32gc clang (trunk)` y pegue el programa C.
2. Copie el ensamblador del panel derecho (sirven la vista filtrada, que es la de omisión, y la
   completa) y péguelo en la pestaña "Código e historial", o guárdelo en un `.s` y use "Abrir .s".
3. "Ensamblar y cargar". El programa empieza en `main` y termina cuando `main` hace `ret`.

Soporta todo RV32GC: enteros (I, M), atómicas (A), punto flotante simple y doble (F, D, con
los cinco modos de redondeo y `fflags`), CSR (`frm`, `fflags`, `cycle`, `instret`…) y la
extensión C. Con "Comprimir (C)" marcado, el ensamblador usa instrucciones de 16 bits donde se
pueda, como el binario real de clang; desmarcado, todo queda en 32 bits.

No hay sistema operativo: las funciones de biblioteca que clang llama por su cuenta (`memcpy`,
`memset`, `memmove`, `memcmp`, `strlen`, división de `long long`, `sqrt`, `exit`, `abort`) las
agrega el simulador desde `simulador/isa/biblioteca_c.s`. `printf`, `puts` y `putchar` existen
pero no imprimen: los resultados se ven en registros y memoria.

## Requisitos

- Python 3.11 o superior
- tkinter (en Ubuntu/Debian: `sudo apt install python3-tk`)

## Ejecutar

Desde la raíz del repositorio (una sola vez):

```bash
sudo apt install python3-tk      # tkinter no se instala con pip
python3 -m venv .venv
```

Desde `proyecto_2/`:

```bash
source ../.venv/bin/activate
python3 main.py
```

## Pruebas

Desde `proyecto_2/`:

```bash
python3 -m unittest discover -s tests -t .
```

## Estructura

```
proyecto_2/
├── docs/                   especificación, greencard, plan de trabajo
├── ejemplos/               programas .c y su salida de GodBolt; riesgos_*.s para los segmentados
├── constants/              tablas y valores fijos: ISA, mapa de memoria, latencias, colores
├── utils/                  funciones puras compartidas (manejo de bits)
├── simulador/
│   ├── nucleo/             registros, memoria, programa ensamblado, temporización
│   ├── isa/                preprocesador, ensamblador, (de)codificador, semántica por extensión
│   └── procesadores/       base.py + los cuatro modelos
├── interfaz/               ventanas tkinter y diagramas
└── tests/                  tests/datos/: codificaciones de clang y programas C de GodBolt
                            con su resultado en QEMU (test_godbolt.py)
```

## Convenciones

- Código y comentarios en español. Commits con etiqueta: `[ADD]`, `[UPDATE]`, `[FIX]`, `[CONFIG]`, `[REMOVE]`.
- Nada de números mágicos ni cadenas repetidas: van en `constants/`. Funciones puras compartidas en `utils/`.
- Ningún procesador interpreta texto: todos reciben `Instruccion` del ensamblador.
- La semántica de cada instrucción vive una sola vez en `simulador/isa/`.
- La interfaz solo consume `Instantanea` y `Metricas`; no hay archivos de log intermedios.
