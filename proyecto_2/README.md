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
├── simulador/
│   ├── nucleo/             registros, memoria, programa ensamblado
│   ├── isa/                instrucción, preprocesador, ensamblador, semántica por extensión
│   ├── procesadores/       base.py + los cuatro modelos
│   └── latencias.py        latencia por elemento de hardware (ps)
├── interfaz/               ventanas tkinter y diagramas
└── tests/
```

## Convenciones

- Código, comentarios y commits en español.
- Ningún procesador interpreta texto: todos reciben `Instruccion` del ensamblador.
- La semántica de cada instrucción vive una sola vez en `simulador/isa/`.
- La interfaz solo consume `Instantanea` y `Metricas`; no hay archivos de log intermedios.
