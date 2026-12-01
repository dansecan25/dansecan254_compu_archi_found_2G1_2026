fib:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        lw      a1, 20(sp)
        li      a0, 1
        blt     a0, a1, .LBB0_2
        j       .LBB0_1
.LBB0_1:
        lw      a0, 20(sp)
        sw      a0, 16(sp)
        j       .LBB0_3
.LBB0_2:
        lw      a0, 20(sp)
        addi    a0, a0, -1
        call    fib
        sw      a0, 12(sp)
        lw      a0, 20(sp)
        addi    a0, a0, -2
        call    fib
        mv      a1, a0
        lw      a0, 12(sp)
        add     a0, a0, a1
        sw      a0, 16(sp)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 16(sp)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

buscar:
        addi    sp, sp, -48
        sw      ra, 44(sp)
        sw      s0, 40(sp)
        addi    s0, sp, 48
        sw      a0, 32(sp)
        sw      a1, 28(sp)
        sw      a2, 24(sp)
        sw      a3, 20(sp)
        lw      a1, 28(sp)
        lw      a0, 24(sp)
        bge     a0, a1, .LBB1_2
        j       .LBB1_1
.LBB1_1:
        li      a0, -1
        sw      a0, 36(sp)
        j       .LBB1_8
.LBB1_2:
        lw      a0, 28(sp)
        lw      a1, 24(sp)
        add     a0, a0, a1
        srli    a1, a0, 31
        add     a0, a0, a1
        srai    a0, a0, 1
        sw      a0, 16(sp)
        lw      a0, 32(sp)
        lw      a1, 16(sp)
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a0, 0(a0)
        lw      a1, 20(sp)
        bne     a0, a1, .LBB1_4
        j       .LBB1_3
.LBB1_3:
        lw      a0, 16(sp)
        sw      a0, 36(sp)
        j       .LBB1_8
.LBB1_4:
        lw      a0, 32(sp)
        lw      a1, 16(sp)
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a0, 0(a0)
        lw      a1, 20(sp)
        bge     a0, a1, .LBB1_6
        j       .LBB1_5
.LBB1_5:
        lw      a0, 32(sp)
        lw      a1, 16(sp)
        addi    a1, a1, 1
        lw      a2, 24(sp)
        lw      a3, 20(sp)
        call    buscar
        sw      a0, 12(sp)
        j       .LBB1_7
.LBB1_6:
        lw      a0, 32(sp)
        lw      a1, 28(sp)
        lw      a2, 16(sp)
        addi    a2, a2, -1
        lw      a3, 20(sp)
        call    buscar
        sw      a0, 12(sp)
        j       .LBB1_7
.LBB1_7:
        lw      a0, 12(sp)
        sw      a0, 36(sp)
        j       .LBB1_8
.LBB1_8:
        lw      a0, 36(sp)
        lw      ra, 44(sp)
        lw      s0, 40(sp)
        addi    sp, sp, 48
        ret

mcd:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        lw      a0, 16(sp)
        beqz    a0, .LBB2_2
        j       .LBB2_1
.LBB2_1:
        lw      a0, 16(sp)
        lw      a1, 20(sp)
        remu    a1, a1, a0
        call    mcd
        sw      a0, 12(sp)
        j       .LBB2_3
.LBB2_2:
        lw      a0, 20(sp)
        sw      a0, 12(sp)
        j       .LBB2_3
.LBB2_3:
        lw      a0, 12(sp)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

main:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        li      a0, 0
        sw      a0, 20(sp)
        sw      a0, 16(sp)
        j       .LBB3_1
.LBB3_1:
        lw      a1, 16(sp)
        li      a0, 14
        blt     a0, a1, .LBB3_4
        j       .LBB3_2
.LBB3_2:
        lw      a0, 16(sp)
        call    fib
        lw      a1, 16(sp)
        slli    a2, a1, 2
        lui     a1, %hi(fibs)
        addi    a1, a1, %lo(fibs)
        add     a1, a1, a2
        sw      a0, 0(a1)
        j       .LBB3_3
.LBB3_3:
        lw      a0, 16(sp)
        addi    a0, a0, 1
        sw      a0, 16(sp)
        j       .LBB3_1
.LBB3_4:
        lui     a0, %hi(ordenados)
        addi    a0, a0, %lo(ordenados)
        sw      a0, 8(sp)
        li      a1, 0
        sw      a1, 0(sp)
        li      a2, 9
        sw      a2, 4(sp)
        li      a3, 13
        call    buscar
        lw      a1, 0(sp)
        lw      a2, 4(sp)
        mv      a3, a0
        lw      a0, 8(sp)
        lui     a4, %hi(busquedas)
        addi    a4, a4, %lo(busquedas)
        sw      a4, 12(sp)
        sw      a3, 0(a4)
        li      a3, 4
        call    buscar
        lw      a1, 0(sp)
        lw      a2, 4(sp)
        lw      a4, 12(sp)
        mv      a3, a0
        lw      a0, 8(sp)
        sw      a3, 4(a4)
        li      a3, 29
        call    buscar
        lw      a1, 12(sp)
        sw      a0, 8(a1)
        li      a0, 1071
        li      a1, 462
        call    mcd
        lw      a1, 12(sp)
        li      a2, 1000
        mul     a0, a0, a2
        addi    a0, a0, -32
        sw      a0, 12(a1)
        lui     a0, %hi(fibs)
        addi    a0, a0, %lo(fibs)
        lw      a0, 56(a0)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

ordenados:
        .word   2
        .word   3
        .word   5
        .word   7
        .word   11
        .word   13
        .word   17
        .word   19
        .word   23
        .word   29

fibs:
        .zero   60

busquedas:
        .zero   16

