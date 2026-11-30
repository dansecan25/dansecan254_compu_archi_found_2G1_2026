main:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        addi    s0, sp, 16
        li      a0, 0
        sw      a0, 0(sp)
        sw      a0, 4(sp)
        lui     a0, %hi(.L.str)
        addi    a0, a0, %lo(.L.str)
        li      a1, 42
        call    printf
        lw      a0, 0(sp)
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        addi    sp, sp, 16
        ret

.L.str:
        .asciz  "%d\n"

