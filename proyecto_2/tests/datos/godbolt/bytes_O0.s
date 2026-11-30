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
        li      a0, 7
        blt     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a1, 32(sp)
        lui     a0, %hi(sc)
        addi    a0, a0, %lo(sc)
        add     a0, a0, a1
        lb      a3, 0(a0)
        lui     a0, %hi(uc)
        addi    a0, a0, %lo(uc)
        add     a0, a0, a1
        lbu     a2, 0(a0)
        mul     a0, a3, a2
        srai    a3, a3, 2
        add     a0, a0, a3
        srli    a2, a2, 3
        add     a0, a0, a2
        slli    a2, a1, 2
        lui     a1, %hi(r)
        addi    a1, a1, %lo(r)
        add     a1, a1, a2
        sw      a0, 0(a1)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 32(sp)
        addi    a0, a0, 1
        sw      a0, 32(sp)
        j       .LBB0_1
.LBB0_4:
        li      a0, 0
        sw      a0, 28(sp)
        j       .LBB0_5
.LBB0_5:
        lw      a1, 28(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_8
        j       .LBB0_6
.LBB0_6:
        lw      a1, 28(sp)
        slli    a4, a1, 1
        lui     a0, %hi(sh)
        addi    a0, a0, %lo(sh)
        add     a0, a0, a4
        lh      a3, 0(a0)
        lui     a0, 599186
        addi    a0, a0, 1171
        mulhsu  a0, a3, a0
        srli    a2, a0, 31
        srai    a0, a0, 2
        add     a0, a0, a2
        lui     a2, %hi(ush)
        addi    a2, a2, %lo(ush)
        add     a2, a2, a4
        lhu     a2, 0(a2)
        lui     a4, 116508
        addi    a4, a4, 1821
        mulhu   a5, a2, a4
        slli    a4, a5, 3
        add     a4, a4, a5
        sub     a2, a2, a4
        add     a0, a0, a2
        slli    a2, a3, 1
        add     a2, a2, a3
        slli    a2, a2, 16
        srai    a2, a2, 16
        add     a0, a0, a2
        slli    a1, a1, 2
        lui     a2, %hi(r)
        addi    a2, a2, %lo(r)
        add     a1, a1, a2
        sw      a0, 32(a1)
        j       .LBB0_7
.LBB0_7:
        lw      a0, 28(sp)
        addi    a0, a0, 1
        sw      a0, 28(sp)
        j       .LBB0_5
.LBB0_8:
        lui     a0, %hi(.L__const.main.ops)
        addi    a0, a0, %lo(.L__const.main.ops)
        lw      a1, 4(a0)
        sw      a1, 24(sp)
        lw      a0, 0(a0)
        sw      a0, 20(sp)
        lw      a0, 20(sp)
        li      a1, 40
        li      a2, 2
        call    aplicar
        sw      a0, 12(sp)
        lw      a0, 24(sp)
        li      a1, 10
        li      a2, 13
        call    aplicar
        mv      a1, a0
        lw      a0, 12(sp)
        mul     a1, a0, a1
        lui     a0, %hi(r)
        addi    a0, a0, %lo(r)
        sw      a1, 48(a0)
        lui     a1, 986890
        addi    a1, a1, 1445
        sw      a1, 16(sp)
        lw      a5, 16(sp)
        srli    a1, a5, 1
        lui     a2, 349525
        addi    a7, a2, 1365
        and     a1, a1, a7
        sub     a2, a5, a1
        lui     a1, 209715
        addi    a6, a1, 819
        and     a1, a2, a6
        srli    a2, a2, 2
        and     a2, a2, a6
        add     a1, a1, a2
        srli    a2, a1, 4
        add     a1, a1, a2
        lui     a2, 61681
        addi    a4, a2, -241
        and     a1, a1, a4
        lui     a2, 4112
        addi    a3, a2, 257
        mul     a1, a1, a3
        srli    a1, a1, 24
        srli    a2, a5, 4
        srli    a5, a5, 5
        or      a2, a2, a5
        srli    a5, a2, 2
        or      a2, a2, a5
        srli    a5, a2, 4
        or      a2, a2, a5
        srli    a5, a2, 8
        or      a2, a2, a5
        srli    a5, a2, 16
        or      a2, a2, a5
        not     a2, a2
        srli    a5, a2, 1
        and     a5, a5, a7
        sub     a5, a2, a5
        and     a2, a5, a6
        srli    a5, a5, 2
        and     a5, a5, a6
        add     a2, a2, a5
        srli    a5, a2, 4
        add     a2, a2, a5
        and     a2, a2, a4
        mul     a2, a2, a3
        srli    a2, a2, 24
        li      a3, 100
        mul     a2, a2, a3
        add     a1, a1, a2
        sw      a1, 52(a0)
        lw      a1, 16(sp)
        srli    a3, a1, 29
        slli    a2, a1, 3
        or      a2, a2, a3
        xor     a1, a1, a2
        not     a1, a1
        sw      a1, 56(a0)
        lw      a1, 0(a0)
        lui     a2, 699051
        addi    a2, a2, -1365
        mulhu   a1, a1, a2
        srli    a1, a1, 1
        lw      a3, 4(a0)
        li      a2, 0
        sub     a3, a2, a3
        lui     a4, 838861
        addi    a4, a4, -819
        mulhu   a5, a3, a4
        andi    a4, a5, -8
        srli    a5, a5, 3
        slli    a5, a5, 1
        add     a4, a4, a5
        sub     a3, a3, a4
        add     a1, a1, a3
        sw      a1, 60(a0)
        lw      a1, 16(sp)
        sub     a2, a2, a1
        and     a1, a1, a2
        lui     a2, %hi(bits)
        sw      a1, %lo(bits)(a2)
        lw      a0, 48(a0)
        lw      ra, 44(sp)
        lw      s0, 40(sp)
        addi    sp, sp, 48
        ret

suma:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        addi    s0, sp, 16
        sw      a0, 4(sp)
        sw      a1, 0(sp)
        lw      a0, 4(sp)
        lw      a1, 0(sp)
        add     a0, a0, a1
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        addi    sp, sp, 16
        ret

resta:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        addi    s0, sp, 16
        sw      a0, 4(sp)
        sw      a1, 0(sp)
        lw      a0, 4(sp)
        lw      a1, 0(sp)
        sub     a0, a0, a1
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        addi    sp, sp, 16
        ret

aplicar:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        sw      a2, 12(sp)
        lw      a2, 20(sp)
        lw      a0, 16(sp)
        lw      a1, 12(sp)
        jalr    a2
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret

sc:
        .ascii  "\200\377\000\001\177\316!\371"

uc:
        .ascii  "\377\200\000\001\177\310!\007"

sh:
        .half   32768
        .half   32767
        .half   65535
        .half   1234

ush:
        .half   65535
        .half   32768
        .half   1
        .half   4321

r:
        .zero   64

.L__const.main.ops:
        .word   suma
        .word   resta

bits:
        .word   0

