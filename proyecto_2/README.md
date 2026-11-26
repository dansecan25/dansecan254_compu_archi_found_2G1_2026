# Proyecto Grupal 2 — Simulación de procesadores básicos

CE 1107 Fundamentos de Arquitectura de Computadores, II semestre 2026.
Especificación: [docs/especificacion.md](docs/especificacion.md) · Plan: [docs/PLAN_DE_TRABAJO.md](docs/PLAN_DE_TRABAJO.md)

Simulador de un procesador RV32GC en cuatro versiones (uniciclo, multiciclo,
segmentado con stalls y segmentado con unidad de riesgos y adelantamiento)
que ejecuta directamente el ensamblador que genera GodBolt con
`RISC-V rv32gc clang (trunk)`.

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
├── ejemplos/               programas .c y su salida de GodBolt (vista filtrada y completa)
├── constants/              tablas y valores fijos: ISA, mapa de memoria, latencias, colores
├── utils/                  funciones puras compartidas (manejo de bits)
├── simulador/
│   ├── nucleo/             registros, memoria, programa ensamblado, temporización
│   ├── isa/                preprocesador, ensamblador, (de)codificador, semántica por extensión
│   └── procesadores/       base.py + los cuatro modelos
├── interfaz/               ventanas tkinter y diagramas
└── tests/                  incluye tests/datos/ con codificaciones de referencia de clang
```

## Convenciones

- Código y comentarios en español. Commits con etiqueta: `[ADD]`, `[UPDATE]`, `[FIX]`, `[CONFIG]`, `[REMOVE]`.
- Nada de números mágicos ni cadenas repetidas: van en `constants/`. Funciones puras compartidas en `utils/`.
- Ningún procesador interpreta texto: todos reciben `Instruccion` del ensamblador.
- La semántica de cada instrucción vive una sola vez en `simulador/isa/`.
- La interfaz solo consume `Instantanea` y `Metricas`; no hay archivos de log intermedios.
