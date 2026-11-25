# Compilation provided by Compiler Explorer at https://godbolt.org/
        .attribute      4, 16
        .attribute      5, "rv32i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_zcf1p0"
        .file   "example.c"
        .file   0 "/app" "/app/example.c" md5 0x43589e1dad40b5c04932d891f0a5d5de
        .text
        .globl  suma
        .p2align        1
        .type   suma,@function
suma:
.Lfunc_begin0:
        .file   1 "example.c" md5 0x43589e1dad40b5c04932d891f0a5d5de
        .loc    1 5 0
        .cfi_sections .debug_frame
        .cfi_startproc
        addi    sp, sp, -32
        .cfi_def_cfa_offset 32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        .cfi_offset ra, -4
        .cfi_offset s0, -8
        addi    s0, sp, 32
        .cfi_def_cfa s0, 0
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        li      a0, 0
        .loc    1 6 9 prologue_end
        sw      a0, 12(sp)
.Ltmp1:
        .loc    1 7 14
        sw      a0, 8(sp)
        .loc    1 7 10 is_stmt 0
        j       .LBB0_1
.LBB0_1:
        .loc    1 7 21
        lw      a0, 8(sp)
        .loc    1 7 25
        lw      a1, 16(sp)
        .loc    1 7 5
        bge     a0, a1, .LBB0_4
        j       .LBB0_2
.LBB0_2:
        .loc    1 7 38
        lw      a0, 20(sp)
        .loc    1 7 40
        lw      a1, 8(sp)
        .loc    1 7 38
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a1, 0(a0)
        .loc    1 7 35
        lw      a0, 12(sp)
        add     a0, a0, a1
        sw      a0, 12(sp)
        .loc    1 7 33
        j       .LBB0_3
.LBB0_3:
        .loc    1 7 29
        lw      a0, 8(sp)
        addi    a0, a0, 1
        sw      a0, 8(sp)
        .loc    1 7 5
        j       .LBB0_1
.Ltmp5:
.LBB0_4:
        .loc    1 8 12 is_stmt 1
        lw      a0, 12(sp)
        .cfi_def_cfa sp, 32
        .loc    1 8 5 epilogue_begin is_stmt 0
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        .cfi_restore ra
        .cfi_restore s0
        addi    sp, sp, 32
        .cfi_def_cfa_offset 0
        ret
.Lfunc_end0:
        .size   suma, .Lfunc_end0-suma
        .cfi_endproc

        .globl  ordenar
        .p2align        1
        .type   ordenar,@function
ordenar:
.Lfunc_begin1:
        .loc    1 11 0 is_stmt 1
        .cfi_startproc
        addi    sp, sp, -32
        .cfi_def_cfa_offset 32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        .cfi_offset ra, -4
        .cfi_offset s0, -8
        addi    s0, sp, 32
        .cfi_def_cfa s0, 0
        sw      a0, 20(sp)
        sw      a1, 16(sp)
        li      a0, 0
.Ltmp7:
        .loc    1 12 14 prologue_end
        sw      a0, 12(sp)
        .loc    1 12 10 is_stmt 0
        j       .LBB1_1
.LBB1_1:
        .loc    1 12 21
        lw      a0, 12(sp)
        .loc    1 12 25
        lw      a1, 16(sp)
        .loc    1 12 27
        addi    a1, a1, -1
        .loc    1 12 5
        bge     a0, a1, .LBB1_10
        j       .LBB1_2
.LBB1_2:
.Ltmp10:
        .loc    1 13 18 is_stmt 1
        li      a0, 0
        sw      a0, 8(sp)
        .loc    1 13 14 is_stmt 0
        j       .LBB1_3
.LBB1_3:
        .loc    1 13 25
        lw      a0, 8(sp)
        .loc    1 13 29
        lw      a2, 16(sp)
        .loc    1 13 37
        lw      a1, 12(sp)
        .loc    1 13 35
        not     a1, a1
        add     a1, a1, a2
        .loc    1 13 9
        bge     a0, a1, .LBB1_8
        j       .LBB1_4
.LBB1_4:
        .loc    1 14 17 is_stmt 1
        lw      a0, 20(sp)
        .loc    1 14 19 is_stmt 0
        lw      a1, 8(sp)
        .loc    1 14 17
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a1, 0(a0)
        .loc    1 14 24
        lw      a0, 4(a0)
        .loc    1 14 22
        bge     a0, a1, .LBB1_6
        j       .LBB1_5
.LBB1_5:
.Ltmp14:
        .loc    1 14 44
        lw      a0, 20(sp)
        .loc    1 14 46
        lw      a1, 8(sp)
        .loc    1 14 44
        slli    a1, a1, 2
        add     a0, a0, a1
        lw      a0, 0(a0)
        .loc    1 14 40
        sw      a0, 4(sp)
        .loc    1 14 57
        lw      a0, 20(sp)
        .loc    1 14 59
        lw      a1, 8(sp)
        .loc    1 14 61
        slli    a1, a1, 2
        .loc    1 14 50
        add     a1, a1, a0
        .loc    1 14 57
        lw      a0, 4(a1)
        .loc    1 14 55
        sw      a0, 0(a1)
        .loc    1 14 78
        lw      a0, 4(sp)
        .loc    1 14 67
        lw      a2, 20(sp)
        .loc    1 14 69
        lw      a1, 8(sp)
        .loc    1 14 71
        slli    a1, a1, 2
        .loc    1 14 67
        add     a1, a1, a2
        .loc    1 14 76
        sw      a0, 4(a1)
        .loc    1 14 81
        j       .LBB1_6
.Ltmp15:
.LBB1_6:
        .loc    1 14 31
        j       .LBB1_7
.LBB1_7:
        .loc    1 13 41 is_stmt 1
        lw      a0, 8(sp)
        addi    a0, a0, 1
        sw      a0, 8(sp)
        .loc    1 13 9 is_stmt 0
        j       .LBB1_3
.LBB1_8:
        .loc    1 14 81 is_stmt 1
        j       .LBB1_9
.Ltmp18:
.LBB1_9:
        .loc    1 12 33
        lw      a0, 12(sp)
        addi    a0, a0, 1
        sw      a0, 12(sp)
        .loc    1 12 5 is_stmt 0
        j       .LBB1_1
.Ltmp19:
.LBB1_10:
        .cfi_def_cfa sp, 32
        .loc    1 15 1 epilogue_begin is_stmt 1
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        .cfi_restore ra
        .cfi_restore s0
        addi    sp, sp, 32
        .cfi_def_cfa_offset 0
        ret
.Lfunc_end1:
        .size   ordenar, .Lfunc_end1-ordenar
        .cfi_endproc

        .section        .rodata.cst8,"aM",@progbits,8
        .p2align        3, 0x0
        .type   .LCPI2_0,@object
.LCPI2_0:
        .quad   0x3fc0000000000000
        .size   .LCPI2_0, 8
        .text
        .globl  main
        .p2align        1
        .type   main,@function
main:
.Lfunc_begin2:
        .loc    1 17 0
        .cfi_startproc
        addi    sp, sp, -32
        .cfi_def_cfa_offset 32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        .cfi_offset ra, -4
        .cfi_offset s0, -8
        addi    s0, sp, 32
        .cfi_def_cfa s0, 0
        li      a0, 0
        sw      a0, 20(sp)
        .loc    1 18 5 prologue_end
        lui     a0, %hi(datos)
        addi    a0, a0, %lo(datos)
        sw      a0, 8(sp)
        li      a1, 8
        sw      a1, 12(sp)
        call    ordenar
        lw      a0, 8(sp)
        lw      a1, 12(sp)
        .loc    1 19 13
        call    suma
        .loc    1 19 9 is_stmt 0
        sw      a0, 16(sp)
        .loc    1 20 24 is_stmt 1
        lw      a0, 16(sp)
        .loc    1 20 16 is_stmt 0
        fcvt.d.w        fa5, a0
        lui     a0, %hi(.LCPI2_0)
        fld     fa4, %lo(.LCPI2_0)(a0)
        .loc    1 20 26
        fmul.d  fa5, fa5, fa4
        .loc    1 20 32
        lui     a0, %hi(escala)
        flw     fa4, %lo(escala)(a0)
        fcvt.d.s        fa4, fa4
        .loc    1 20 30
        fmul.d  fa5, fa5, fa4
        .loc    1 20 14
        lui     a0, %hi(promedio)
        fsd     fa5, %lo(promedio)(a0)
        .loc    1 21 12 is_stmt 1
        lw      a1, 16(sp)
        .loc    1 21 14 is_stmt 0
        slli    a0, a1, 1
        add     a0, a0, a1
        .loc    1 21 18
        srli    a1, a0, 31
        add     a0, a0, a1
        srai    a0, a0, 1
        .loc    1 21 22
        lui     a1, 599186
        addi    a1, a1, 1171
        mulhsu  a1, a0, a1
        srli    a2, a1, 31
        srai    a1, a1, 2
        add     a1, a1, a2
        slli    a2, a1, 3
        sub     a1, a1, a2
        add     a0, a0, a1
        .cfi_def_cfa sp, 32
        .loc    1 21 5 epilogue_begin
        lw      ra, 28(sp)
        lw      s0, 24(sp)
        .cfi_restore ra
        .cfi_restore s0
        addi    sp, sp, 32
        .cfi_def_cfa_offset 0
        ret
.Lfunc_end2:
        .size   main, .Lfunc_end2-main
        .cfi_endproc

        .type   datos,@object
        .data
        .globl  datos
        .p2align        2, 0x0
datos:
        .word   5
        .word   3
        .word   8
        .word   1
        .word   9
        .word   2
        .word   7
        .word   4
        .size   datos, 32

        .type   escala,@object
        .globl  escala
        .p2align        2, 0x0
escala:
        .word   0x3fc00000
        .size   escala, 4

        .type   promedio,@object
        .bss
        .globl  promedio
        .p2align        3, 0x0
promedio:
        .quad   0x0000000000000000
        .size   promedio, 8

        .section        .debug_abbrev,"",@progbits
        .byte   1
        .byte   17
        .byte   1
        .byte   37
        .byte   37
        .byte   19
        .byte   5
        .byte   3
        .byte   37
        .byte   114
        .byte   23
        .byte   16
        .byte   23
        .byte   27
        .byte   37
        .byte   17
        .byte   27
        .byte   18
        .byte   6
        .byte   115
        .byte   23
        .byte   0
        .byte   0
        .byte   2
        .byte   46
        .byte   1
        .byte   17
        .byte   27
        .byte   18
        .byte   6
        .byte   64
        .byte   24
        .byte   3
        .byte   37
        .byte   58
        .byte   11
        .byte   59
        .byte   11
        .byte   39
        .byte   25
        .byte   73
        .byte   19
        .byte   63
        .byte   25
        .byte   0
        .byte   0
        .byte   3
        .byte   5
        .byte   0
        .byte   2
        .byte   24
        .byte   3
        .byte   37
        .byte   58
        .byte   11
        .byte   59
        .byte   11
        .byte   73
        .byte   19
        .byte   0
        .byte   0
        .byte   4
        .byte   52
        .byte   0
        .byte   2
        .byte   24
        .byte   3
        .byte   37
        .byte   58
        .byte   11
        .byte   59
        .byte   11
        .byte   73
        .byte   19
        .byte   0
        .byte   0
        .byte   5
        .byte   11
        .byte   1
        .byte   17
        .byte   27
        .byte   18
        .byte   6
        .byte   0
        .byte   0
        .byte   6
        .byte   46
        .byte   1
        .byte   17
        .byte   27
        .byte   18
        .byte   6
        .byte   64
        .byte   24
        .byte   3
        .byte   37
        .byte   58
        .byte   11
        .byte   59
        .byte   11
        .byte   39
        .byte   25
        .byte   63
        .byte   25
        .byte   0
        .byte   0
        .byte   7
        .byte   52
        .byte   0
        .byte   3
        .byte   37
        .byte   73
        .byte   19
        .byte   63
        .byte   25
        .byte   58
        .byte   11
        .byte   59
        .byte   11
        .byte   2
        .byte   24
        .byte   0
        .byte   0
        .byte   8
        .byte   1
        .byte   1
        .byte   73
        .byte   19
        .byte   0
        .byte   0
        .byte   9
        .byte   33
        .byte   0
        .byte   73
        .byte   19
        .byte   55
        .byte   11
        .byte   0
        .byte   0
        .byte   10
        .byte   36
        .byte   0
        .byte   3
        .byte   37
        .byte   62
        .byte   11
        .byte   11
        .byte   11
        .byte   0
        .byte   0
        .byte   11
        .byte   36
        .byte   0
        .byte   3
        .byte   37
        .byte   11
        .byte   11
        .byte   62
        .byte   11
        .byte   0
        .byte   0
        .byte   12
        .byte   15
        .byte   0
        .byte   73
        .byte   19
        .byte   0
        .byte   0
        .byte   0
        .section        .debug_info,"",@progbits
        .word   .Ldebug_info_end0-.Ldebug_info_start0
.Ldebug_info_start0:
        .half   5
        .byte   1
        .byte   4
        .word   .debug_abbrev
        .byte   1
        .byte   0
        .half   29
        .byte   1
        .word   .Lstr_offsets_base0
        .word   .Lline_table_start0
        .byte   2
        .byte   0
        .word   .Lfunc_end2-.Lfunc_begin0
        .word   .Laddr_table_base0
        .byte   2
        .byte   0
        .word   .Lfunc_end0-.Lfunc_begin0
        .byte   1
        .byte   88
        .byte   10
        .byte   1
        .byte   5

        .word   240

        .byte   3
        .byte   2
        .byte   114
        .byte   20
        .byte   13
        .byte   1
        .byte   5
        .word   278
        .byte   3
        .byte   2
        .byte   114
        .byte   16
        .byte   14
        .byte   1
        .byte   5
        .word   240
        .byte   4
        .byte   2
        .byte   114
        .byte   12
        .byte   15
        .byte   1
        .byte   6
        .word   240
        .byte   5
        .byte   1
        .word   .Ltmp5-.Ltmp1
        .byte   4
        .byte   2
        .byte   114
        .byte   8
        .byte   16
        .byte   1
        .byte   7
        .word   240
        .byte   0
        .byte   0
        .byte   6
        .byte   2
        .word   .Lfunc_end1-.Lfunc_begin1
        .byte   1
        .byte   88
        .byte   11
        .byte   1
        .byte   11

        .byte   3
        .byte   2
        .byte   114
        .byte   20
        .byte   13
        .byte   1
        .byte   11
        .word   278
        .byte   3
        .byte   2
        .byte   114
        .byte   16
        .byte   14
        .byte   1
        .byte   11
        .word   240
        .byte   5
        .byte   3
        .word   .Ltmp19-.Ltmp7
        .byte   4
        .byte   2
        .byte   114
        .byte   12
        .byte   16
        .byte   1
        .byte   12
        .word   240
        .byte   5
        .byte   4
        .word   .Ltmp18-.Ltmp10
        .byte   4
        .byte   2
        .byte   114
        .byte   8
        .byte   17
        .byte   1
        .byte   13
        .word   240
        .byte   5
        .byte   5
        .word   .Ltmp15-.Ltmp14
        .byte   4
        .byte   2
        .byte   114
        .byte   4
        .byte   18
        .byte   1
        .byte   14
        .word   240
        .byte   0
        .byte   0
        .byte   0
        .byte   0
        .byte   2
        .byte   6
        .word   .Lfunc_end2-.Lfunc_begin2
        .byte   1
        .byte   88
        .byte   12
        .byte   1
        .byte   17

        .word   240

        .byte   4
        .byte   2
        .byte   114
        .byte   16
        .byte   15
        .byte   1
        .byte   19
        .word   240
        .byte   0
        .byte   7
        .byte   3
        .word   228

        .byte   1
        .byte   1
        .byte   2
        .byte   161
        .byte   7
        .byte   8
        .word   240
        .byte   9
        .word   244
        .byte   8
        .byte   0
        .byte   10
        .byte   4
        .byte   5
        .byte   4
        .byte   11
        .byte   5
        .byte   8
        .byte   7
        .byte   7
        .byte   6
        .word   259

        .byte   1
        .byte   2
        .byte   2
        .byte   161
        .byte   8
        .byte   10
        .byte   7
        .byte   4
        .byte   4
        .byte   7
        .byte   8
        .word   274

        .byte   1
        .byte   3
        .byte   2
        .byte   161
        .byte   9
        .byte   10
        .byte   9
        .byte   4
        .byte   8
        .byte   12
        .word   240
        .byte   0
.Ldebug_info_end0:
        .section        .debug_str_offsets,"",@progbits
        .word   80
        .half   5
        .half   0
.Lstr_offsets_base0:
        .section        .debug_str,"MS",@progbits,1
.Linfo_string0:
        .asciz  "clang version 24.0.0git (https://github.com/llvm/llvm-project.git 745eb71a81d4971c06b89f1085f01fa4fe1dbb50)"
.Linfo_string1:
        .asciz  "/app/example.c"
.Linfo_string2:
        .asciz  "/app"
.Linfo_string3:
        .asciz  "datos"
.Linfo_string4:
        .asciz  "int"
.Linfo_string5:
        .asciz  "__ARRAY_SIZE_TYPE__"
.Linfo_string6:
        .asciz  "escala"
.Linfo_string7:
        .asciz  "float"
.Linfo_string8:
        .asciz  "promedio"
.Linfo_string9:
        .asciz  "double"
.Linfo_string10:
        .asciz  "suma"
.Linfo_string11:
        .asciz  "ordenar"
.Linfo_string12:
        .asciz  "main"
.Linfo_string13:
        .asciz  "v"
.Linfo_string14:
        .asciz  "n"
.Linfo_string15:
        .asciz  "s"
.Linfo_string16:
        .asciz  "i"
.Linfo_string17:
        .asciz  "j"
.Linfo_string18:
        .asciz  "t"
        .section        .debug_str_offsets,"",@progbits
        .word   .Linfo_string0
        .word   .Linfo_string1
        .word   .Linfo_string2
        .word   .Linfo_string3
        .word   .Linfo_string4
        .word   .Linfo_string5
        .word   .Linfo_string6
        .word   .Linfo_string7
        .word   .Linfo_string8
        .word   .Linfo_string9
        .word   .Linfo_string10
        .word   .Linfo_string11
        .word   .Linfo_string12
        .word   .Linfo_string13
        .word   .Linfo_string14
        .word   .Linfo_string15
        .word   .Linfo_string16
        .word   .Linfo_string17
        .word   .Linfo_string18
        .section        .debug_addr,"",@progbits
        .word   .Ldebug_addr_end0-.Ldebug_addr_start0
.Ldebug_addr_start0:
        .half   5
        .byte   4
        .byte   0
.Laddr_table_base0:
        .word   .Lfunc_begin0
        .word   .Ltmp1
        .word   .Lfunc_begin1
        .word   .Ltmp7
        .word   .Ltmp10
        .word   .Ltmp14
        .word   .Lfunc_begin2
        .word   datos
        .word   escala
        .word   promedio
.Ldebug_addr_end0:
        .ident  "clang version 24.0.0git (https://github.com/llvm/llvm-project.git 745eb71a81d4971c06b89f1085f01fa4fe1dbb50)"
        .section        ".note.GNU-stack","",@progbits
        .addrsig
        .addrsig_sym suma
        .addrsig_sym ordenar
        .addrsig_sym datos
        .addrsig_sym escala
        .addrsig_sym promedio
        .section        .debug_line,"",@progbits
.Lline_table_start0:
