main:
        addi    sp, sp, -144
        fsd     fs0, 136(sp)
        fsd     fs1, 128(sp)
        fsd     fs2, 120(sp)
        fsd     fs3, 112(sp)
        fsd     fs4, 104(sp)
        fsd     fs5, 96(sp)
        fsd     fs6, 88(sp)
        fsd     fs7, 80(sp)
        fsd     fs8, 72(sp)
        fsd     fs9, 64(sp)
        fsd     fs10, 56(sp)
        fsd     fs11, 48(sp)
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        fcvt.d.w        fa1, zero
        fld     fa4, 0(a0)
        fld     ft7, 128(a0)
        fld     ft5, 136(a0)
        fld     ft1, 144(a0)
        fld     ft0, 152(a0)
        fld     fa5, 8(a0)
        fld     ft2, 16(a0)
        fld     fa3, 24(a0)
        fsd     fa3, 40(sp)
        fmadd.d fa3, fa4, ft7, fa1
        fmadd.d ft4, fa4, ft5, fa1
        fld     fa2, 32(a0)
        fmadd.d ft8, fa4, ft1, fa1
        fmadd.d ft9, fa4, ft0, fa1
        fld     fa7, 40(a0)
        fld     ft6, 48(a0)
        fld     fs5, 56(a0)
        fmadd.d ft11, fa2, ft7, fa1
        fmadd.d fs0, fa2, ft5, fa1
        fld     ft3, 64(a0)
        fmadd.d fs4, fa2, ft1, fa1
        fmadd.d fs6, fa2, ft0, fa1
        fld     fs1, 72(a0)
        fld     fa6, 80(a0)
        fld     fs3, 88(a0)
        fmadd.d fa4, ft3, ft7, fa1
        fmadd.d fa2, ft3, ft5, fa1
        fsd     fa2, 32(sp)
        fld     fs7, 96(a0)
        fmadd.d fs8, ft3, ft1, fa1
        fmadd.d fs9, ft3, ft0, fa1
        fld     fs2, 104(a0)
        fld     ft10, 112(a0)
        fld     ft3, 120(a0)
        fmadd.d ft7, fs7, ft7, fa1
        fld     fs10, 160(a0)
        fld     fs11, 168(a0)
        fmadd.d ft5, fs7, ft5, fa1
        fmadd.d fa2, fs7, ft1, fa1
        fsd     fa2, 24(sp)
        fld     fa0, 176(a0)
        fmadd.d ft1, fs7, ft0, fa1
        fld     ft0, 184(a0)
        fmadd.d fs7, fa5, fs10, fa3
        fmadd.d ft4, fa5, fs11, ft4
        fmadd.d ft8, fa5, fa0, ft8
        fmadd.d fa5, fa5, ft0, ft9
        fld     ft9, 192(a0)
        fmadd.d ft11, fa7, fs10, ft11
        fmadd.d fs0, fa7, fs11, fs0
        fld     fa3, 200(a0)
        fmadd.d fs4, fa7, fa0, fs4
        fld     fa2, 208(a0)
        fmadd.d fa7, fa7, ft0, fs6
        fld     fs6, 216(a0)
        fmadd.d fs7, ft2, ft9, fs7
        fmadd.d ft4, ft2, fa3, ft4
        fmadd.d ft8, ft2, fa2, ft8
        fmadd.d fa5, ft2, fs6, fa5
        fsd     fa5, 16(sp)
        fmadd.d fa5, ft6, ft9, ft11
        fsd     fa5, 8(sp)
        fmadd.d ft11, ft6, fa3, fs0
        fmadd.d fs0, ft6, fa2, fs4
        fmadd.d ft6, ft6, fs6, fa7
        fmadd.d fa7, fs1, fs10, fa4
        fld     fa5, 32(sp)
        fmadd.d fs4, fs1, fs11, fa5
        fld     fa1, 224(a0)
        fmadd.d fs8, fs1, fa0, fs8
        fmadd.d fs1, fs1, ft0, fs9
        fld     fs9, 232(a0)
        fld     ft2, 240(a0)
        fld     fa4, 248(a0)
        fld     fa5, 40(sp)
        fmadd.d fs7, fa5, fa1, fs7
        fmadd.d ft7, fs2, fs10, ft7
        fmadd.d ft5, fs2, fs11, ft5
        fmadd.d ft11, fs5, fs9, ft11
        fmadd.d ft8, fa5, ft2, ft8
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        fmadd.d fa7, fa6, ft9, fa7
        fsd     fs7, 8(a1)
        fmadd.d fs4, fa6, fa3, fs4
        fmadd.d ft0, fs2, ft0, ft1
        fld     ft1, 8(a1)
        fmadd.d fs7, fa6, fa2, fs8
        fsd     ft11, 48(a1)
        fmadd.d fa6, fa6, fs6, fs1
        fld     ft11, 24(sp)
        fmadd.d fa0, fs2, fa0, ft11
        fld     ft11, 48(a1)
        fcvt.s.d        ft1, ft1
        fmv.w.x fs1, zero
        fmadd.d ft7, ft10, ft9, ft7
        fmadd.d fs2, ft10, fa3, ft5
        fmadd.d ft0, ft10, fs6, ft0
        fadd.s  ft1, ft1, fs1
        fmadd.d ft5, fs3, ft2, fs7
        fcvt.s.d        ft9, ft11
        fmadd.d fa3, ft10, fa2, fa0
        fmadd.d fa0, fa5, fs9, ft4
        fmadd.d ft0, ft3, fa4, ft0
        fadd.s  ft1, ft1, ft9
        fcvt.s.d        ft4, ft5
        fld     fa2, 16(sp)
        fmadd.d ft9, fa5, fa4, fa2
        fld     fa5, 8(sp)
        fmadd.d fs1, fs5, fa1, fa5
        fmadd.d ft10, fs5, ft2, fs0
        fadd.s  ft1, ft1, ft4
        fcvt.s.d        ft4, ft0
        fmadd.d ft6, fs5, fa4, ft6
        fmadd.d fa7, fs3, fa1, fa7
        fmadd.d ft11, fs3, fs9, fs4
        fadd.s  ft1, ft1, ft4
        fmadd.d fa5, fs3, fa4, fa6
        fmadd.d fa2, ft3, fa1, ft7
        fsd     ft8, 24(a1)
        fsd     fs1, 40(a1)
        fmadd.d fa4, ft3, fs9, fs2
        fcvt.w.s        a0, ft1, rtz
        fmadd.d fa3, ft3, ft2, fa3
        fsw     ft1, 0(a1)
        fsd     fa0, 16(a1)
        fsd     ft9, 32(a1)
        fsd     ft10, 56(a1)
        fsd     ft6, 64(a1)
        fsd     fa7, 72(a1)
        fsd     ft11, 80(a1)
        fsd     ft5, 88(a1)
        fsd     fa5, 96(a1)
        fsd     fa2, 104(a1)
        fsd     fa4, 112(a1)
        fsd     fa3, 120(a1)
        fsd     ft0, 128(a1)
        fld     fs0, 136(sp)
        fld     fs1, 128(sp)
        fld     fs2, 120(sp)
        fld     fs3, 112(sp)
        fld     fs4, 104(sp)
        fld     fs5, 96(sp)
        fld     fs6, 88(sp)
        fld     fs7, 80(sp)
        fld     fs8, 72(sp)
        fld     fs9, 64(sp)
        fld     fs10, 56(sp)
        fld     fs11, 48(sp)
        addi    sp, sp, 144
        ret

.L_MergedGlobals:
        .quad   0x3ff0000000000000
        .quad   0x4000000000000000
        .quad   0x4008000000000000
        .quad   0x4010000000000000
        .quad   0x3fe0000000000000
        .quad   0xbff0000000000000
        .quad   0x4002000000000000
        .quad   0x4020000000000000
        .quad   0x4008000000000000
        .quad   0x4008000000000000
        .quad   0x4008000000000000
        .quad   0x4008000000000000
        .quad   0xc000000000000000
        .quad   0x3fc0000000000000
        .quad   0x401c000000000000
        .quad   0x3ff0000000000000
        .quad   0x4000000000000000
        .quad   0x0000000000000000
        .quad   0x3ff0000000000000
        .quad   0x0000000000000000
        .quad   0x3ff0000000000000
        .quad   0x3ff0000000000000
        .quad   0x0000000000000000
        .quad   0x3fe0000000000000
        .quad   0x0000000000000000
        .quad   0xc008000000000000
        .quad   0x4010000000000000
        .quad   0x3ff0000000000000
        .quad   0x3ff8000000000000
        .quad   0x4000000000000000
        .quad   0x0000000000000000
        .quad   0xbff0000000000000

A = .L_MergedGlobals
B = .L_MergedGlobals+128
traza = .L_MergedGlobals.1
C = .L_MergedGlobals.1+8

