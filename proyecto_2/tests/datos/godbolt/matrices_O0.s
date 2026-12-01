main:
        addi    sp, sp, -48
        sw      ra, 44(sp)
        sw      s0, 40(sp)
        addi    s0, sp, 48
        li      a0, 0
        sw      a0, 36(sp)
        sw      a0, 32(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 32(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_12
        j       .LBB0_2
.LBB0_2:
        li      a0, 0
        sw      a0, 28(sp)
        j       .LBB0_3
.LBB0_3:
        lw      a1, 28(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_10
        j       .LBB0_4
.LBB0_4:
        fcvt.d.w        fa5, zero
        fsd     fa5, 16(sp)
        li      a0, 0
        sw      a0, 12(sp)
        j       .LBB0_5
.LBB0_5:
        lw      a1, 12(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_8
        j       .LBB0_6
.LBB0_6:
        lw      a0, 32(sp)
        slli    a1, a0, 5
        lui     a0, %hi(A)
        addi    a0, a0, %lo(A)
        add     a1, a1, a0
        lw      a0, 12(sp)
        slli    a2, a0, 3
        add     a1, a1, a2
        fld     fa5, 0(a1)
        slli    a1, a0, 5
        lui     a0, %hi(B)
        addi    a0, a0, %lo(B)
        add     a0, a0, a1
        lw      a1, 28(sp)
        slli    a1, a1, 3
        add     a0, a0, a1
        fld     fa4, 0(a0)
        fld     fa3, 16(sp)
        fmadd.d fa5, fa5, fa4, fa3
        fsd     fa5, 16(sp)
        j       .LBB0_7
.LBB0_7:
        lw      a0, 12(sp)
        addi    a0, a0, 1
        sw      a0, 12(sp)
        j       .LBB0_5
.LBB0_8:
        fld     fa5, 16(sp)
        lw      a0, 32(sp)
        slli    a1, a0, 5
        lui     a0, %hi(C)
        addi    a0, a0, %lo(C)
        add     a0, a0, a1
        lw      a1, 28(sp)
        slli    a1, a1, 3
        add     a0, a0, a1
        fsd     fa5, 0(a0)
        j       .LBB0_9
.LBB0_9:
        lw      a0, 28(sp)
        addi    a0, a0, 1
        sw      a0, 28(sp)
        j       .LBB0_3
.LBB0_10:
        j       .LBB0_11
.LBB0_11:
        lw      a0, 32(sp)
        addi    a0, a0, 1
        sw      a0, 32(sp)
        j       .LBB0_1
.LBB0_12:
        li      a0, 0
        sw      a0, 8(sp)
        sw      a0, 4(sp)
        j       .LBB0_13
.LBB0_13:
        lw      a1, 4(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_16
        j       .LBB0_14
.LBB0_14:
        lw      a1, 4(sp)
        slli    a2, a1, 5
        lui     a0, %hi(C)
        addi    a0, a0, %lo(C)
        add     a0, a0, a2
        slli    a1, a1, 3
        add     a0, a0, a1
        fld     fa5, 0(a0)
        fcvt.s.d        fa4, fa5
        flw     fa5, 8(sp)
        fadd.s  fa5, fa5, fa4
        fsw     fa5, 8(sp)
        j       .LBB0_15
.LBB0_15:
        lw      a0, 4(sp)
        addi    a0, a0, 1
        sw      a0, 4(sp)
        j       .LBB0_13
.LBB0_16:
        flw     fa5, 8(sp)
        lui     a0, %hi(traza)
        fsw     fa5, %lo(traza)(a0)
        flw     fa5, 8(sp)
        fcvt.w.s        a0, fa5, rtz
        lw      ra, 44(sp)
        lw      s0, 40(sp)
        addi    sp, sp, 48
        ret

A:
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

B:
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

C:
        .zero   128

traza:
        .word   0x00000000

