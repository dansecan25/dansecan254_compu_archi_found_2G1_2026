# Compilation provided by Compiler Explorer at https://godbolt.org/
suma:
        blez    a1, .LBB0_4
        mv      a2, a0
        li      a0, 0
        slli    a1, a1, 2
        add     a1, a1, a2
.LBB0_2:
        lw      a3, 0(a2)
        addi    a2, a2, 4
        add     a0, a0, a3
        bne     a2, a1, .LBB0_2
        ret
.LBB0_4:
        li      a0, 0
        ret

ordenar:
        li      a2, 2
        blt     a1, a2, .LBB1_8
        li      a2, 0
        addi    a3, a1, -1
        slli    a1, a1, 2
        add     a1, a1, a0
        addi    a0, a0, 4
        j       .LBB1_3
.LBB1_2:
        addi    a2, a2, 1
        beq     a2, a3, .LBB1_8
.LBB1_3:
        bge     a2, a3, .LBB1_2
        slli    a4, a2, 2
        sub     a4, a1, a4
        mv      a5, a0
        j       .LBB1_6
.LBB1_5:
        addi    a5, a5, 4
        beq     a5, a4, .LBB1_2
.LBB1_6:
        lw      a6, -4(a5)
        lw      a7, 0(a5)
        bge     a7, a6, .LBB1_5
        sw      a7, -4(a5)
        sw      a6, 0(a5)
        j       .LBB1_5
.LBB1_8:
        ret

main:
        li      a1, 0
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        addi    a2, a0, 4
        li      a3, 7
        j       .LBB2_2
.LBB2_1:
        addi    a1, a1, 1
        beq     a1, a3, .LBB2_6
.LBB2_2:
        slli    a4, a1, 2
        sub     a4, a0, a4
        addi    a4, a4, 32
        mv      a5, a2
        j       .LBB2_4
.LBB2_3:
        addi    a5, a5, 4
        beq     a5, a4, .LBB2_1
.LBB2_4:
        lw      a6, -4(a5)
        lw      a7, 0(a5)
        bge     a7, a6, .LBB2_3
        sw      a7, -4(a5)
        sw      a6, 0(a5)
        j       .LBB2_3
.LBB2_6:
        li      a1, 0
        addi    a2, a0, 32
.LBB2_7:
        lw      a3, 0(a0)
        addi    a0, a0, 4
        add     a1, a1, a3
        bne     a0, a2, .LBB2_7
        slli    a0, a1, 1
        add     a0, a0, a1
        srli    a1, a0, 31
        lui     a2, 599186
        add     a0, a0, a1
        addi    a1, a2, 1171
        srai    a0, a0, 1
        lui     a2, %hi(datos)
        addi    a2, a2, %lo(datos)
        mulhsu  a1, a0, a1
        lw      a3, 0(a2)
        lw      a2, 28(a2)
        mul     a2, a2, a3
        srli    a3, a1, 31
        srai    a1, a1, 2
        add     a1, a1, a3
        add     a0, a0, a1
        slli    a1, a1, 3
        sub     a0, a0, a1
        sub     a0, a0, a2
        ret

datos:
        .word   5
        .word   3
        .word   8
        .word   1
        .word   9
        .word   2
        .word   7
        .word   4

