promedio:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        fcvt.d.w        fa5, zero
        fsd     fa5, 8(sp)
        li      a0, 0
        sw      a0, 4(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a0, 4(sp)
        lw      a1, 16(sp)
        bge     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a0, 20(sp)
        lw      a1, 4(sp)
        slli    a1, a1, 3
        add     a0, a0, a1
        fld     fa4, 0(a0)
        fld     fa5, 8(sp)
        fadd.d  fa5, fa5, fa4
        fsd     fa5, 8(sp)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 4(sp)
        addi    a0, a0, 1
        sw      a0, 4(sp)
        j       .LBB0_1
.LBB0_4:
        fld     fa5, 8(sp)
        lw      a0, 16(sp)
        fcvt.d.w        fa4, a0
        fdiv.d  fa0, fa5, fa4
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

.LCPI1_0:
        .quad   0x4008000000000000
.LCPI1_1:
        .quad   0xc004000000000000
.LCPI1_2:
        .quad   0x3ff0000000000000
polinomio:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        addi    s0, sp, 16
        fsd     fa0, 0(sp)
        fld     fa4, 0(sp)
        lui     a0, %hi(.LCPI1_0)
        fld     fa5, %lo(.LCPI1_0)(a0)
        fmul.d  fa5, fa4, fa5
        lui     a0, %hi(.LCPI1_1)
        fld     fa3, %lo(.LCPI1_1)(a0)
        fmul.d  fa3, fa4, fa3
        fmadd.d fa5, fa5, fa4, fa3
        lui     a0, %hi(.LCPI1_2)
        fld     fa4, %lo(.LCPI1_2)(a0)
        fadd.d  fa0, fa5, fa4
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        addi    sp, sp, 16
        ret

.LCPI2_0:
        .quad   0x401f000000000000
.LCPI2_1:
        .quad   0x4008000000000000
.LCPI2_2:
        .quad   0x4059000000000000
main:
        addi    sp, sp, -48
        sw      ra, 44(sp)
        sw      s0, 40(sp)
        addi    s0, sp, 48
        li      a0, 0
        sw      a0, 20(sp)
        sw      a0, 36(sp)
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        sw      a0, 12(sp)
        li      a1, 6
        call    promedio
        lw      a0, 12(sp)
        lui     a1, %hi(resultados)
        addi    a1, a1, %lo(resultados)
        sw      a1, 16(sp)
        fsd     fa0, 0(a1)
        fld     fa0, 24(a0)
        call    polinomio
        lw      a0, 12(sp)
        lw      a1, 16(sp)
        fsd     fa0, 8(a1)
        fld     fa0, 16(a0)
        call    sqrt
        lw      a2, 12(sp)
        lw      a1, 16(sp)
        lw      a0, 20(sp)
        fsd     fa0, 16(a1)
        fld     fa5, 0(a2)
        lui     a3, %hi(escalas)
        addi    a3, a3, %lo(escalas)
        flw     fa4, 4(a3)
        fcvt.d.s        fa4, fa4
        fmul.d  fa5, fa5, fa4
        fsd     fa5, 24(a1)
        fld     fa5, 8(a2)
        fld     fa4, 40(a2)
        flt.d   a3, fa5, fa4
        fcvt.d.w        fa5, a3
        fld     fa3, 32(a2)
        lui     a3, %hi(.LCPI2_0)
        fld     fa4, %lo(.LCPI2_0)(a3)
        fle.d   a3, fa4, fa3
        fcvt.d.w        fa4, a3
        fadd.d  fa5, fa5, fa4
        fsd     fa5, 32(a1)
        fld     fa5, 16(a2)
        lui     a3, %hi(.LCPI2_1)
        fld     fa4, %lo(.LCPI2_1)(a3)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 40(a1)
        fld     fa4, 32(a2)
        fld     fa5, 8(a2)
        fabs.d  fa5, fa5
        fsub.d  fa5, fa5, fa4
        fsd     fa5, 48(a1)
        fld     fa5, 0(a2)
        fld     fa4, 40(a2)
        fmin.d  fa5, fa5, fa4
        fsd     fa5, 56(a1)
        sw      a0, 32(sp)
        j       .LBB2_1
.LBB2_1:
        lw      a1, 32(sp)
        li      a0, 3
        blt     a0, a1, .LBB2_4
        j       .LBB2_2
.LBB2_2:
        lw      a0, 32(sp)
        slli    a1, a0, 2
        lui     a0, %hi(escalas)
        addi    a0, a0, %lo(escalas)
        add     a0, a0, a1
        flw     fa5, 0(a0)
        lui     a0, 258048
        fmv.w.x fa4, a0
        fmadd.s fa5, fa5, fa5, fa4
        lui     a0, %hi(resultados_f)
        addi    a0, a0, %lo(resultados_f)
        add     a0, a0, a1
        fsw     fa5, 0(a0)
        j       .LBB2_3
.LBB2_3:
        lw      a0, 32(sp)
        addi    a0, a0, 1
        sw      a0, 32(sp)
        j       .LBB2_1
.LBB2_4:
        li      a0, 0
        sw      a0, 28(sp)
        j       .LBB2_5
.LBB2_5:
        lw      a1, 28(sp)
        li      a0, 5
        blt     a0, a1, .LBB2_8
        j       .LBB2_6
.LBB2_6:
        lw      a1, 28(sp)
        slli    a2, a1, 3
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        add     a0, a0, a2
        fld     fa5, 0(a0)
        lui     a0, %hi(.LCPI2_1)
        fld     fa4, %lo(.LCPI2_1)(a0)
        fmul.d  fa5, fa5, fa4
        fcvt.w.d        a0, fa5, rtz
        slli    a2, a1, 2
        lui     a1, %hi(enteros)
        addi    a1, a1, %lo(enteros)
        add     a1, a1, a2
        sw      a0, 0(a1)
        j       .LBB2_7
.LBB2_7:
        lw      a0, 28(sp)
        addi    a0, a0, 1
        sw      a0, 28(sp)
        j       .LBB2_5
.LBB2_8:
        lui     a0, %hi(escalas)
        addi    a0, a0, %lo(escalas)
        flw     fa5, 12(a0)
        fcvt.wu.s       a0, fa5, rtz
        sw      a0, 24(sp)
        lui     a0, %hi(resultados)
        fld     fa5, %lo(resultados)(a0)
        lui     a0, %hi(.LCPI2_2)
        fld     fa4, %lo(.LCPI2_2)(a0)
        fmul.d  fa5, fa5, fa4
        fcvt.w.d        a0, fa5, rtz
        lw      a1, 24(sp)
        add     a0, a0, a1
        lw      ra, 44(sp)
        lw      s0, 40(sp)
        addi    sp, sp, 48
        ret

datos:
        .quad   0x400c000000000000
        .quad   0xbff4000000000000
        .quad   0x4024000000000000
        .quad   0x3fb999999999999a
        .quad   0x401f000000000000
        .quad   0xc004000000000000

escalas:
        .word   0x3fc00000
        .word   0x3e99999a
        .word   0xc0000000
        .word   0x42c88000

resultados:
        .zero   64

resultados_f:
        .zero   16

enteros:
        .zero   24

