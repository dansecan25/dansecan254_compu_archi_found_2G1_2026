main:
        addi    sp, sp, -32
        sw      s0, 28(sp)
        sw      s1, 24(sp)
        sw      s2, 20(sp)
        sw      s3, 16(sp)
        sw      s4, 12(sp)
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        lb      a2, 0(a0)
        lb      a3, 1(a0)
        lb      a4, 2(a0)
        lbu     a5, 8(a0)
        lbu     a6, 9(a0)
        lbu     a7, 10(a0)
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        lb      t0, 3(a0)
        lbu     t1, 11(a0)
        mul     t2, a5, a2
        mul     t3, a6, a3
        mul     t4, a7, a4
        srai    a2, a2, 2
        srli    a5, a5, 3
        srai    a3, a3, 2
        srli    a6, a6, 3
        srai    a4, a4, 2
        srli    a7, a7, 3
        add     a2, a2, a5
        add     a6, a6, a3
        add     a5, a4, a7
        add     a3, t2, a2
        add     a4, t3, a6
        add     a5, a5, t4
        mul     a2, t1, t0
        srai    a7, t0, 2
        srli    t0, t1, 3
        lbu     t2, 12(a0)
        lb      t3, 4(a0)
        lb      t4, 5(a0)
        lb      t5, 6(a0)
        lb      a6, 7(a0)
        lbu     s0, 13(a0)
        lbu     t6, 14(a0)
        lbu     t1, 15(a0)
        li      s1, 1
        mul     s2, t2, t3
        sw      s1, 0(a1)
        sw      a3, 4(a1)
        sw      a4, 8(a1)
        sw      a5, 12(a1)
        add     a7, a7, t0
        srai    a3, t3, 2
        mul     a4, s0, t4
        srli    a5, t2, 3
        mul     t0, t6, t5
        add     a7, a7, a2
        add     a3, a3, a5
        srai    a2, t4, 2
        srli    s0, s0, 3
        add     s2, s2, a3
        add     a2, a2, s0
        srai    a3, t5, 2
        srli    a5, t6, 3
        add     t2, a4, a2
        add     a3, a3, a5
        add     t0, t0, a3
        mul     t3, t1, a6
        lh      t4, 16(a0)
        lui     a4, 5
        addi    a4, a4, -1755
        lhu     t5, 24(a0)
        lui     a3, 14
        lh      t6, 18(a0)
        lh      a5, 20(a0)
        lh      a2, 22(a0)
        mul     s0, t4, a4
        addi    a3, a3, 911
        lhu     s1, 26(a0)
        lhu     s3, 28(a0)
        lhu     a0, 30(a0)
        mul     s4, t5, a3
        srai    a6, a6, 2
        srli    t1, t1, 3
        add     a6, a6, t1
        sw      a7, 16(a1)
        sw      s2, 20(a1)
        sw      t2, 24(a1)
        sw      t0, 28(a1)
        add     a6, a6, t3
        srli    a7, s0, 31
        srai    s0, s0, 17
        srli    t0, s4, 19
        mul     t1, t6, a4
        add     a7, a7, s0
        sub     t0, t5, t0
        slli    t2, t4, 1
        mul     t3, s1, a3
        add     t2, t2, t4
        srli    t4, s4, 16
        andi    t4, t4, -8
        slli    t2, t2, 16
        sub     t0, t0, t4
        srai    t2, t2, 16
        srli    t4, t1, 31
        srai    t1, t1, 17
        add     a7, a7, t2
        add     t1, t1, t4
        srli    t2, t3, 19
        srli    t3, t3, 16
        andi    t3, t3, -8
        sub     t2, s1, t2
        sub     t2, t2, t3
        slli    t3, t6, 1
        add     t3, t3, t6
        mul     t4, a5, a4
        slli    t3, t3, 16
        mul     t5, s3, a3
        lui     t6, 16
        srai    t3, t3, 16
        add     t1, t1, t3
        addi    t6, t6, -1
        and     t0, t0, t6
        and     t2, t2, t6
        add     a7, a7, t0
        add     t1, t1, t2
        srli    t0, t4, 31
        srai    t2, t4, 17
        add     t0, t0, t2
        srli    t2, t5, 19
        srli    t3, t5, 16
        mul     a4, a2, a4
        sub     t2, s3, t2
        slli    t4, a5, 1
        add     a5, a5, t4
        andi    t3, t3, -8
        sub     t2, t2, t3
        slli    a5, a5, 16
        srai    a5, a5, 16
        mul     a3, a0, a3
        add     a5, a5, t0
        and     t0, t2, t6
        add     a5, a5, t0
        srli    t0, a4, 31
        srai    a4, a4, 17
        sw      a6, 32(a1)
        sw      a7, 36(a1)
        sw      t1, 40(a1)
        sw      a5, 44(a1)
        add     a4, a4, t0
        srli    a5, a3, 19
        lw      a6, 4(a1)
        slli    a7, a2, 1
        lw      t0, 8(a1)
        add     a2, a2, a7
        lui     a7, 699051
        srli    a3, a3, 16
        addi    a7, a7, -1365
        mulhu   a6, a6, a7
        lui     a7, 838861
        neg     t0, t0
        addi    a7, a7, -819
        andi    a3, a3, -8
        mulhu   a7, t0, a7
        sub     a0, a0, a5
        slli    a2, a2, 16
        sub     a0, a0, a3
        srai    a2, a2, 16
        and     a0, a0, t6
        add     a2, a2, a4
        add     a2, a2, a0
        li      a3, -126
        li      a4, 416
        lui     a0, 559271
        srli    a5, a6, 1
        srli    a6, a7, 2
        andi    a7, a7, -8
        andi    a6, a6, -2
        add     a6, a6, a7
        add     a5, a5, t0
        addi    a7, a0, 1909
        sub     a5, a5, a6
        li      a0, -126
        sw      a2, 48(a1)
        sw      a3, 52(a1)
        sw      a4, 56(a1)
        sw      a7, 60(a1)
        sw      a5, 64(a1)
        lw      s0, 28(sp)
        lw      s1, 24(sp)
        lw      s2, 20(sp)
        lw      s3, 16(sp)
        lw      s4, 12(sp)
        addi    sp, sp, 32
        ret

.L_MergedGlobals:
        .ascii  "\200\377\000\001\177\316!\371"
        .ascii  "\377\200\000\001\177\310!\007"
        .half   32768
        .half   32767
        .half   65535
        .half   1234
        .half   65535
        .half   32768
        .half   1
        .half   4321

sc = .L_MergedGlobals
uc = .L_MergedGlobals+8
sh = .L_MergedGlobals+16
ush = .L_MergedGlobals+24
bits = .L_MergedGlobals.1
r = .L_MergedGlobals.1+4

