main:
        addi    sp, sp, -80
        sw      ra, 76(sp)
        sw      s0, 72(sp)
        sw      s1, 68(sp)
        sw      s2, 64(sp)
        sw      s3, 60(sp)
        sw      s4, 56(sp)
        sw      s5, 52(sp)
        sw      s6, 48(sp)
        sw      s7, 44(sp)
        sw      s8, 40(sp)
        sw      s9, 36(sp)
        sw      s10, 32(sp)
        sw      s11, 28(sp)
        lui     s5, %hi(.L_MergedGlobals)
        addi    s5, s5, %lo(.L_MergedGlobals)
        lw      s1, 24(s5)
        lw      s2, 28(s5)
        lw      s4, 48(s5)
        lw      a3, 52(s5)
        mv      a0, s1
        mv      a1, s2
        mv      a2, s4
        mv      s0, a3
        sw      a3, 16(sp)
        call    __divdi3
        lw      s6, 32(s5)
        lw      s7, 36(s5)
        lw      s8, 40(s5)
        lw      a3, 44(s5)
        lui     s11, %hi(r)
        addi    s11, s11, %lo(r)
        sw      a0, 24(sp)
        sw      a0, 0(s11)
        sw      a1, 4(s11)
        mv      a0, s6
        mv      a1, s7
        mv      a2, s8
        call    __moddi3
        mul     t0, s4, s2
        mulhu   a2, s4, s1
        mul     a3, s0, s1
        lw      a4, 56(s5)
        lw      a5, 60(s5)
        mul     a6, s4, s1
        slli    a7, a5, 25
        srli    a4, a4, 7
        or      a4, a4, a7
        add     a2, a2, t0
        srai    a5, a5, 7
        add     a2, a2, a3
        sw      a0, 20(sp)
        sw      a0, 8(s11)
        sw      a1, 12(s11)
        sw      a6, 16(s11)
        sw      a2, 20(s11)
        slli    a0, s7, 29
        srli    a1, s6, 3
        or      a0, a0, a1
        srai    a1, s7, 3
        sw      a4, 24(s11)
        sw      a5, 28(s11)
        sw      a0, 32(s11)
        sw      a1, 36(s11)
        lw      s3, 0(s5)
        lw      s9, 4(s5)
        lw      a2, 8(s5)
        lw      s10, 12(s5)
        slli    a0, s7, 27
        srli    a1, s6, 5
        or      a0, a0, a1
        srli    a1, s7, 5
        sw      a0, 40(s11)
        sw      a1, 44(s11)
        mv      a0, s3
        mv      a1, s9
        sw      a2, 12(sp)
        mv      a3, s10
        call    __udivdi3
        lw      a2, 16(s5)
        lw      s0, 20(s5)
        sw      a0, 48(s11)
        sw      a1, 52(s11)
        mv      a0, s3
        mv      a1, s9
        sw      a2, 8(sp)
        mv      a3, s0
        call    __umoddi3
        lw      s3, 64(s5)
        lw      s9, 68(s5)
        slli    s8, s8, 1
        sw      a0, 56(s11)
        sw      a1, 60(s11)
        sw      zero, 64(s11)
        sw      s8, 68(s11)
        mv      a0, s1
        mv      a1, s2
        mv      a2, s3
        mv      a3, s9
        call    __divdi3
        mv      s8, a0
        mv      s5, a1
        mv      a0, s6
        mv      a1, s7
        mv      a2, s3
        mv      a3, s9
        call    __divdi3
        add     s8, s8, a0
        add     a1, a1, s5
        sltu    a0, s8, a0
        add     a0, a0, a1
        sw      s8, 72(s11)
        sw      a0, 76(s11)
        mv      a0, s6
        mv      a1, s7
        mv      a2, s4
        lw      a3, 16(sp)
        call    __moddi3
        sw      a0, 80(s11)
        sw      a1, 84(s11)
        beq     s2, s7, .LBB0_3
        slt     a1, s7, s2
        bne     s10, s0, .LBB0_4
.LBB0_2:
        lw      a0, 12(sp)
        lw      a2, 8(sp)
        sltu    a2, a0, a2
        j       .LBB0_5
.LBB0_3:
        sltu    a1, s6, s1
        beq     s10, s0, .LBB0_2
.LBB0_4:
        sltu    a2, s10, s0
.LBB0_5:
        lw      a0, 24(sp)
        lw      a3, 20(sp)
        xor     a0, a0, a3
        add     a1, a1, a2
        sw      a1, 88(s11)
        sw      zero, 92(s11)
        lw      ra, 76(sp)
        lw      s0, 72(sp)
        lw      s1, 68(sp)
        lw      s2, 64(sp)
        lw      s3, 60(sp)
        lw      s4, 56(sp)
        lw      s5, 52(sp)
        lw      s6, 48(sp)
        lw      s7, 44(sp)
        lw      s8, 40(sp)
        lw      s9, 36(sp)
        lw      s10, 32(sp)
        lw      s11, 28(sp)
        addi    sp, sp, 80
        ret

r:
        .zero   96

.L_MergedGlobals:
        .quad   -1
        .quad   1000000007
        .quad   12345
        .quad   123456789012
        .quad   -987654321098
        .quad   42
        .quad   -7
        .quad   1099511627776
        .quad   3

sinsigno = .L_MergedGlobals
valores = .L_MergedGlobals+24

