promedio:
        fcvt.d.w        fa5, zero
        blez    a1, .LBB0_3
        slli    a2, a1, 3
        add     a2, a2, a0
.LBB0_2:
        fld     fa4, 0(a0)
        fadd.d  fa5, fa5, fa4
        addi    a0, a0, 8
        bne     a0, a2, .LBB0_2
.LBB0_3:
        fcvt.d.w        fa4, a1
        fdiv.d  fa0, fa5, fa4
        ret

.LCPI1_0:
        .quad   0x4008000000000000
.LCPI1_1:
        .quad   0xc004000000000000
.LCPI1_2:
        .quad   0x3ff0000000000000
polinomio:
        lui     a0, %hi(.LCPI1_0)
        fld     fa5, %lo(.LCPI1_0)(a0)
        lui     a0, %hi(.LCPI1_1)
        fld     fa4, %lo(.LCPI1_1)(a0)
        fmul.d  fa5, fa0, fa5
        fmul.d  fa4, fa0, fa4
        fmadd.d fa5, fa5, fa0, fa4
        lui     a0, %hi(.LCPI1_2)
        fld     fa4, %lo(.LCPI1_2)(a0)
        fadd.d  fa0, fa5, fa4
        ret

.LCPI2_0:
        .quad   0x4018000000000000
.LCPI2_1:
        .quad   0x4008000000000000
.LCPI2_2:
        .quad   0xc004000000000000
.LCPI2_3:
        .quad   0x3ff0000000000000
.LCPI2_4:
        .quad   0x401f000000000000
.LCPI2_5:
        .quad   0x4059000000000000
main:
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        fcvt.d.w        fa4, zero
        fld     fa5, 16(a0)
        fld     fa2, 24(a0)
        fld     fa1, 32(a0)
        fld     ft3, 40(a0)
        fadd.d  fa4, fa5, fa4
        fadd.d  fa4, fa4, fa2
        fadd.d  fa4, fa4, fa1
        fadd.d  fa0, fa4, ft3
        fld     fa3, 48(a0)
        fld     fa4, 56(a0)
        fadd.d  fa0, fa0, fa3
        lui     a1, %hi(.LCPI2_0)
        fadd.d  fa0, fa0, fa4
        fld     ft0, %lo(.LCPI2_0)(a1)
        fdiv.d  ft1, fa0, ft0
        fsqrt.d fa0, fa1
        lui     a1, %hi(.LCPI2_1)
        fld     ft2, %lo(.LCPI2_1)(a1)
        lui     a1, %hi(.LCPI2_2)
        fld     ft4, %lo(.LCPI2_2)(a1)
        fmul.d  ft0, ft3, ft2
        fmul.d  ft4, ft3, ft4
        fmadd.d ft3, ft0, ft3, ft4
        lui     a1, %hi(.LCPI2_3)
        fld     ft4, %lo(.LCPI2_3)(a1)
        feq.d   a2, fa0, fa0
        fadd.d  ft3, ft3, ft4
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        fsd     ft1, 40(a1)
        fsd     ft3, 48(a1)
        beqz    a2, .LBB2_2
.LBB2_1:
        fdiv.d  ft3, fa1, ft2
        lui     a2, %hi(.LCPI2_4)
        fld     ft4, %lo(.LCPI2_4)(a2)
        flt.d   a2, fa2, fa4
        fle.d   a3, ft4, fa3
        fmul.d  ft4, fa5, ft2
        lui     a4, %hi(.LCPI2_5)
        fld     ft5, %lo(.LCPI2_5)(a4)
        fcvt.d.w        ft6, a2
        fcvt.d.w        ft7, a3
        fmul.d  fa6, fa2, ft2
        fcvt.w.d        a2, ft4, rtz
        fmul.d  fa1, fa1, ft2
        fmul.d  ft1, ft1, ft5
        flw     ft4, 0(a0)
        flw     ft5, 4(a0)
        flw     fa7, 8(a0)
        flw     ft8, 12(a0)
        fabs.d  fa2, fa2
        fcvt.w.d        a0, fa6, rtz
        fmul.d  fa6, fa3, ft2
        fcvt.w.d        a3, fa1, rtz
        fmul.d  fa1, fa4, ft2
        fcvt.w.d        a4, ft1, rtz
        fcvt.d.s        ft1, ft5
        lui     a5, 258048
        fadd.d  ft2, ft6, ft7
        fmv.w.x ft6, a5
        fcvt.wu.s       a5, ft8, rtz
        fcvt.w.d        a6, fa6, rtz
        fsub.d  fa3, fa2, fa3
        fcvt.w.d        a7, fa1, rtz
        fmul.d  fa2, fa5, ft1
        fcvt.w.d        t0, ft0, rtz
        fmin.d  fa5, fa5, fa4
        fmadd.s fa4, ft4, ft4, ft6
        sw      a2, 16(a1)
        sw      a0, 20(a1)
        fmadd.s fa1, ft5, ft5, ft6
        add     a0, a5, a4
        fmadd.s ft0, fa7, fa7, ft6
        fmadd.s ft1, ft8, ft8, ft6
        sw      a6, 32(a1)
        sw      a7, 36(a1)
        fsd     fa0, 56(a1)
        fsd     fa2, 64(a1)
        fsd     ft2, 72(a1)
        fsd     ft3, 80(a1)
        fsd     fa3, 88(a1)
        fsd     fa5, 96(a1)
        fsw     fa4, 0(a1)
        fsw     fa1, 4(a1)
        fsw     ft0, 8(a1)
        fsw     ft1, 12(a1)
        sw      a3, 24(a1)
        sw      t0, 28(a1)
        ret
.LBB2_2:
        addi    sp, sp, -80
        sw      ra, 76(sp)
        fsd     fa1, 64(sp)
        fld     fa0, 64(sp)
        fsd     fa5, 56(sp)
        fsd     fa4, 24(sp)
        fsd     fa3, 16(sp)
        fsd     fa2, 48(sp)
        fsd     ft0, 40(sp)
        fsd     ft1, 8(sp)
        fsd     ft2, 32(sp)
        call    sqrt
        fld     ft2, 32(sp)
        fld     ft1, 8(sp)
        fld     ft0, 40(sp)
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        fld     fa2, 48(sp)
        fld     fa3, 16(sp)
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        fld     fa4, 24(sp)
        fld     fa5, 56(sp)
        fld     fa1, 64(sp)
        lw      ra, 76(sp)
        addi    sp, sp, 80
        j       .LBB2_1

.L_MergedGlobals:
        .word   0x3fc00000
        .word   0x3e99999a
        .word   0xc0000000
        .word   0x42c88000
        .quad   0x400c000000000000
        .quad   0xbff4000000000000
        .quad   0x4024000000000000
        .quad   0x3fb999999999999a
        .quad   0x401f000000000000
        .quad   0xc004000000000000

escalas = .L_MergedGlobals
datos = .L_MergedGlobals+16
resultados_f = .L_MergedGlobals.1
enteros = .L_MergedGlobals.1+16
resultados = .L_MergedGlobals.1+40

