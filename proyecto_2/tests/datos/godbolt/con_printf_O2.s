main:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        lui     a0, %hi(.L.str)
        addi    a0, a0, %lo(.L.str)
        li      a1, 42
        call    printf
        li      a0, 0
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

.L.str:
        .asciz  "%d\n"

