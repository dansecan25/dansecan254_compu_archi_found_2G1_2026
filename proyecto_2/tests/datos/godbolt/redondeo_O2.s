.LCPI0_0:
        .quad   0x3ff0000000000000
.LCPI0_1:
        .quad   0x4008000000000000
main:
        addi    sp, sp, -32
        li      a0, 0
        lui     a1, %hi(.LCPI0_0)
        lui     a2, %hi(.LCPI0_1)
        fld     fa5, %lo(.LCPI0_0)(a1)
        fld     fa4, %lo(.LCPI0_1)(a2)
        lui     a1, 262144
        lui     a2, 263168
        fsd     fa5, 24(sp)
        fsd     fa4, 16(sp)
        sw      a1, 12(sp)
        sw      a2, 8(sp)
        fsrm    a0
        fld     fa5, 24(sp)
        fld     fa4, 16(sp)
        fdiv.d  fa5, fa5, fa4
        lui     a1, %hi(.L_MergedGlobals)
        addi    a1, a1, %lo(.L_MergedGlobals)
        fsd     fa5, 32(a1)
        flw     fa5, 12(sp)
        flw     fa4, 8(sp)
        fdiv.s  fa5, fa5, fa4
        li      a2, 1
        fsw     fa5, 8(a1)
        fsrm    a2
        fld     fa5, 24(sp)
        fld     fa4, 16(sp)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 40(a1)
        flw     fa5, 12(sp)
        flw     fa4, 8(sp)
        fdiv.s  fa5, fa5, fa4
        li      a2, 2
        fsw     fa5, 12(a1)
        fsrm    a2
        fld     fa5, 24(sp)
        fld     fa4, 16(sp)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 48(a1)
        flw     fa5, 12(sp)
        flw     fa4, 8(sp)
        fdiv.s  fa5, fa5, fa4
        li      a2, 3
        fsw     fa5, 16(a1)
        fsrm    a2
        fld     fa5, 24(sp)
        fld     fa4, 16(sp)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 56(a1)
        flw     fa5, 12(sp)
        flw     fa4, 8(sp)
        fdiv.s  fa5, fa5, fa4
        li      a2, 4
        fsw     fa5, 20(a1)
        fsrm    a2
        fld     fa5, 24(sp)
        fld     fa4, 16(sp)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 64(a1)
        flw     fa5, 12(sp)
        flw     fa4, 8(sp)
        fdiv.s  fa5, fa5, fa4
        fcvt.d.w        fa4, zero
        fsw     fa5, 24(a1)
        fsrm    a0
        frflags a0
        sw      a0, 0(a1)
        fsflags zero
        fsd     fa4, 0(sp)
        fld     fa5, 24(sp)
        fld     fa3, 0(sp)
        fdiv.d  fa5, fa5, fa3
        flt.d   a0, fa4, fa5
        frflags a2
        lw      a3, 0(a1)
        add     a2, a2, a0
        add     a0, a2, a3
        sw      a2, 4(a1)
        addi    sp, sp, 32
        ret

banderas = .L_MergedGlobals
tercios = .L_MergedGlobals+8
resultados = .L_MergedGlobals+32

