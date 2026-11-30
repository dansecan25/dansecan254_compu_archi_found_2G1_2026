main:
        addi    sp, sp, -416
        sw      ra, 412(sp)
        sw      s0, 408(sp)
        addi    a0, sp, 8
        li      a2, 400
        li      a1, 0
        addi    s0, sp, 8
        call    memset
        li      a0, 0
        lui     a1, 2
        addi    a1, a1, -1107
        li      a2, 37
        li      a3, 100
.LBB0_1:
        mul     a4, a0, a0
        addi    a0, a0, 1
        mul     a5, a4, a1
        srli    a5, a5, 18
        mul     a5, a5, a2
        sub     a4, a4, a5
        slli    a4, a4, 16
        srli    a4, a4, 16
        sw      a4, 0(s0)
        addi    s0, s0, 4
        bne     a0, a3, .LBB0_1
        li      a0, 0
        addi    a1, sp, 8
        addi    a2, sp, 408
.LBB0_3:
        lw      a3, 0(a1)
        addi    a1, a1, 4
        add     a0, a0, a3
        bne     a1, a2, .LBB0_3
        lui     a1, %hi(resultado)
        addi    a1, a1, %lo(resultado)
        li      a2, 18
        li      a3, 117
        sw      a0, 0(a1)
        sw      a2, 4(a1)
        sw      a3, 8(a1)
        lw      ra, 412(sp)
        lw      s0, 408(sp)
        addi    sp, sp, 416
        ret

resultado:
        .zero   12

