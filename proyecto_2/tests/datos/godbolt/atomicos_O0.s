main:
        addi    sp, sp, -80
        sw      ra, 76(sp)
        sw      s0, 72(sp)
        addi    s0, sp, 80
        li      a0, 0
        sw      a0, 68(sp)
        li      a1, 5
        sw      a1, 64(sp)
        lw      a1, 64(sp)
        lui     a3, %hi(contador)
        addi    a3, a3, %lo(contador)
        amoadd.w.aqrl   a1, a1, (a3)
        sw      a1, 60(sp)
        lw      a1, 60(sp)
        lui     a2, %hi(historial)
        addi    a2, a2, %lo(historial)
        sw      a1, 0(a2)
        li      a1, 48
        sw      a1, 56(sp)
        lw      a1, 56(sp)
        amoor.w a1, a1, (a3)
        sw      a1, 52(sp)
        lw      a1, 52(sp)
        sw      a1, 4(a2)
        sw      a0, 48(sp)
        li      a0, 7
        sw      a0, 44(sp)
        lw      a1, 48(sp)
        lw      a4, 44(sp)
        lui     a3, %hi(bandera)
        addi    a3, a3, %lo(bandera)
.LBB0_3:
        lr.w.aqrl       a0, (a3)
        bne     a0, a1, .LBB0_5
        sc.w.rl a2, a4, (a3)
        bnez    a2, .LBB0_3
.LBB0_5:
        sw      a0, 8(sp)
        xor     a2, a0, a1
        seqz    a2, a2
        sw      a2, 12(sp)
        beq     a0, a1, .LBB0_2
        j       .LBB0_1
.LBB0_1:
        lw      a0, 8(sp)
        sw      a0, 48(sp)
        j       .LBB0_2
.LBB0_2:
        lw      a0, 12(sp)
        andi    a0, a0, 1
        sb      a0, 43(sp)
        lbu     a0, 43(sp)
        snez    a0, a0
        lui     a3, %hi(historial)
        addi    a3, a3, %lo(historial)
        sw      a0, 8(a3)
        li      a0, 9
        sw      a0, 36(sp)
        lw      a0, 36(sp)
        lui     a1, %hi(bandera)
        addi    a1, a1, %lo(bandera)
        amoswap.w.aq    a0, a0, (a1)
        sw      a0, 32(sp)
        lw      a2, 32(sp)
        li      a0, 31
        sw      a0, 28(sp)
        lw      a4, 28(sp)
        lui     a0, %hi(contador)
        addi    a0, a0, %lo(contador)
        amoand.w.rl     a4, a4, (a0)
        sw      a4, 24(sp)
        lw      a4, 24(sp)
        add     a2, a2, a4
        sw      a2, 12(a3)
        li      a2, 100
        sw      a2, 20(sp)
        lw      a2, 20(sp)
        amomax.w.aqrl   a2, a2, (a0)
        sw      a2, 16(sp)
        lw      a0, 0(a0)
        lw      a1, 0(a1)
        add     a0, a0, a1
        lw      ra, 76(sp)
        lw      s0, 72(sp)
        addi    sp, sp, 80
        ret

contador:
        .word   0

historial:
        .zero   16

bandera:
        .word   0

