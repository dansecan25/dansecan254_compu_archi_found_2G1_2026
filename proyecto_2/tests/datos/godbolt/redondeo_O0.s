.LCPI0_0:
        .quad   0x3ff0000000000000
.LCPI0_1:
        .quad   0x4008000000000000
main:
        addi    sp, sp, -64
        sw      ra, 60(sp)
        sw      s0, 56(sp)
        addi    s0, sp, 64
        li      a0, 0
        sw      a0, 52(sp)
        lui     a1, %hi(.LCPI0_0)
        fld     fa5, %lo(.LCPI0_0)(a1)
        fsd     fa5, 40(sp)
        lui     a1, %hi(.LCPI0_1)
        fld     fa5, %lo(.LCPI0_1)(a1)
        fsd     fa5, 32(sp)
        lui     a1, 262144
        sw      a1, 28(sp)
        lui     a1, 263168
        sw      a1, 24(sp)
        sw      a0, 20(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 20(sp)
        li      a0, 4
        blt     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a0, 20(sp)
        fsrm    a0
        fld     fa5, 40(sp)
        fld     fa4, 32(sp)
        fdiv.d  fa5, fa5, fa4
        lw      a0, 20(sp)
        slli    a1, a0, 3
        lui     a0, %hi(resultados)
        addi    a0, a0, %lo(resultados)
        add     a0, a0, a1
        fsd     fa5, 0(a0)
        flw     fa5, 28(sp)
        flw     fa4, 24(sp)
        fdiv.s  fa5, fa5, fa4
        lw      a0, 20(sp)
        slli    a1, a0, 2
        lui     a0, %hi(tercios)
        addi    a0, a0, %lo(tercios)
        add     a0, a0, a1
        fsw     fa5, 0(a0)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 20(sp)
        addi    a0, a0, 1
        sw      a0, 20(sp)
        j       .LBB0_1
.LBB0_4:
        li      a0, 0
        fsrm    a0
        frflags a0
        sw      a0, 16(sp)
        lw      a0, 16(sp)
        lui     a1, %hi(banderas)
        addi    a1, a1, %lo(banderas)
        sw      a0, 0(a1)
        fsflags zero
        fcvt.d.w        fa5, zero
        fsd     fa5, 8(sp)
        fld     fa4, 40(sp)
        fld     fa3, 8(sp)
        fdiv.d  fa4, fa4, fa3
        fsd     fa4, 0(sp)
        frflags a0
        sw      a0, 16(sp)
        lw      a0, 16(sp)
        fld     fa4, 0(sp)
        flt.d   a2, fa5, fa4
        add     a0, a0, a2
        sw      a0, 4(a1)
        lw      a0, 0(a1)
        lw      a1, 4(a1)
        add     a0, a0, a1
        lw      ra, 60(sp)
        lw      s0, 56(sp)
        addi    sp, sp, 64
        ret

resultados:
        .zero   40

tercios:
        .zero   20

banderas:
        .zero   8

