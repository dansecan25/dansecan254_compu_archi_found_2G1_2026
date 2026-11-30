main:
        lui     a0, 255798
        lui     a1, %hi(.L_MergedGlobals)
        addi    a1, a1, %lo(.L_MergedGlobals)
        addi    a0, a0, -982
        flw     fa5, 0(a1)
        fmv.w.x fa4, a0
        lui     a2, 259514
        lw      a0, 4(a1)
        addi    a2, a2, 484
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 261427
        addi    a2, a2, 1664
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 262517
        addi    a2, a2, -507
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 262948
        addi    a2, a2, 914
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 262958
        addi    a2, a2, 787
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 262554
        addi    a2, a2, -124
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 261582
        addi    a2, a2, 254
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 259977
        addi    a2, a2, -1724
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 256816
        addi    a2, a2, 1319
        fadd.s  fa5, fa5, fa4
        fmv.w.x fa4, a2
        lui     a2, 257946
        lui     a3, 259794
        lui     a4, 260679
        fadd.s  fa5, fa5, fa4
        lui     a5, 261197
        lui     a6, 266752
        addi    a2, a2, -1638
        fmv.w.x fa4, a6
        addi    a3, a3, -328
        addi    a4, a4, -885
        fsw     fa5, 0(a1)
        sw      a2, 8(a1)
        sw      a3, 12(a1)
        sw      a4, 16(a1)
        addi    a2, a5, -190
        fmul.s  fa5, fa5, fa4
        lui     a3, 261466
        lui     a4, 261472
        addi    a3, a3, -11
        addi    a4, a4, -142
        lui     a5, 261221
        li      a6, 1000
        mul     a0, a0, a6
        fcvt.w.s        a6, fa5, rtz
        addi    a5, a5, -55
        sw      a2, 20(a1)
        sw      a3, 24(a1)
        sw      a4, 28(a1)
        sw      a5, 32(a1)
        lui     a2, 260738
        addi    a2, a2, 1263
        lui     a3, 260036
        addi    a3, a3, -623
        sw      a2, 36(a1)
        add     a0, a0, a6
        lui     a2, 258422
        addi    a2, a2, 40
        sw      a3, 40(a1)
        sw      a2, 44(a1)
        ret

acumulado = .L_MergedGlobals
cruces = .L_MergedGlobals+4
muestras = .L_MergedGlobals+8

