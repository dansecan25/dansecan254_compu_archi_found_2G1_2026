.LCPI0_0:
        .quad   0x3ff0000000000000
.LCPI0_1:
        .quad   0xbff0000000000000
.LCPI0_2:
        .quad   0x7fe1ccf385ebc8a0
main:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        addi    s0, sp, 16
        li      a0, 0
        sw      a0, 4(sp)
        sw      a0, 0(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 0(sp)
        li      a0, 7
        blt     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a2, 0(sp)
        slli    a0, a2, 3
        lui     a1, %hi(entradas)
        addi    a1, a1, %lo(entradas)
        add     a0, a0, a1
        fld     fa5, 0(a0)
        fcvt.w.d        a0, fa5, rtz
        slli    a3, a2, 2
        lui     a2, %hi(a_int)
        addi    a2, a2, %lo(a_int)
        add     a2, a2, a3
        sw      a0, 0(a2)
        lw      a2, 0(sp)
        slli    a0, a2, 3
        add     a0, a0, a1
        fld     fa5, 0(a0)
        fcvt.wu.d       a0, fa5, rtz
        slli    a3, a2, 2
        lui     a2, %hi(a_uint)
        addi    a2, a2, %lo(a_uint)
        add     a2, a2, a3
        sw      a0, 0(a2)
        lw      a0, 0(sp)
        slli    a2, a0, 3
        add     a1, a1, a2
        fld     fa5, 0(a1)
        fcvt.s.d        fa5, fa5
        slli    a1, a0, 2
        lui     a0, %hi(a_float)
        addi    a0, a0, %lo(a_float)
        add     a0, a0, a1
        fsw     fa5, 0(a0)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 0(sp)
        addi    a0, a0, 1
        sw      a0, 0(sp)
        j       .LBB0_1
.LBB0_4:
        lui     a0, %hi(cero)
        fld     fa5, %lo(cero)(a0)
        fld     fa4, %lo(cero)(a0)
        fdiv.d  fa5, fa5, fa4
        lui     a2, %hi(especiales)
        addi    a2, a2, %lo(especiales)
        fsd     fa5, 0(a2)
        fld     fa4, %lo(cero)(a0)
        lui     a1, %hi(.LCPI0_0)
        fld     fa5, %lo(.LCPI0_0)(a1)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 8(a2)
        fld     fa4, %lo(cero)(a0)
        lui     a0, %hi(.LCPI0_1)
        fld     fa5, %lo(.LCPI0_1)(a0)
        fdiv.d  fa5, fa5, fa4
        fsd     fa5, 16(a2)
        lui     a0, 269824
        addi    a0, a0, -1
        sw      a0, 28(a2)
        lui     a0, 1047552
        sw      a0, 24(a2)
        fld     fa5, 0(a2)
        feq.d   a0, fa5, fa5
        lui     a1, %hi(clases)
        addi    a1, a1, %lo(clases)
        sw      a0, 0(a1)
        fld     fa4, 8(a2)
        lui     a0, %hi(.LCPI0_2)
        fld     fa5, %lo(.LCPI0_2)(a0)
        flt.d   a0, fa5, fa4
        sw      a0, 4(a1)
        fld     fa5, 0(a2)
        fclass.d        a0, fa5
        andi    a0, a0, 768
        snez    a0, a0
        fld     fa5, 16(a2)
        fclass.d        a2, fa5
        andi    a2, a2, 129
        snez    a2, a2
        slli    a2, a2, 1
        or      a0, a0, a2
        sw      a0, 8(a1)
        lui     a0, 4096
        sw      a0, 12(a1)
        lw      a0, 0(a1)
        lw      a2, 4(a1)
        slli    a3, a2, 1
        slli    a2, a2, 3
        add     a2, a2, a3
        add     a0, a0, a2
        lw      a1, 8(a1)
        li      a2, 100
        mul     a1, a1, a2
        add     a0, a0, a1
        lw      ra, 12(sp)
        lw      s0, 8(sp)
        addi    sp, sp, 16
        ret

cero:
        .quad   0x0000000000000000

entradas:
        .quad   0x4004000000000000
        .quad   0xc004000000000000
        .quad   0x400d99999999999a
        .quad   0xc00d99999999999a
        .quad   0x4202a05f20000000
        .quad   0xc202a05f20000000
        .quad   0x3fdfffffffffffff
        .quad   0x41effffffffccccd

a_int:
        .zero   32

a_uint:
        .zero   32

a_float:
        .zero   32

especiales:
        .zero   32

clases:
        .zero   16

