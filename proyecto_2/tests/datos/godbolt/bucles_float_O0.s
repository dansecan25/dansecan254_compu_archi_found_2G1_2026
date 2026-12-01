main:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        li      a0, 0
        sw      a0, 20(sp)
        sw      a0, 16(sp)
        lui     a1, 260096
        sw      a1, 12(sp)
        sw      a0, 8(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 8(sp)
        li      a0, 9
        blt     a0, a1, .LBB0_7
        j       .LBB0_2
.LBB0_2:
        flw     fa5, 16(sp)
        flw     fa4, 12(sp)
        lui     a0, 775373
        addi    a0, a0, -819
        fmv.w.x fa3, a0
        fmul.s  fa3, fa4, fa3
        lui     a0, 780698
        addi    a0, a0, -1638
        fmv.w.x fa4, a0
        fmadd.s fa5, fa5, fa4, fa3
        fsw     fa5, 4(sp)
        flw     fa5, 4(sp)
        flw     fa3, 12(sp)
        lui     a0, 258048
        fmv.w.x fa4, a0
        fmadd.s fa5, fa5, fa4, fa3
        fsw     fa5, 12(sp)
        flw     fa5, 12(sp)
        flw     fa3, 16(sp)
        fmadd.s fa5, fa5, fa4, fa3
        fsw     fa5, 16(sp)
        flw     fa5, 16(sp)
        lw      a0, 8(sp)
        slli    a1, a0, 2
        lui     a0, %hi(muestras)
        addi    a0, a0, %lo(muestras)
        add     a0, a0, a1
        fsw     fa5, 0(a0)
        flw     fa5, 16(sp)
        lui     a0, %hi(acumulado)
        flw     fa4, %lo(acumulado)(a0)
        fmadd.s fa5, fa5, fa5, fa4
        fsw     fa5, %lo(acumulado)(a0)
        lw      a1, 8(sp)
        li      a0, 0
        bge     a0, a1, .LBB0_5
        j       .LBB0_3
.LBB0_3:
        lw      a0, 8(sp)
        slli    a1, a0, 2
        lui     a0, %hi(muestras)
        addi    a0, a0, %lo(muestras)
        add     a1, a1, a0
        flw     fa4, 0(a1)
        fmv.w.x fa5, zero
        flt.s   a0, fa5, fa4
        flw     fa4, -4(a1)
        flt.s   a1, fa5, fa4
        beq     a0, a1, .LBB0_5
        j       .LBB0_4
.LBB0_4:
        lui     a1, %hi(cruces)
        lw      a0, %lo(cruces)(a1)
        addi    a0, a0, 1
        sw      a0, %lo(cruces)(a1)
        j       .LBB0_5
.LBB0_5:
        j       .LBB0_6
.LBB0_6:
        lw      a0, 8(sp)
        addi    a0, a0, 1
        sw      a0, 8(sp)
        j       .LBB0_1
.LBB0_7:
        lui     a0, %hi(cruces)
        lw      a0, %lo(cruces)(a0)
        li      a1, 1000
        mul     a0, a0, a1
        lui     a1, %hi(acumulado)
        flw     fa5, %lo(acumulado)(a1)
        lui     a1, 266752
        fmv.w.x fa4, a1
        fmul.s  fa5, fa5, fa4
        fcvt.w.s        a1, fa5, rtz
        add     a0, a0, a1
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

muestras:
        .zero   40

acumulado:
        .word   0x00000000

cruces:
        .word   0

