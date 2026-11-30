# Riesgo de datos que el adelantamiento resuelve y el de stalls no
# (especificación, punto 7).
#
# Cada instrucción usa el resultado de la anterior (RAW). El resultado
# existe al final de EX, pero se escribe en el banco recién en WB:
#   * Segmentado con stalls: ID espera a que el productor llegue a WB,
#     2 burbujas por cada dependencia.
#   * Segmentado con adelantamiento: EX/MEM y MEM/WB llevan el dato
#     directo a la entrada de la ALU, sin burbujas.
# Pruebe "Hasta evento" con 'stall' en uno y 'adelantamiento' en el otro.
main:
        li      t0, 5
        add     t1, t0, t0          # usa t0 de la anterior
        sub     t2, t1, t0          # usa t1 (EX/MEM) y t0 (MEM/WB)
        slli    t3, t2, 2           # usa t2
        xor     a0, t3, t1          # usa t3
        or      a1, a0, t2          # usa a0
        ret
