# Riesgo de control: los dos segmentados resuelven el salto en EX.
#
# Mientras beq/bne/jal llega a EX, IF e ID ya buscaron las dos instrucciones
# siguientes. Si el salto se toma, esas dos se descartan (flush) y se pierden
# 2 ciclos; si no se toma, siguen sin pérdida. Ninguno de los dos predice,
# así que el bucle paga el flush en cada vuelta en ambos procesadores.
# Pruebe "Hasta evento" con 'riesgo_control' o 'flush'.
main:
        addi    sp, sp, -16         # main llama a otra función: guarda ra
        sw      ra, 12(sp)
        li      a0, 0               # suma
        li      t0, 5               # contador
ciclo:
        add     a0, a0, t0
        addi    t0, t0, -1
        bnez    t0, ciclo           # tomado 4 veces: flush
        call    doble               # jal: siempre se toma
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret                         # jalr: también se resuelve en EX

doble:
        add     a0, a0, a0
        ret
