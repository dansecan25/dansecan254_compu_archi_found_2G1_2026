.LCPI0_0:
        .quad   0x3ff0000000000000
.LCPI0_1:
        .quad   0xbff0000000000000
.LCPI0_2:
        .quad   0x7fe1ccf385ebc8a0
main:
        lui     a0, %hi(entradas)
        addi    a0, a0, %lo(entradas)
        fld     fa5, 0(a0)
        fld     fa4, 8(a0)
        fld     fa3, 16(a0)
        fld     fa2, 24(a0)
        lui     a1, %hi(.L_MergedGlobals)
        addi    a1, a1, %lo(.L_MergedGlobals)
        fcvt.w.d        a2, fa5, rtz
        fcvt.w.d        a3, fa4, rtz
        fcvt.w.d        a4, fa3, rtz
        fcvt.w.d        a5, fa2, rtz
        fcvt.wu.d       a6, fa5, rtz
        fcvt.s.d        fa5, fa5
        fcvt.wu.d       a7, fa4, rtz
        fcvt.s.d        fa4, fa4
        fcvt.wu.d       t0, fa3, rtz
        fcvt.s.d        fa3, fa3
        fcvt.wu.d       t1, fa2, rtz
        fcvt.s.d        fa2, fa2
        sw      a2, 24(a1)
        sw      a3, 28(a1)
        sw      a4, 32(a1)
        sw      a5, 36(a1)
        fld     fa1, 32(a0)
        fld     fa0, 40(a0)
        fld     ft0, 48(a0)
        fsw     fa5, 88(a1)
        fsw     fa4, 92(a1)
        fsw     fa3, 96(a1)
        fsw     fa2, 100(a1)
        fld     fa5, 56(a0)
        fcvt.w.d        a0, fa1, rtz
        fcvt.wu.d       a2, fa1, rtz
        fcvt.s.d        fa4, fa1
        fcvt.w.d        a3, fa0, rtz
        fcvt.wu.d       a4, fa0, rtz
        fcvt.w.d        a5, ft0, rtz
        fcvt.wu.d       t2, ft0, rtz
        fcvt.w.d        t3, fa5, rtz
        fcvt.wu.d       t4, fa5, rtz
        sw      a6, 56(a1)
        sw      a7, 60(a1)
        sw      t0, 64(a1)
        sw      t1, 68(a1)
        fcvt.s.d        fa3, fa0
        fcvt.s.d        fa2, ft0
        sw      a0, 40(a1)
        sw      a3, 44(a1)
        sw      a5, 48(a1)
        sw      t3, 52(a1)
        fcvt.s.d        fa5, fa5
        sw      a2, 72(a1)
        sw      a4, 76(a1)
        sw      t2, 80(a1)
        sw      t4, 84(a1)
        fsw     fa4, 104(a1)
        fsw     fa3, 108(a1)
        fsw     fa2, 112(a1)
        fsw     fa5, 116(a1)
        fld     fa5, 0(a1)
        fld     fa4, 0(a1)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 120(a1)
        lui     a0, %hi(.LCPI0_0)
        fld     fa4, 0(a1)
        fld     fa3, %lo(.LCPI0_0)(a0)
        fdiv.d  fa4, fa3, fa4
        fsd     fa4, 128(a1)
        lui     a0, %hi(.LCPI0_1)
        fld     fa3, 0(a1)
        fld     fa2, %lo(.LCPI0_1)(a0)
        fdiv.d  fa3, fa2, fa3
        fclass.d        a0, fa3
        lui     a2, %hi(.LCPI0_2)
        feq.d   a3, fa5, fa5
        fld     fa5, %lo(.LCPI0_2)(a2)
        flt.d   a2, fa5, fa4
        andi    a0, a0, 129
        snez    a0, a0
        xori    a4, a3, 1
        slli    a0, a0, 1
        or      a4, a4, a0
        li      a0, 100
        mul     a0, a4, a0
        lui     a5, 1047552
        lui     a6, 269824
        addi    a6, a6, -1
        neg     a7, a2
        fsd     fa3, 136(a1)
        sw      a5, 144(a1)
        sw      a6, 148(a1)
        andi    a5, a7, 10
        or      a5, a5, a3
        sw      a3, 8(a1)
        sw      a2, 12(a1)
        add     a0, a0, a5
        lui     a2, 4096
        sw      a4, 16(a1)
        sw      a2, 20(a1)
        ret

entradas:
        .quad   0x4004000000000000
        .quad   0xc004000000000000
        .quad   0x400d99999999999a
        .quad   0xc00d99999999999a
        .quad   0x4202a05f20000000
        .quad   0xc202a05f20000000
        .quad   0x3fdfffffffffffff
        .quad   0x41effffffffccccd

cero = .L_MergedGlobals
clases = .L_MergedGlobals+8
a_int = .L_MergedGlobals+24
a_uint = .L_MergedGlobals+56
a_float = .L_MergedGlobals+88
especiales = .L_MergedGlobals+120

