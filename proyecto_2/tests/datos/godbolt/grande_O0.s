main:
        addi    sp, sp, -480
        sw      ra, 476(sp)
        sw      s0, 472(sp)
        addi    s0, sp, 480
        li      a1, 0
        sw      a1, 8(sp)
        sw      a1, -12(s0)
        addi    a0, sp, 68
        li      a2, 400
        call    memset
        lui     a1, %hi(.L__const.main.nombre)
        addi    a1, a1, %lo(.L__const.main.nombre)
        addi    a0, sp, 28
        li      a2, 40
        call    memcpy
        lw      a0, 8(sp)
        sw      a0, 24(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 24(sp)
        li      a0, 99
        blt     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        lw      a1, 24(sp)
        mul     a0, a1, a1
        lui     a2, 906877
        addi    a2, a2, -1881
        mulhu   a2, a0, a2
        srli    a2, a2, 5
        li      a3, 37
        mul     a2, a2, a3
        sub     a0, a0, a2
        slli    a2, a1, 2
        addi    a1, sp, 68
        add     a1, a1, a2
        sw      a0, 0(a1)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 24(sp)
        addi    a0, a0, 1
        sw      a0, 24(sp)
        j       .LBB0_1
.LBB0_4:
        li      a0, 0
        sw      a0, 20(sp)
        sw      a0, 16(sp)
        j       .LBB0_5
.LBB0_5:
        lw      a1, 16(sp)
        li      a0, 99
        blt     a0, a1, .LBB0_8
        j       .LBB0_6
.LBB0_6:
        lw      a0, 16(sp)
        slli    a1, a0, 2
        addi    a0, sp, 68
        add     a0, a0, a1
        lw      a1, 0(a0)
        lw      a0, 20(sp)
        add     a0, a0, a1
        sw      a0, 20(sp)
        j       .LBB0_7
.LBB0_7:
        lw      a0, 16(sp)
        addi    a0, a0, 1
        sw      a0, 16(sp)
        j       .LBB0_5
.LBB0_8:
        li      a0, 0
        sw      a0, 12(sp)
        j       .LBB0_9
.LBB0_9:
        lw      a1, 12(sp)
        addi    a0, sp, 28
        add     a0, a0, a1
        lbu     a0, 0(a0)
        beqz    a0, .LBB0_11
        j       .LBB0_10
.LBB0_10:
        lw      a0, 12(sp)
        addi    a0, a0, 1
        sw      a0, 12(sp)
        j       .LBB0_9
.LBB0_11:
        lw      a0, 20(sp)
        lui     a1, %hi(resultado)
        addi    a1, a1, %lo(resultado)
        sw      a0, 0(a1)
        lw      a0, 12(sp)
        sw      a0, 4(a1)
        lbu     a0, 31(sp)
        sw      a0, 8(a1)
        lw      a0, 20(sp)
        lw      ra, 476(sp)
        lw      s0, 472(sp)
        addi    sp, sp, 480
        ret

.L__const.main.nombre:
        .asciz  "simulador de riscv\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000"

resultado:
        .zero   12

