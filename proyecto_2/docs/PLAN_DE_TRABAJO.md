# Plan de trabajo — Proyecto Grupal 2

**Equipo:** Daniel · Yherland
**Entrega y defensa:** jueves 3 de diciembre de 2026, archivos a las 11:50 pm
**Hoy:** martes 24 de noviembre → quedan **9 días hábiles de trabajo**

> El cronograma de la Tabla 1 de la especificación (5 semanas) ya no aplica
> completo: este plan comprime todo en 9 días, con commits **diarios de ambos**,
> porque se revisarán las estadísticas del repositorio.

---

## 1. Qué cambió respecto al semestre anterior (v6 → v7)

| Punto | Semestre anterior (v6) | Ahora (v7) | Impacto |
|---|---|---|---|
| 2 | "Sintaxis de RISCV" | Debe funcionar con la **greencard** de RISCV | Codificación binaria real, nombres ABI (`a0`, `sp`, `fa5`…), pseudoinstrucciones |
| 3 | ≥ 10 instrucciones comunes | **Set RV32GC completo** (I, M, A, F, D, Zicsr, Zifencei, C) | Reescribir ensamblador, decodificador y semántica |
| 7 | Conjunto de instrucciones de demostración | Ejemplos **previos a la defensa** (puede ser ensamblador directo), con un riesgo resuelto en uno y no en el otro | Preparar ejemplos antes, no improvisar |
| 8 | — | **Nuevo:** el profesor trae un programa C aleatorio compilado en GodBolt con `RISC-V rv32gc clang (trunk)` | El simulador debe tragarse la salida de GodBolt tal cual |
| 3 (eval.) | — | **Nuevo:** si no justifican cualquier línea, se borra y se ejecuta; penaliza | Cero código muerto, cero copias "por si acaso" |
| Git | `compu-archi-found-1S2026` | `compu-archi-found-2S2026` | Invitar a la nueva cuenta |

Todo lo demás (4 procesadores, dos simultáneos, ≥ 3 métricas × 2 columnas,
historial 10 × 2, tres modos temporales, latencias realistas, elementos
visibles) se mantiene.

### Cómo se ve lo que trae el profesor

Se compiló un programa de prueba en GodBolt (`ejemplos/ordenar_promedio.c`).
La salida real (`ejemplos/*_godbolt_*.s`) contiene:

- Nombres ABI: `addi sp, sp, -32`, `sw ra, 28(sp)`, `fa5`, `s0`.
- Pseudoinstrucciones: `li`, `mv`, `j`, `call`, `ret`, `not`, `blez`.
- Reubicaciones: `lui a0, %hi(datos)` / `addi a0, a0, %lo(datos)`, `fld fa4, %lo(.LCPI2_0)(a0)`.
- M, F y D aunque el C sea sencillo: `mulhsu` (por `% 7`), `fcvt.d.w`, `fmul.d`, `flw`, `fsd`.
- Datos con `.word`, `.quad` (constantes double en `.LCPI*`), `.zero`, `.asciz`.
- Varias funciones: **`main` no es la primera**, la ejecución debe iniciar en `main`.
- **En la vista filtrada (la que muestra GodBolt por defecto) no hay `.text`/`.data`:**
  las etiquetas de datos aparecen mezcladas con el código.
- En la vista completa hay cientos de líneas de `.cfi_*`, `.loc` y secciones `.debug_*`.

Las instrucciones vienen sin comprimir (`addi`, no `c.addi`): la extensión C
la aplica el **ensamblador** al codificar.

---

## 2. Diagnóstico del proyecto anterior

Repositorio: `dansecan25_compu_archi_found_2G7_2026/proyecto_2`.

### Errores que impiden reutilizar el núcleo

1. **Registros ABI mal leídos en silencio.** Los registros se leen con
   `int(partes[1][1:])` (`Simulador/cpu.py` y copias). Con salida de GodBolt,
   `a0` → x0, `s0` → x0, `t1` → x1, y `sp` revienta. Todo el código de GodBolt
   usa nombres ABI.
2. **PC y memoria no son de bytes.** El PC cuenta instrucciones (`PC += 1`,
   `jal` guarda `PC + 1`) y la memoria de datos cuenta celdas (`.word` y cada
   carácter de `.string` ocupan una celda). GodBolt calcula direcciones en bytes
   (`slli a1, a1, 2` + `lw a1, 0(a0)`, `lw a0, 4(a0)`): todos los accesos a arreglos fallan.
3. **Datos mal cargados.** Solo acepta `etiqueta: .word X` en una línea y toma
   el primer valor; GodBolt pone cada `.word` en su propia línea. Sin `.data`
   (vista filtrada) las etiquetas de datos se toman como etiquetas de código.
4. **ISA de 10 instrucciones como texto.** `instrucciones_validas = ["add", "sub", "addi", ...]`;
   no hay codificación binaria, ni M/A/F/D/C, ni pseudoinstrucciones.
5. **Cargador y semántica copiados en cada CPU** (`cpu.py`, `cpuUniciclo.py`,
   `cpuMulticiclo.py`, pipelines): cada error hay que corregirlo cuatro veces.
6. **Interfaz ↔ simulador por archivos de log** que se escriben en `Front/` y se
   vuelven a leer con regex; los `log*.txt` y `memoria_salida*.txt` están en el repo.
7. **Pipeline con etapas Fetch/Decode/RegisterFile/Execute/Store**, no IF/ID/EX/MEM/WB.
   **No hay adelantamiento implementado.** Las variantes con predicción de saltos
   no se piden y por la regla de la defensa deben desaparecer.
8. **Latencias en ciclos por etapa** (`Execute: 2`), no tiempo por elemento de hardware.
9. **Falta:** historial 10 × 2 de métricas, modo "ejecutar hasta un riesgo".
10. Código que no se puede justificar en la defensa: `simulador.py` ejecuta un
    programa al importarse, `main.py` con programas fijos según `codigo_pruebas`,
    `print` de depuración en las etapas, `sys.path.insert`, README que apunta a
    `PROCESSOR_VIEW_GUIDE.md` (no existe).
11. Git: se usó `main`/`develop`; la especificación pide `master`/`development`.

### Qué sí se migra

| Del proyecto anterior | A | Cuándo |
|---|---|---|
| `Front/processor_components.py` (bloques y cables) | `interfaz/componentes_graficos.py` | **Hecho en la base** (limpio, sin código muerto) |
| Diagrama de `Front/vista_uniciclo.py` | `interfaz/vista_uniciclo.py` | D5 (Daniel) |
| Diagrama y FSM de `Front/vista_multiciclo.py` | `interfaz/vista_multiciclo.py` | D6 (Daniel) |
| Diseño de ventana y paleta oscura de `Front/mainMenu.py` | `interfaz/app.py` | D10 (Daniel) |
| Programas de riesgos de `Simulador/main.py` | `ejemplos/riesgos_*.s` (con nombres ABI) | Y8 (Yherland) |
| Notas de latencias de `latencias_config.py` | `constants/latencias.py` (en ps, con referencias) | D7 (Daniel) |

---

## 3. Decisiones de arquitectura (ya aplicadas en la base)

1. **Python 3 + tkinter**, como el semestre anterior. Sin dependencias externas.
2. **Ensamblador real en dos pasadas.** El preprocesador (hecho) separa texto y
   datos en ambas vistas de GodBolt. La segunda pasada expande pseudoinstrucciones,
   resuelve `%hi/%lo`, **codifica a binario según la greencard** y comprime a 16 bits
   cuando la extensión C lo permite.
3. **Un solo espacio de direcciones por bytes, little-endian.** Texto desde `0x0`,
   datos después (alineados a 16) y la pila al tope (`sp` inicial). La vista de memoria
   muestra desde 0 hasta la última celda escrita (`Memoria.ultima_direccion`).
4. **Fin del programa sin modificar el código del profesor:** `ra` arranca en
   `DIRECCION_FIN`; cuando `main` hace `ret`, el procesador termina.
5. **`Instruccion` es el contrato.** Ningún procesador vuelve a leer texto.
   `fuentes`/`destino` (con banco `x`/`f`) alimentan la unidad de riesgos.
6. **Semántica una sola vez** (`simulador/isa/semantica.py`): cada extensión
   registra sus instrucciones; los cuatro procesadores la llaman en EX.
7. **`Procesador` base**: cada modelo implementa solo `_ciclo()`. `paso()` es el
   modo paso a paso; `ejecutar_hasta()` cubre "ejecución completa" y "detener al
   encontrar un riesgo"; el modo a ritmo es `paso()` con un temporizador en la interfaz.
8. **Tiempo en picosegundos por elemento de hardware** (`constants/latencias.py`): el periodo
   de reloj se deriva de la ruta más lenta de cada modelo, así "el ciclo puede durar
   más con riesgo contra el que no tiene" (punto 10).

### Contratos entre los dos (no cambiarlos sin avisar)

```text
preprocesar(fuente: str) -> ProgramaFuente                 hecho
ensamblar(fuente: str) -> Programa                          hecho (RV32I/M)
semantica.calcular(ins, a, b, c) -> int                     cada extensión registra lo suyo
Procesador.cargar(programa) / paso() -> Instantanea         base hecha
Procesador.ejecutar_hasta(condicion) -> Instantanea | None  base hecha
Instantanea: ciclo, tiempo_ps, pc, registros, registros_f,
             etapas{IF..WB}, unidades_activas, eventos      base hecha
Metricas: ciclos, instrucciones, tiempo_ps, stalls,
          flushes, adelantamientos, cpi                     base hecha
```

Nombres de `unidades_activas` (para que los diagramas coincidan):
`pc`, `memoria_instrucciones`, `control`, `banco_registros`, `extensor_signo`,
`alu`, `mul_div`, `fpu`, `memoria_datos`, `sumador_pc`, `sumador_salto`,
`mux_alu`, `mux_wb`, `mux_pc`, `unidad_riesgos`, `unidad_adelantamiento`.

---

## 4. División de tareas

Daniel tiene **uniciclo y multiciclo** (y el ensamblador, que los necesita
primero) y la interfaz principal. Yherland tiene **los dos segmentados** y su vista.
La semántica de la ISA se reparte **por extensión** para que cada quien
trabaje en archivos distintos y no haya conflictos de merge.

### Base (Daniel, hoy 24/11) — rama `feature/base-proyecto`

Ya está escrita y probada (24 pruebas). Se sube en commits pequeños:

1. `docs: especificación v7, greencard y estructura del proyecto_2`
2. `nucleo: banco de registros con nombres ABI de la greencard`
3. `nucleo: memoria direccionable por byte little-endian`
4. `isa: instrucción decodificada y tabla de semántica compartida`
5. `isa: preprocesador para la salida de GodBolt (vista filtrada y completa)`
6. `procesadores: clase base, instantánea y métricas`
7. `interfaz: migrar bloques y cables del diagrama del proyecto anterior`
8. `latencias: valores base por elemento de hardware`

Merge a `development` → Yherland ya puede crear su rama.

### Daniel

**Avance (26/11):** D1 (RV32I/M), D2 y D3 hechos y validados contra 95 codificaciones
reales de clang; D5 hecho en su lógica (`procesadores/uniciclo.py`, ejecuta programas de
GodBolt de punta a punta). D6 hecho en su lógica (`procesadores/multiciclo.py`: FSM por
clase, registros internos y unidades largas de varios ciclos; mismo resultado que el uniciclo
en los programas de GodBolt). D4 tiene los puntos de enganche en `isa/compresion.py`.
Falta en D1: F, D, A y Zicsr en `constants/isa.py`. D5 y D6 completos (27/11): diagrama de la ruta de datos compartido (`interfaz/diagrama_ruta_datos.py`,
el multiciclo le agrega IR/A/B/ALUOut/MDR), FSM derivada de `FASES_POR_CLASE` (`interfaz/diagrama_fsm.py`)
y vistas con la disposición del proyecto anterior (`interfaz/vistas.py`).

**Avance (28/11):** interfaz de uniciclo y multiciclo migrada completa: "◀ Atrás" (la sesión repite
los pasos menos uno), números de línea en el editor, aviso de código sin ensamblar, letras de los
diagramas que escalan con el dibujo y tabla de memoria incremental. Lo único pendiente de la parte
de Daniel: correr código C.

**Avance (29/11): código C completo.** Por pedido del grupo, Daniel hizo también Y3, Y4 y Y9:
  * D1/D2: F, D, A y Zicsr en `constants/isa.py`; decodificador por máscara y patrón; modo de
    redondeo opcional, sufijos `.aq/.rl`, CSR por nombre, pseudoinstrucciones de F/D/Zicsr,
    alias de símbolos (`x = .L_MergedGlobals+8`, `.set`), `.comm` y bloques sin definir de la
    vista filtrada.
  * D4: extensión C completa (`isa/compresion.py`), con relajación de saltos y mnemónicos `c.*`.
  * Y3/Y4: `isa/punto_flotante.py` (IEEE 754 exacto con Fraction: 5 modos, NaN-boxing, fflags,
    fmadd con un redondeo), `isa/rv32fd.py`, `isa/rv32a.py`, `isa/zicsr.py`, `nucleo/csr.py`.
  * Biblioteca de C mínima en ensamblador (`isa/biblioteca_c.s`): memcpy, memset, __divdi3...
  * D9: `tests/test_godbolt.py`, 26 programas de GodBolt (-O0/-O2) comparados contra QEMU.
  * Y9: `ejemplos/riesgos_{datos,carga_uso,control,flotantes}.s` con `tests/test_ejemplos_riesgos.py`.
  * Los segmentados recibieron el cambio mínimo para lo nuevo: tercer operando (rs3), bancos x/f
    en el adelantamiento (antes x5 y f5 se confundían y un double se recortaba a 32 bits) y las
    atómicas tratadas como cargas en la unidad de riesgos.
D7 hecho (v2): latencias realistas en `constants/latencias.py`, unidades largas de varios ciclos en EX también en los segmentados y mux de forwarding que alarga su reloj. Pendiente de Y8: la tabla ciclo × etapa. El diagrama del pipeline ya está (lo hizo Daniel): `interfaz/diagrama_segmentado.py`, con registros de segmentación, unidad de riesgos y de adelantamiento, y la instrucción de cada etapa.

**Reasignación (26/11):** la ventana principal y las métricas (antes Y1 y Y2) pasan a
Daniel como D10 y D11; Yherland se queda con los segmentados, su vista y F/D/A/Zicsr.
Base de D10/D11 y D8 hecha: `interfaz/app.py`, `interfaz/sesion.py` (lógica sin tkinter,
probada), `interfaz/panel_procesador.py`, `interfaz/vista_estado.py`, `main.py`.

| ID | Tarea | Archivos | Depende de |
|---|---|---|---|
| D1 | Ensamblador, 2.ª pasada: pseudoinstrucciones (`li`, `mv`, `not`, `neg`, `j`, `jr`, `ret`, `call`, `tail`, `nop`, `seqz`, `snez`, `sltz`, `sgtz`, `beqz`, `bnez`, `blez`, `bgez`, `bltz`, `bgtz`, `bgt`, `ble`, `bgtu`, `bleu`, `la`, `lla`, `fmv.*`, `fneg.*`, `fabs.*`, `frflags`, `fsflags`, `frrm`, `fsrm`, `csrr`, `csrw`…), `%hi`/`%lo`/`%pcrel_hi`/`%pcrel_lo`, codificación R/I/S/B/U/J/R4, entrada en `main` | `isa/ensamblador.py`, `isa/codificacion.py` | base |
| D2 | Decodificador binario → `Instruccion` (con `fuentes`/`destino`); validar codificaciones contra las herramientas de la tarea 2 | `isa/decodificador.py` | D1 |
| D3 | Semántica RV32I + RV32M + Zifencei | `isa/rv32i.py`, `isa/rv32m.py` | base |
| D4 | Extensión C: comprimir al codificar, expandir al decodificar, PC + 2 | `isa/compresion.py` | D1, D2 |
| D5 | **Uniciclo** + su diagrama (migrar `vista_uniciclo`) | `procesadores/uniciclo.py`, `interfaz/vista_uniciclo.py` | D2, D3 |
| D6 | **Multiciclo** (FSM IF→ID→EX→MEM→WB, ciclos por clase) + diagrama y FSM | `procesadores/multiciclo.py`, `interfaz/vista_multiciclo.py` | D5 |
| D7 | Latencias de **todas** las unidades (incl. mul/div/FPU) con referencias del estado del arte | `constants/latencias.py` | — |
| D8 | Widgets de registros (x y f, con nombre ABI) y de memoria (0 → última celda) | `interfaz/vista_estado.py` | base |
| D10 | Ventana principal: editor (pegar o abrir `.s`), errores con número de línea, selector de **dos** procesadores, controles: paso, a ritmo (slider), todo, **hasta evento** (combo con `EVENTOS`) | `interfaz/app.py`, `interfaz/sesion.py`, `main.py` | base |
| D11 | Métricas en dos columnas (ciclos, CPI, tiempo total, stalls/flushes/adelantamientos) + **historial de las últimas 10 ejecuciones × 2** | `interfaz/panel_procesador.py`, `interfaz/app.py` | D10 |
| D9 | Arnés de validación: compila programas C en GodBolt y compara el resultado final de los 4 procesadores | `tests/test_godbolt.py`, `ejemplos/` | D5 |

### Yherland

| ID | Tarea | Archivos | Depende de |
|---|---|---|---|
| Y3 | ~~Semántica RV32F + RV32D~~ (hecho por Daniel, avance 29/11) | `isa/punto_flotante.py`, `isa/rv32fd.py` | base |
| Y4 | ~~Semántica RV32A + Zicsr~~ (hecho por Daniel, avance 29/11) | `isa/rv32a.py`, `isa/zicsr.py` | base |
| Y5 | Núcleo segmentado común: IF/ID/EX/MEM/WB, registros de segmentación, salto resuelto en EX, flush | `procesadores/segmentado.py` | base (+ D2/D3 para correr programas reales) |
| Y6 | **Segmentado con stalls**: detección de RAW (enteros y flotantes) y de control → burbujas | `procesadores/segmentado_stalls.py` | Y5 |
| Y7 | **Segmentado con unidad de riesgos y adelantamiento**: EX/MEM→EX, MEM/WB→EX, load-use = 1 stall | `procesadores/segmentado_adelantamiento.py` | Y5 |
| Y8 | Diagrama del pipeline + tabla ciclo × etapa con la instrucción en cada etapa; resaltar eventos | `interfaz/vista_segmentado.py` | Y5 |
| Y9 | ~~Ejemplos de riesgos~~ (hecho por Daniel, avance 29/11) | `ejemplos/riesgos_*.s` | Y6, Y7 |

### Entregables compartidos

| Entregable | Responsable | Nota |
|---|---|---|
| Mockups de ventanas | Daniel (D10), revisa Yherland | **Atrasado** (era semana 1): hacerlo el 25/11, validar con el profesor |
| Diagrama general (usuario → módulos) | Daniel | Basado en la sección 3 de este plan |
| Bitácora en Overleaf (15 %) | Ambos, **cada día** | Entrada propia por día; nunca más de 2 días después |
| Propuesta de investigación (15 %) | Secciones 1–2: Daniel · 3–4: Yherland · 5: ambos | Sin código fuente; pseudocódigo o diagramas |
| Revisión cruzada | Ambos | Cada merge a `development` lo revisa el otro (evidencia de trabajo en equipo) |

---

## 5. Cronograma (9 días)

| Día | Daniel | Yherland |
|---|---|---|
| **Mar 24/11** | Base (8 commits) → merge a `development` | Clonar, instalar `python3-tk`, leer la base, rama `feature/segmentado` |
| **Mié 25/11** | D1: pseudoinstrucciones + RV32I/M a binario | Y3: F/D |
| **Jue 26/11** | D1: `%hi/%lo`, F/D/A a binario · D3 | Y3: F/D · Y4 inicio |
| **Vie 27/11** | D2: decodificador · D3 terminado | Y4: A + Zicsr |
| **Sáb 28/11** | D5: uniciclo + diagrama | Y5: núcleo segmentado |
| **Dom 29/11** | D4: extensión C · D8 | Y6: stalls |
| **Lun 30/11** | D6: multiciclo + FSM | Y7: adelantamiento |
| **Mar 1/12** | D7: latencias con referencias · D9 | Y8: vista del pipeline · Y9: ejemplos |
| **Mié 2/12** | Prueba con programas C nuevos de GodBolt; corregir | Integración de los dos procesadores simultáneos; corregir |
| **Jue 3/12** | `development` → `master`, tag `proyecto2-v1.0`; ensayo de defensa (cada uno explica el código del otro) | Ídem |

Propuesta de investigación y diagrama general: en paralelo del 29/11 al 2/12.

---

## 6. Flujo de Git (sección 2 de la especificación)

```bash
# Una sola vez (Daniel, antes del primer commit): la rama por defecto es 'main'
git branch -m main master
git commit ...                                   # commit inicial en master
git push -u origin master
git switch -c development && git push -u origin development

# Por cada tarea (ambos)
git switch development && git pull
git switch -c feature/<tarea>                    # p. ej. feature/ensamblador-pseudo
# ...commits pequeños...
git push -u origin feature/<tarea>               # PR a development, revisa el otro

# Al final (3/12)
git switch master && git merge --no-ff development
git tag -a proyecto2-v1.0 -m "Proyecto Grupal 2" && git push --follow-tags
```

- Repositorio **privado**, acceso a `compu-archi-found-2S2026`.
- Todo el proyecto vive en `proyecto_2/`.
- **Ritmo:** cada quien hace varios commits pequeños **todos los días**, cada uno con
  sus pruebas pasando. Un commit = un paso que se puede explicar en una frase.
- La regla de la defensa (cualquier línea se borra si no se justifica) significa que
  **cada uno debe entender también el código del otro**: el PR de revisión cruzada
  es el momento de preguntar.

---

## 7. Riesgos del plan

| Riesgo | Mitigación |
|---|---|
| RV32GC es grande (~200 instrucciones con C) | Prioridad: lo que emite clang. I+M primero (D3), luego F/D (Y3), A/Zicsr al final; `semantica.soportadas()` permite reportar faltantes |
| Llamadas a biblioteca (`printf`, `malloc`) en el C del profesor | Preguntarle al profesor **esta semana** si las usará; si sí, simular `ecall` mínimos |
| Yherland espera el decodificador para correr programas reales | Y3/Y4 no dependen de él; Y5 se prueba con `Instruccion` construidas a mano |
| Periodo uniciclo dominado por `div`/`fdiv` | Documentarlo en la bitácora y comparar contra multiciclo en la defensa |
| Sin `python3-tk` no se puede abrir la interfaz | `sudo apt install python3-tk`; el simulador y sus pruebas no dependen de tkinter |
