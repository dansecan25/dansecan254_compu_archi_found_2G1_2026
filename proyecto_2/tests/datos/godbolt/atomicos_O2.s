main:
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        li      a1, 5
        amoadd.w.aqrl   a1, a1, (a0)
        li      a2, 48
        sw      a1, 8(a0)
        amoor.w a1, a2, (a0)
        sw      a1, 12(a0)
        addi    a1, a0, 4
        li      a2, 7
.LBB0_1:
        lr.w.aqrl       a3, (a1)
        bnez    a3, .LBB0_3
        sc.w.rl a4, a2, (a1)
        bnez    a4, .LBB0_1
.LBB0_3:
        seqz    a2, a3
        sw      a2, 16(a0)
        li      a2, 9
        amoswap.w.aq    a1, a2, (a1)
        li      a2, 31
        amoand.w.rl     a2, a2, (a0)
        add     a1, a1, a2
        sw      a1, 20(a0)
        li      a1, 100
        amomax.w.aqrl   zero, a1, (a0)
        lw      a1, 0(a0)
        lw      a0, 4(a0)
        add     a0, a0, a1
        ret

contador = .L_MergedGlobals
bandera = .L_MergedGlobals+4
historial = .L_MergedGlobals+8

