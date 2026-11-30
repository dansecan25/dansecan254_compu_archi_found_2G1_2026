main:
        addi    sp, sp, -64
        sw      ra, 60(sp)
        sw      s0, 56(sp)
        sw      s1, 52(sp)
        lui     a1, %hi(.L__const.main.local)
        addi    a1, a1, %lo(.L__const.main.local)
        addi    a0, sp, 4
        li      a2, 48
        call    memcpy
        li      a0, 0
        addi    a1, sp, 8
        li      a2, 11
        li      a3, 12
        li      a4, 11
        j       .LBB0_2
.LBB0_1:
        addi    a0, a0, 1
        addi    a4, a4, -1
        beq     a0, a3, .LBB0_8
.LBB0_2:
        beq     a0, a2, .LBB0_8
        seqz    a6, a4
        lw      a5, 4(sp)
        add     a6, a6, a4
        slli    a6, a6, 2
        add     a6, a6, a1
        mv      a7, a1
        j       .LBB0_6
.LBB0_4:
        sw      t0, -4(a7)
        sw      a5, 0(a7)
.LBB0_5:
        addi    a7, a7, 4
        beq     a7, a6, .LBB0_1
.LBB0_6:
        lw      t0, 0(a7)
        blt     t0, a5, .LBB0_4
        mv      a5, t0
        j       .LBB0_5
.LBB0_8:
        lui     a1, %hi(.L_MergedGlobals)
        addi    a1, a1, %lo(.L_MergedGlobals)
        lw      a4, 4(sp)
        lw      a3, 8(sp)
        lw      a2, 12(sp)
        lw      a0, 16(sp)
        li      a6, -4
        lui     a7, 262208
        sw      a6, 68(a1)
        sw      zero, 72(a1)
        sw      a7, 76(a1)
        sw      a4, 80(a1)
        lw      t0, 20(sp)
        lw      a5, 24(sp)
        lw      t3, 28(sp)
        lw      t4, 32(sp)
        sw      a3, 84(a1)
        sw      a2, 88(a1)
        sw      a0, 92(a1)
        sw      t0, 96(a1)
        lw      t5, 36(sp)
        lw      t0, 40(sp)
        lw      t1, 44(sp)
        lw      t2, 48(sp)
        sw      a5, 100(a1)
        sw      t3, 104(a1)
        sw      t4, 108(a1)
        sw      t5, 112(a1)
        li      t4, 3
        li      t3, 22
        lui     t5, 267461
        mul     t6, a4, t3
        addi    t5, t5, -184
        lui     s0, 320853
        lui     s1, 5
        addi    s0, s0, -736
        addi    s1, s1, -188
        sw      t5, 0(a1)
        sw      s0, 4(a1)
        sh      s1, 8(a1)
        sw      t4, 32(a1)
        li      t4, 4
        sw      a6, 36(a1)
        sw      zero, 40(a1)
        sw      a7, 44(a1)
        sw      t4, 48(a1)
        slli    a4, a4, 1
        li      t4, 5
        sltiu   a4, a4, 6
        addi    t6, t6, 11
        addi    a4, a4, -1
        mul     t5, a3, t3
        sw      a6, 52(a1)
        sw      zero, 56(a1)
        sw      a7, 60(a1)
        sw      t4, 64(a1)
        or      a4, a4, t6
        mul     a6, a2, t3
        sw      t0, 116(a1)
        sw      t1, 120(a1)
        sw      t2, 124(a1)
        sw      a4, 128(a1)
        slli    a3, a3, 1
        sltiu   a3, a3, 6
        mul     a4, a0, t3
        addi    t5, t5, 11
        slli    a2, a2, 1
        addi    a3, a3, -1
        sltiu   a2, a2, 6
        addi    a6, a6, 11
        addi    a2, a2, -1
        or      a3, a3, t5
        or      a2, a2, a6
        sw      a3, 132(a1)
        slli    a0, a0, 1
        sltiu   a0, a0, 6
        addi    a4, a4, 11
        addi    a3, a0, -1
        addi    a0, a5, 10
        or      a3, a3, a4
        sw      a2, 136(a1)
        sw      a3, 140(a1)
        lw      ra, 60(sp)
        lw      s0, 56(sp)
        lw      s1, 52(sp)
        addi    sp, sp, 64
        ret

.L__const.main.local:
        .word   9
        .word   4
        .word   7
        .word   1
        .word   8
        .word   2
        .word   6
        .word   3
        .word   5
        .word   0
        .word   11
        .word   10

texto = .L_MergedGlobals
global = .L_MergedGlobals+32
salida = .L_MergedGlobals+80

