main:
        addi    sp, sp, -64
        sw      ra, 60(sp)
        sw      s0, 56(sp)
        addi    s0, sp, 64
        li      a0, 0
        sw      a0, 16(sp)
        sw      a0, 52(sp)
        lui     a3, %hi(valores)
        addi    a3, a3, %lo(valores)
        sw      a3, 40(sp)
        lw      a0, 0(a3)
        lw      a1, 4(a3)
        lw      a2, 24(a3)
        lw      a3, 28(a3)
        call    __divdi3
        lw      a3, 40(sp)
        mv      a2, a1
        lui     a1, %hi(r)
        addi    a1, a1, %lo(r)
        sw      a1, 36(sp)
        sw      a2, 4(a1)
        sw      a0, 0(a1)
        lw      a0, 8(a3)
        lw      a1, 12(a3)
        lw      a2, 16(a3)
        lw      a3, 20(a3)
        call    __moddi3
        lw      a2, 40(sp)
        mv      a3, a1
        lw      a1, 36(sp)
        sw      a3, 12(a1)
        sw      a0, 8(a1)
        lw      a5, 4(a2)
        lw      a3, 0(a2)
        lw      a4, 24(a2)
        lw      a0, 28(a2)
        mul     a6, a3, a0
        mulhu   a0, a3, a4
        add     a0, a0, a6
        mul     a5, a5, a4
        add     a0, a0, a5
        mul     a3, a3, a4
        sw      a3, 16(a1)
        sw      a0, 20(a1)
        lw      a0, 32(a2)
        lw      a3, 36(a2)
        slli    a4, a3, 25
        srli    a0, a0, 7
        or      a0, a0, a4
        srai    a3, a3, 7
        sw      a3, 28(a1)
        sw      a0, 24(a1)
        lw      a0, 8(a2)
        lw      a3, 12(a2)
        slli    a4, a3, 29
        srli    a0, a0, 3
        or      a0, a0, a4
        srai    a3, a3, 3
        sw      a3, 36(a1)
        sw      a0, 32(a1)
        lw      a0, 8(a2)
        lw      a2, 12(a2)
        slli    a3, a2, 27
        srli    a0, a0, 5
        or      a0, a0, a3
        srli    a2, a2, 5
        sw      a2, 44(a1)
        sw      a0, 40(a1)
        lui     a3, %hi(sinsigno)
        addi    a3, a3, %lo(sinsigno)
        sw      a3, 12(sp)
        lw      a0, 0(a3)
        lw      a1, 4(a3)
        lw      a2, 8(a3)
        lw      a3, 12(a3)
        call    __udivdi3
        lw      a3, 12(sp)
        mv      a2, a1
        lw      a1, 36(sp)
        sw      a2, 52(a1)
        sw      a0, 48(a1)
        lw      a0, 0(a3)
        lw      a1, 4(a3)
        lw      a2, 16(a3)
        lw      a3, 20(a3)
        call    __umoddi3
        lw      a2, 16(sp)
        lw      a3, 40(sp)
        mv      a4, a1
        lw      a1, 36(sp)
        sw      a4, 60(a1)
        sw      a0, 56(a1)
        lw      a0, 16(a3)
        slli    a0, a0, 1
        sw      a2, 64(a1)
        sw      a0, 68(a1)
        lw      a0, 0(a3)
        lw      a1, 4(a3)
        lw      a2, 40(a3)
        sw      a2, 20(sp)
        lw      a3, 44(a3)
        sw      a3, 24(sp)
        call    __divdi3
        lw      a2, 20(sp)
        lw      a3, 24(sp)
        sw      a0, 28(sp)
        mv      a0, a1
        lw      a1, 40(sp)
        sw      a0, 32(sp)
        lw      a0, 8(a1)
        lw      a1, 12(a1)
        call    __divdi3
        lw      a4, 28(sp)
        lw      a3, 40(sp)
        mv      a2, a0
        lw      a0, 32(sp)
        mv      a5, a1
        lw      a1, 36(sp)
        add     a0, a0, a5
        add     a2, a2, a4
        sltu    a4, a2, a4
        add     a0, a0, a4
        sw      a2, 72(a1)
        sw      a0, 76(a1)
        lw      a0, 8(a3)
        lw      a1, 12(a3)
        lw      a2, 24(a3)
        lw      a3, 28(a3)
        call    __moddi3
        lw      a2, 36(sp)
        mv      a3, a1
        lw      a1, 40(sp)
        sw      a3, 84(a2)
        sw      a0, 80(a2)
        lw      a3, 0(a1)
        lw      a0, 4(a1)
        lw      a2, 8(a1)
        lw      a1, 12(a1)
        slt     a4, a1, a0
        sw      a4, 44(sp)
        sltu    a2, a2, a3
        sw      a2, 48(sp)
        beq     a0, a1, .LBB0_2
        lw      a0, 44(sp)
        sw      a0, 48(sp)
.LBB0_2:
        lw      a1, 12(sp)
        lw      a0, 48(sp)
        sw      a0, 0(sp)
        lw      a2, 8(a1)
        lw      a0, 12(a1)
        lw      a3, 16(a1)
        lw      a1, 20(a1)
        sltu    a4, a0, a1
        sw      a4, 4(sp)
        sltu    a2, a2, a3
        sw      a2, 8(sp)
        beq     a0, a1, .LBB0_4
        lw      a0, 4(sp)
        sw      a0, 8(sp)
.LBB0_4:
        lw      a1, 36(sp)
        lw      a2, 16(sp)
        lw      a0, 0(sp)
        lw      a3, 8(sp)
        add     a0, a0, a3
        sw      a2, 92(a1)
        sw      a0, 88(a1)
        lw      a0, 0(a1)
        lw      a1, 8(a1)
        xor     a0, a0, a1
        lw      ra, 60(sp)
        lw      s0, 56(sp)
        addi    sp, sp, 64
        ret

valores:
        .quad   123456789012
        .quad   -987654321098
        .quad   42
        .quad   -7
        .quad   1099511627776
        .quad   3

sinsigno:
        .quad   -1
        .quad   1000000007
        .quad   12345

r:
        .zero   96

