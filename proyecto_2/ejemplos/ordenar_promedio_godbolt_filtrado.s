# Compilation provided by Compiler Explorer at https://godbolt.org/
suma:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        li      a0, 0
        sw      a0, 12(sp)
        sw      a0, 8(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a0, 8(sp)
        lw      a1, 16(sp)
        bge     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a0, 20(sp)
        lw      a1, 8(sp)
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a1, 0(a0)
        lw      a0, 12(sp)
        add     a0, a0, a1
        sw      a0, 12(sp)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 8(sp)
        addi    a0, a0, 1
        sw      a0, 8(sp)
        j       .LBB0_1
.LBB0_4:
        lw      a0, 12(sp)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

ordenar:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        li      a0, 0
        sw      a0, 12(sp)
        j       .LBB1_1
.LBB1_1:
        lw      a0, 12(sp)
        lw      a1, 16(sp)
        addi    a1, a1, -1
        bge     a0, a1, .LBB1_10
        j       .LBB1_2
.LBB1_2:
        li      a0, 0
        sw      a0, 8(sp)
        j       .LBB1_3
.LBB1_3:
        lw      a0, 8(sp)
        lw      a2, 16(sp)
        lw      a1, 12(sp)
        not     a1, a1
        add     a1, a1, a2
        bge     a0, a1, .LBB1_8
        j       .LBB1_4
.LBB1_4:
        lw      a0, 20(sp)
        lw      a1, 8(sp)
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a1, 0(a0)
        lw      a0, 4(a0)
        bge     a0, a1, .LBB1_6
        j       .LBB1_5
.LBB1_5:
        lw      a0, 20(sp)
        lw      a1, 8(sp)
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a0, 0(a0)
        sw      a0, 4(sp)
        lw      a0, 20(sp)
        lw      a1, 8(sp)
        slli    a1, a1, 2
        add     a1, a1, a0
        lw      a0, 4(a1)
        sw      a0, 0(a1)
        lw      a0, 4(sp)
        lw      a2, 20(sp)
        lw      a1, 8(sp)
        slli    a1, a1, 2
        add     a1, a1, a2
        sw      a0, 4(a1)
        j       .LBB1_6
.LBB1_6:
        j       .LBB1_7
.LBB1_7:
        lw      a0, 8(sp)
        addi    a0, a0, 1
        sw      a0, 8(sp)
        j       .LBB1_3
.LBB1_8:
        j       .LBB1_9
.LBB1_9:
        lw      a0, 12(sp)
        addi    a0, a0, 1
        sw      a0, 12(sp)
        j       .LBB1_1
.LBB1_10:
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

.LCPI2_0:
        .quad   0x3fc0000000000000
main:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        li      a0, 0
        sw      a0, 20(sp)
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        sw      a0, 8(sp)
        li      a1, 8
        sw      a1, 12(sp)
        call    ordenar
        lw      a0, 8(sp)
        lw      a1, 12(sp)
        call    suma
        sw      a0, 16(sp)
        lw      a0, 16(sp)
        fcvt.d.w        fa5, a0
        lui     a0, %hi(.LCPI2_0)
        fld     fa4, %lo(.LCPI2_0)(a0)
        fmul.d  fa5, fa5, fa4
        lui     a0, %hi(escala)
        flw     fa4, %lo(escala)(a0)
        fcvt.d.s        fa4, fa4
        fmul.d  fa5, fa5, fa4
        lui     a0, %hi(promedio)
        fsd     fa5, %lo(promedio)(a0)
        lw      a1, 16(sp)
        slli    a0, a1, 1
        add     a0, a0, a1
        srli    a1, a0, 31
        add     a0, a0, a1
        srai    a0, a0, 1
        lui     a1, 599186
        addi    a1, a1, 1171
        mulhsu  a1, a0, a1
        srli    a2, a1, 31
        srai    a1, a1, 2
        add     a1, a1, a2
        slli    a2, a1, 3
        sub     a1, a1, a2
        add     a0, a0, a1
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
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

escala:
        .word   0x3fc00000

promedio:
        .quad   0x0000000000000000

