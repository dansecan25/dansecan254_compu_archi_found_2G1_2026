main:
        addi    sp, sp, -208
        sw      ra, 204(sp)
        sw      s0, 200(sp)
        addi    s0, sp, 208
        li      a0, 0
        sw      a0, 12(sp)
        sw      a0, 196(sp)
        lui     a1, %hi(.L__const.main.local)
        addi    a1, a1, %lo(.L__const.main.local)
        addi    a0, sp, 148
        li      a2, 48
        call    memcpy
        lw      a1, 12(sp)
        addi    a0, sp, 68
        li      a2, 80
        call    memset
        lw      a0, 12(sp)
        lui     a1, 262208
        sw      a1, 60(sp)
        sw      a0, 56(sp)
        li      a1, -4
        sw      a1, 52(sp)
        li      a1, 3
        sw      a1, 48(sp)
        lui     a1, %hi(.L.str)
        addi    a1, a1, %lo(.L.str)
        sw      a1, 44(sp)
        sw      a0, 40(sp)
        j       .LBB0_1
.LBB0_1:
        lw      a1, 40(sp)
        li      a0, 11
        blt     a0, a1, .LBB0_10
        j       .LBB0_2
.LBB0_2:
        li      a0, 0
        sw      a0, 36(sp)
        j       .LBB0_3
.LBB0_3:
        lw      a0, 36(sp)
        lw      a2, 40(sp)
        li      a1, 11
        sub     a1, a1, a2
        bge     a0, a1, .LBB0_8
        j       .LBB0_4
.LBB0_4:
        lw      a0, 36(sp)
        slli    a1, a0, 2
        addi    a0, sp, 148
        add     a0, a0, a1
        lw      a1, 0(a0)
        lw      a0, 4(a0)
        bge     a0, a1, .LBB0_6
        j       .LBB0_5
.LBB0_5:
        lw      a0, 36(sp)
        slli    a0, a0, 2
        addi    a2, sp, 148
        add     a0, a0, a2
        lw      a0, 0(a0)
        sw      a0, 32(sp)
        lw      a0, 36(sp)
        slli    a0, a0, 2
        add     a1, a2, a0
        lw      a0, 4(a1)
        sw      a0, 0(a1)
        lw      a0, 32(sp)
        lw      a1, 36(sp)
        slli    a1, a1, 2
        add     a1, a1, a2
        sw      a0, 4(a1)
        j       .LBB0_6
.LBB0_6:
        j       .LBB0_7
.LBB0_7:
        lw      a0, 36(sp)
        addi    a0, a0, 1
        sw      a0, 36(sp)
        j       .LBB0_3
.LBB0_8:
        j       .LBB0_9
.LBB0_9:
        lw      a0, 40(sp)
        addi    a0, a0, 1
        sw      a0, 40(sp)
        j       .LBB0_1
.LBB0_10:
        li      a0, 0
        sw      a0, 28(sp)
        j       .LBB0_11
.LBB0_11:
        lw      a1, 28(sp)
        li      a0, 11
        blt     a0, a1, .LBB0_14
        j       .LBB0_12
.LBB0_12:
        lw      a0, 28(sp)
        slli    a2, a0, 2
        addi    a0, sp, 148
        add     a0, a0, a2
        lw      a0, 0(a0)
        addi    a1, sp, 68
        add     a1, a1, a2
        lw      a1, 0(a1)
        add     a0, a0, a1
        lui     a1, %hi(salida)
        addi    a1, a1, %lo(salida)
        add     a1, a1, a2
        sw      a0, 0(a1)
        j       .LBB0_13
.LBB0_13:
        lw      a0, 28(sp)
        addi    a0, a0, 1
        sw      a0, 28(sp)
        j       .LBB0_11
.LBB0_14:
        li      a0, 0
        sw      a0, 24(sp)
        j       .LBB0_15
.LBB0_15:
        lw      a1, 24(sp)
        li      a0, 2
        blt     a0, a1, .LBB0_18
        j       .LBB0_16
.LBB0_16:
        lw      a0, 24(sp)
        slli    a1, a0, 4
        lui     a0, %hi(global)
        addi    a0, a0, %lo(global)
        add     a2, a0, a1
        lw      a1, 60(sp)
        sw      a1, 12(a2)
        lw      a1, 56(sp)
        sw      a1, 8(a2)
        lw      a1, 52(sp)
        sw      a1, 4(a2)
        lw      a1, 48(sp)
        sw      a1, 0(a2)
        lw      a2, 24(sp)
        slli    a1, a2, 4
        add     a1, a1, a0
        lw      a0, 0(a1)
        add     a0, a0, a2
        sw      a0, 0(a1)
        j       .LBB0_17
.LBB0_17:
        lw      a0, 24(sp)
        addi    a0, a0, 1
        sw      a0, 24(sp)
        j       .LBB0_15
.LBB0_18:
        li      a0, 0
        sw      a0, 20(sp)
        j       .LBB0_19
.LBB0_19:
        lw      a1, 20(sp)
        li      a0, 3
        blt     a0, a1, .LBB0_22
        j       .LBB0_20
.LBB0_20:
        lw      a0, 20(sp)
        slli    a1, a0, 2
        addi    a0, sp, 148
        add     a0, a0, a1
        lw      a0, 0(a0)
        slli    a0, a0, 1
        call    clasificar
        lw      a1, 20(sp)
        slli    a1, a1, 2
        lui     a2, %hi(salida)
        addi    a2, a2, %lo(salida)
        add     a1, a1, a2
        sw      a0, 48(a1)
        j       .LBB0_21
.LBB0_21:
        lw      a0, 20(sp)
        addi    a0, a0, 1
        sw      a0, 20(sp)
        j       .LBB0_19
.LBB0_22:
        li      a0, 0
        sw      a0, 16(sp)
        j       .LBB0_23
.LBB0_23:
        lw      a0, 44(sp)
        lw      a1, 16(sp)
        add     a0, a0, a1
        lbu     a0, 0(a0)
        beqz    a0, .LBB0_25
        j       .LBB0_24
.LBB0_24:
        lw      a0, 44(sp)
        lw      a2, 16(sp)
        add     a0, a0, a2
        lbu     a0, 0(a0)
        addi    a1, a0, -32
        snez    a1, a1
        slli    a1, a1, 5
        sub     a0, a0, a1
        lui     a1, %hi(texto)
        addi    a1, a1, %lo(texto)
        add     a1, a1, a2
        sb      a0, 0(a1)
        lw      a0, 16(sp)
        addi    a0, a0, 1
        sw      a0, 16(sp)
        j       .LBB0_23
.LBB0_25:
        lw      a0, 16(sp)
        lui     a1, %hi(salida)
        addi    a1, a1, %lo(salida)
        lw      a1, 20(a1)
        add     a0, a0, a1
        lw      ra, 204(sp)
        lw      s0, 200(sp)
        addi    sp, sp, 208
        ret

clasificar:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        addi    s0, sp, 32
        sw      a0, 16(sp)
        lw      a1, 16(sp)
        sw      a1, 12(sp)
        li      a0, 5
        bltu    a0, a1, .LBB1_8
        lw      a0, 12(sp)
        slli    a1, a0, 2
        lui     a0, %hi(.LJTI1_0)
        addi    a0, a0, %lo(.LJTI1_0)
        add     a0, a0, a1
        lw      a0, 0(a0)
        jr      a0
.LBB1_2:
        li      a0, 11
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_3:
        li      a0, 22
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_4:
        li      a0, 33
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_5:
        li      a0, 44
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_6:
        li      a0, 55
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_7:
        li      a0, 66
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_8:
        li      a0, -1
        sw      a0, 20(sp)
        j       .LBB1_9
.LBB1_9:
        lw      a0, 20(sp)
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        addi    sp, sp, 32
        ret
.LJTI1_0:
        .word   .LBB1_2
        .word   .LBB1_3
        .word   .LBB1_4
        .word   .LBB1_5
        .word   .LBB1_6
        .word   .LBB1_7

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

.L.str:
        .asciz  "hola mundo"

salida:
        .zero   64

global:
        .zero   48

texto:
        .zero   32

