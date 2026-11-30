fib:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        li      s0, 0
        li      a1, 2
        blt     a0, a1, .LBB0_3
        li      s1, 3
.LBB0_2:
        mv      s2, a0
        addi    a0, a0, -1
        call    fib
        mv      a1, a0
        addi    a0, s2, -2
        add     s0, s0, a1
        bltu    s1, s2, .LBB0_2
.LBB0_3:
        add     a0, a0, s0
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        lw      s1, 4(sp)
        lw      s2, 0(sp)
        addi    sp, sp, 16
        ret

buscar:
        mv      a4, a0
        li      a0, -1
        bge     a2, a1, .LBB1_2
.LBB1_1:
        ret
.LBB1_2:
        add     a5, a2, a1
        srli    a6, a5, 31
        add     a5, a5, a6
        srai    a5, a5, 1
        slli    a6, a5, 2
        add     a6, a6, a4
        lw      a6, 0(a6)
        beq     a6, a3, .LBB1_6
        blt     a6, a3, .LBB1_5
        addi    a2, a5, -1
        blt     a1, a5, .LBB1_2
        j       .LBB1_1
.LBB1_5:
        addi    a1, a5, 1
        blt     a5, a2, .LBB1_2
        j       .LBB1_1
.LBB1_6:
        mv      a0, a5
        ret

mcd:
        beqz    a1, .LBB2_2
.LBB2_1:
        mv      a2, a0
        mv      a0, a1
        remu    a1, a2, a1
        bnez    a1, .LBB2_1
.LBB2_2:
        ret

main:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        li      a0, 0
        call    fib
        lui     s0, %hi(.L_MergedGlobals)
        addi    s0, s0, %lo(.L_MergedGlobals)
        sw      a0, 16(s0)
        li      a0, 1
        call    fib
        sw      a0, 20(s0)
        li      a0, 2
        call    fib
        sw      a0, 24(s0)
        li      a0, 3
        call    fib
        sw      a0, 28(s0)
        li      a0, 4
        call    fib
        sw      a0, 32(s0)
        li      a0, 5
        call    fib
        sw      a0, 36(s0)
        li      a0, 6
        call    fib
        sw      a0, 40(s0)
        li      a0, 7
        call    fib
        sw      a0, 44(s0)
        li      a0, 8
        call    fib
        sw      a0, 48(s0)
        li      a0, 9
        li      s1, 9
        call    fib
        sw      a0, 52(s0)
        li      a0, 10
        call    fib
        sw      a0, 56(s0)
        li      a0, 11
        call    fib
        sw      a0, 60(s0)
        li      a0, 12
        li      s2, 12
        call    fib
        sw      a0, 64(s0)
        li      a0, 13
        li      s3, 13
        call    fib
        sw      a0, 68(s0)
        li      a0, 14
        call    fib
        li      a2, 0
        sw      a0, 72(s0)
        lui     a1, %hi(ordenados)
        addi    a1, a1, %lo(ordenados)
.LBB3_1:
        add     a3, s1, a2
        srli    a4, a3, 31
        add     a3, a3, a4
        srai    a4, a3, 1
        slli    a3, a4, 2
        add     a3, a3, a1
        lw      a3, 0(a3)
        beq     a3, s3, .LBB3_6
        bge     s2, a3, .LBB3_4
        addi    s1, a4, -1
        blt     a2, a4, .LBB3_1
        j       .LBB3_5
.LBB3_4:
        addi    a2, a4, 1
        blt     a4, s1, .LBB3_1
.LBB3_5:
        li      a4, -1
.LBB3_6:
        li      a2, 0
        lui     a5, %hi(.L_MergedGlobals)
        li      a3, 9
        sw      a4, %lo(.L_MergedGlobals)(a5)
        li      a4, 4
        li      a5, 3
.LBB3_7:
        add     a6, a3, a2
        srli    a7, a6, 31
        add     a6, a6, a7
        srai    a6, a6, 1
        slli    a7, a6, 2
        add     a7, a7, a1
        lw      a7, 0(a7)
        beq     a7, a4, .LBB3_12
        bge     a5, a7, .LBB3_10
        addi    a3, a6, -1
        blt     a2, a6, .LBB3_7
        j       .LBB3_11
.LBB3_10:
        addi    a2, a6, 1
        blt     a6, a3, .LBB3_7
.LBB3_11:
        li      a6, -1
.LBB3_12:
        li      a2, 0
        sw      a6, 4(s0)
        li      a4, 9
        li      a3, 29
        li      a5, 28
.LBB3_13:
        add     a6, a4, a2
        srli    a7, a6, 31
        add     a6, a6, a7
        srai    a6, a6, 1
        slli    a7, a6, 2
        add     a7, a7, a1
        lw      a7, 0(a7)
        beq     a7, a3, .LBB3_18
        bge     a5, a7, .LBB3_16
        addi    a4, a6, -1
        blt     a2, a6, .LBB3_13
        j       .LBB3_17
.LBB3_16:
        addi    a2, a6, 1
        blt     a6, a4, .LBB3_13
.LBB3_17:
        li      a6, -1
.LBB3_18:
        sw      a6, 8(s0)
        li      a1, 1071
        li      a2, 462
.LBB3_19:
        mv      a3, a1
        mv      a1, a2
        remu    a2, a3, a2
        bnez    a2, .LBB3_19
        li      a2, 1000
        mul     a1, a1, a2
        addi    a1, a1, -32
        sw      a1, 12(s0)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        lw      s1, 20(sp)
        lw      s2, 16(sp)
        lw      s3, 12(sp)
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

busquedas = .L_MergedGlobals
fibs = .L_MergedGlobals+16

