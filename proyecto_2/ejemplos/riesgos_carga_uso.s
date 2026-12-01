# Riesgo de carga-uso: ni el adelantamiento lo resuelve del todo.
#
# El dato de lw existe recién al final de MEM, un ciclo después de que la
# siguiente instrucción lo necesita en EX:
#   * Segmentado con adelantamiento: 1 burbuja y luego MEM/WB -> EX.
#   * Segmentado con stalls: 2 burbujas (espera a WB).
# La segunda parte reordena las instrucciones como lo haría el compilador
# para que la instrucción independiente tape el hueco: el adelantamiento ya
# no necesita burbuja, el de stalls todavía sí.
main:
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        # Carga seguida de uso
        lw      t0, 0(a0)
        addi    t0, t0, 1
        sw      t0, 0(a0)
        # Lo mismo con una instrucción independiente en medio
        lw      t1, 4(a0)
        addi    t2, zero, 10
        add     t1, t1, t2
        sw      t1, 4(a0)
        ret

datos:
        .word   41
        .word   32
