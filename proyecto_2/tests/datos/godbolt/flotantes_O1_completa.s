        .attribute      4, 16
        .attribute      5, "rv32i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_zcf1p0"
        .file   "example.c"
        .file   0 "/app" "/app/example.c" md5 0xf1b6dd43491ac5dc9e0027140c96d590
        .text
        .globl  promedio                        # -- Begin function promedio
        .p2align        1
        .type   promedio,@function
promedio:                               # @promedio
.Lfunc_begin0:
        .file   1 "example.c" md5 0xf1b6dd43491ac5dc9e0027140c96d590
        .loc    1 7 0                           # example.c:7:0
        .cfi_sections .debug_frame
        .cfi_startproc
# %bb.0:
        #DEBUG_VALUE: promedio:v <- $x10
        #DEBUG_VALUE: promedio:n <- $x11
        #DEBUG_VALUE: promedio:s <- 0.000000e+00
        #DEBUG_VALUE: i <- 0
        fcvt.d.w        fa5, zero
.Ltmp0:
        .loc    1 9 5 prologue_end              # example.c:9:5
        blez    a1, .LBB0_3
.Ltmp1:
# %bb.1:
        #DEBUG_VALUE: i <- 0
        #DEBUG_VALUE: promedio:s <- 0.000000e+00
        #DEBUG_VALUE: promedio:n <- $x11
        #DEBUG_VALUE: promedio:v <- $x10
        slli    a2, a1, 3
        add     a2, a2, a0
.Ltmp2:
.LBB0_2:                                # =>This Inner Loop Header: Depth=1
        #DEBUG_VALUE: promedio:n <- $x11
        #DEBUG_VALUE: promedio:s <- $f15_d
        #DEBUG_VALUE: i <- undef
        .loc    1 9 38                          # example.c:9:38
        fld     fa4, 0(a0)
        .loc    1 9 35 is_stmt 0                # example.c:9:35
        fadd.d  fa5, fa5, fa4
.Ltmp3:
        #DEBUG_VALUE: promedio:s <- $f15_d
        .loc    1 9 23 is_stmt 1                # example.c:9:23
        addi    a0, a0, 8
.Ltmp4:
        #DEBUG_VALUE: promedio:v <- [DW_OP_LLVM_entry_value 1] $x10
        .loc    1 9 5                           # example.c:9:5
        bne     a0, a2, .LBB0_2
.Ltmp5:
.LBB0_3:
        #DEBUG_VALUE: promedio:n <- $x11
        .loc    1 10 16                         # example.c:10:16
        fcvt.d.w        fa4, a1
        .loc    1 10 14 is_stmt 0               # example.c:10:14
        fdiv.d  fa0, fa5, fa4
        .loc    1 10 5                          # example.c:10:5
        ret
.Ltmp6:
.Lfunc_end0:
        .size   promedio, .Lfunc_end0-promedio
        .cfi_endproc
                                        # -- End function
        .section        .rodata.cst8,"aM",@progbits,8
        .p2align        3, 0x0                          # -- Begin function polinomio
        .type   .LCPI1_0,@object
.LCPI1_0:
        .quad   0x4008000000000000              # double 3
        .size   .LCPI1_0, 8
        .type   .LCPI1_1,@object
.LCPI1_1:
        .quad   0xc004000000000000              # double -2.5
        .size   .LCPI1_1, 8
        .type   .LCPI1_2,@object
.LCPI1_2:
        .quad   0x3ff0000000000000              # double 1
        .size   .LCPI1_2, 8
        .text
        .globl  polinomio
        .p2align        1
        .type   polinomio,@function
polinomio:                              # @polinomio
.Lfunc_begin1:
        .loc    1 13 0 is_stmt 1                # example.c:13:0
        .cfi_startproc
# %bb.0:
        #DEBUG_VALUE: polinomio:x <- $f10_d
        lui     a0, %hi(.LCPI1_0)
        fld     fa5, %lo(.LCPI1_0)(a0)
        lui     a0, %hi(.LCPI1_1)
        fld     fa4, %lo(.LCPI1_1)(a0)
.Ltmp7:
        .loc    1 13 41 prologue_end            # example.c:13:41
        fmul.d  fa5, fa0, fa5
        .loc    1 13 49 is_stmt 0               # example.c:13:49
        fmul.d  fa4, fa0, fa4
        fmadd.d fa5, fa5, fa0, fa4
        lui     a0, %hi(.LCPI1_2)
        fld     fa4, %lo(.LCPI1_2)(a0)
        .loc    1 13 59                         # example.c:13:59
        fadd.d  fa0, fa5, fa4
.Ltmp8:
        #DEBUG_VALUE: polinomio:x <- [DW_OP_LLVM_entry_value 1] $f10_d
        .loc    1 13 30                         # example.c:13:30
        ret
.Ltmp9:
.Lfunc_end1:
        .size   polinomio, .Lfunc_end1-polinomio
        .cfi_endproc
                                        # -- End function
        .section        .rodata.cst8,"aM",@progbits,8
        .p2align        3, 0x0                          # -- Begin function main
        .type   .LCPI2_0,@object
.LCPI2_0:
        .quad   0x4018000000000000              # double 6
        .size   .LCPI2_0, 8
        .type   .LCPI2_1,@object
.LCPI2_1:
        .quad   0x4008000000000000              # double 3
        .size   .LCPI2_1, 8
        .type   .LCPI2_2,@object
.LCPI2_2:
        .quad   0xc004000000000000              # double -2.5
        .size   .LCPI2_2, 8
        .type   .LCPI2_3,@object
.LCPI2_3:
        .quad   0x3ff0000000000000              # double 1
        .size   .LCPI2_3, 8
        .type   .LCPI2_4,@object
.LCPI2_4:
        .quad   0x401f000000000000              # double 7.75
        .size   .LCPI2_4, 8
        .type   .LCPI2_5,@object
.LCPI2_5:
        .quad   0x4059000000000000              # double 100
        .size   .LCPI2_5, 8
        .text
        .globl  main
        .p2align        1
        .type   main,@function
main:                                   # @main
.Lfunc_begin2:
        .loc    1 15 0 is_stmt 1                # example.c:15:0
        .cfi_startproc
# %bb.0:
        fcvt.d.w        fa5, zero
        #DEBUG_VALUE: promedio:v <- [DW_OP_plus_uconst 16] @_MergedGlobals
        #DEBUG_VALUE: promedio:n <- 6
        #DEBUG_VALUE: promedio:s <- 0.000000e+00
        #DEBUG_VALUE: i <- 0
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        addi    a1, a0, 16
        addi    a2, a0, 64
.LBB2_1:                                # =>This Inner Loop Header: Depth=1
.Ltmp10:
        #DEBUG_VALUE: promedio:n <- 6
        #DEBUG_VALUE: promedio:v <- [DW_OP_plus_uconst 16] @_MergedGlobals
        #DEBUG_VALUE: promedio:s <- $f15_d
        #DEBUG_VALUE: i <- undef
        .loc    1 9 38 prologue_end             # example.c:9:38 @[ example.c:16:21 ]
        fld     fa4, 0(a1)
        .loc    1 9 35 is_stmt 0                # example.c:9:35 @[ example.c:16:21 ]
        fadd.d  fa5, fa5, fa4
.Ltmp11:
        #DEBUG_VALUE: promedio:s <- $f15_d
        .loc    1 9 23 is_stmt 1                # example.c:9:23 @[ example.c:16:21 ]
        addi    a1, a1, 8
.Ltmp12:
        .loc    1 9 5                           # example.c:9:5 @[ example.c:16:21 ]
        bne     a1, a2, .LBB2_1
.Ltmp13:
# %bb.2:
        #DEBUG_VALUE: promedio:s <- $f15_d
        #DEBUG_VALUE: promedio:n <- 6
        #DEBUG_VALUE: promedio:v <- [DW_OP_plus_uconst 16] @_MergedGlobals
        .loc    1 0 5 is_stmt 0                 # example.c:0:5
        lui     a1, %hi(.LCPI2_0)
        fld     fa4, %lo(.LCPI2_0)(a1)
        .loc    1 10 14 is_stmt 1               # example.c:10:14 @[ example.c:16:21 ]
        fdiv.d  fa4, fa5, fa4
.Ltmp14:
        .loc    1 18 36 is_stmt 0               # example.c:18:36
        fld     fa5, 32(a0)
.Ltmp15:
        .loc    1 17 31                         # example.c:17:31
        fld     fa2, 40(a0)
        .loc    1 18 21                         # example.c:18:21
        fsqrt.d fa0, fa5
        lui     a1, %hi(.LCPI2_1)
        fld     fa3, %lo(.LCPI2_1)(a1)
        lui     a1, %hi(.LCPI2_2)
        fld     fa1, %lo(.LCPI2_2)(a1)
.Ltmp16:
        #DEBUG_VALUE: polinomio:x <- $f12_d
        .loc    1 13 41                         # example.c:13:41 @[ example.c:17:21 ]
        fmul.d  ft0, fa2, fa3
        .loc    1 13 49                         # example.c:13:49 @[ example.c:17:21 ]
        fmul.d  fa1, fa2, fa1
        fmadd.d fa2, ft0, fa2, fa1
.Ltmp17:
        .loc    1 0 49                          # example.c:0:49
        lui     a1, %hi(.LCPI2_3)
        fld     fa1, %lo(.LCPI2_3)(a1)
.Ltmp18:
        .loc    1 18 19                         # example.c:18:19
        feq.d   a2, fa0, fa0
.Ltmp19:
        .loc    1 13 59 is_stmt 1               # example.c:13:59 @[ example.c:17:21 ]
        fadd.d  fa2, fa2, fa1
.Ltmp20:
        .loc    1 16 19                         # example.c:16:19
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        fsd     fa4, 40(a1)
        .loc    1 17 19                         # example.c:17:19
        fsd     fa2, 48(a1)
        .loc    1 18 19 is_stmt 0               # example.c:18:19
        beqz    a2, .LBB2_8
.Ltmp21:
.LBB2_3:
        .loc    1 21 30                         # example.c:21:30
        fdiv.d  fa3, fa5, fa3
        .loc    1 20 41                         # example.c:20:41
        fld     fa5, 56(a0)
        lui     a2, %hi(.LCPI2_4)
        .loc    1 20 30                         # example.c:20:30
        fld     fa2, 24(a0)
        .loc    1 20 54                         # example.c:20:54
        fld     fa1, 48(a0)
        fld     ft0, %lo(.LCPI2_4)(a2)
        .loc    1 20 39                         # example.c:20:39
        flt.d   a2, fa2, fa5
        .loc    1 20 63                         # example.c:20:63
        fle.d   a3, ft0, fa1
        .loc    1 19 32                         # example.c:19:32
        flw     ft0, 4(a0)
        .loc    1 19 21                         # example.c:19:21
        fld     ft1, 16(a0)
        .loc    1 20 21                         # example.c:20:21
        fcvt.d.w        ft2, a2
        .loc    1 20 53                         # example.c:20:53
        fcvt.d.w        ft3, a3
        .loc    1 19 32                         # example.c:19:32
        fcvt.d.s        ft0, ft0
        .loc    1 22 33                         # example.c:22:33
        fabs.d  fa2, fa2
        .loc    1 20 51                         # example.c:20:51
        fadd.d  ft2, ft2, ft3
        .loc    1 19 30                         # example.c:19:30
        fmul.d  ft0, ft1, ft0
        .loc    1 22 31                         # example.c:22:31
        fsub.d  fa2, fa2, fa1
        lui     a2, 258048
        .loc    1 23 21                         # example.c:23:21
        fmin.d  fa1, ft1, fa5
        fmv.w.x fa5, a2
        .loc    1 18 19 is_stmt 1               # example.c:18:19
        fsd     fa0, 56(a1)
        .loc    1 19 19                         # example.c:19:19
        fsd     ft0, 64(a1)
        .loc    1 20 19                         # example.c:20:19
        fsd     ft2, 72(a1)
        .loc    1 21 19                         # example.c:21:19
        fsd     fa3, 80(a1)
        .loc    1 22 19                         # example.c:22:19
        fsd     fa2, 88(a1)
        .loc    1 23 19                         # example.c:23:19
        fsd     fa1, 96(a1)
        #DEBUG_VALUE: i <- 0
        addi    a2, a0, 16
.LBB2_4:                                # =>This Inner Loop Header: Depth=1
.Ltmp22:
        #DEBUG_VALUE: i <- undef
        .loc    1 24 51 is_stmt 0               # example.c:24:51
        flw     fa3, 0(a0)
        .loc    1 24 75                         # example.c:24:75
        fmadd.s fa3, fa3, fa3, fa5
        .loc    1 24 23 is_stmt 1               # example.c:24:23
        addi    a0, a0, 4
        .loc    1 24 49                         # example.c:24:49
        fsw     fa3, 0(a1)
        .loc    1 24 23                         # example.c:24:23
        addi    a1, a1, 4
.Ltmp23:
        .loc    1 24 5                          # example.c:24:5
        bne     a0, a2, .LBB2_4
.Ltmp24:
# %bb.5:
        .loc    1 0 5 is_stmt 0                 # example.c:0:5
        lui     a0, %hi(.LCPI2_1)
        fld     fa5, %lo(.LCPI2_1)(a0)
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        addi    a1, a0, 16
        lui     a2, %hi(.L_MergedGlobals.1+16)
        addi    a2, a2, %lo(.L_MergedGlobals.1+16)
        addi    a3, a0, 64
.LBB2_6:                                # =>This Inner Loop Header: Depth=1
.Ltmp25:
        #DEBUG_VALUE: i <- undef
        .loc    1 25 52                         # example.c:25:52
        fld     fa3, 0(a1)
        .loc    1 25 61                         # example.c:25:61
        fmul.d  fa3, fa3, fa5
        .loc    1 25 46                         # example.c:25:46
        fcvt.w.d        a4, fa3, rtz
        .loc    1 25 23 is_stmt 1               # example.c:25:23
        addi    a1, a1, 8
        .loc    1 25 44                         # example.c:25:44
        sw      a4, 0(a2)
        .loc    1 25 23                         # example.c:25:23
        addi    a2, a2, 4
.Ltmp26:
        .loc    1 25 5                          # example.c:25:5
        bne     a1, a3, .LBB2_6
.Ltmp27:
# %bb.7:
        .loc    1 0 5 is_stmt 0                 # example.c:0:5
        lui     a1, %hi(.LCPI2_5)
        fld     fa5, %lo(.LCPI2_5)(a1)
        .loc    1 27 32                         # example.c:27:32
        fmul.d  fa5, fa4, fa5
        .loc    1 26 29 is_stmt 1               # example.c:26:29
        flw     fa4, 12(a0)
        .loc    1 26 18 is_stmt 0               # example.c:26:18
        fcvt.wu.s       a0, fa4, rtz
.Ltmp28:
        #DEBUG_VALUE: main:u <- $x10
        .loc    1 27 12 is_stmt 1               # example.c:27:12
        fcvt.w.d        a1, fa5, rtz
        .loc    1 27 39 is_stmt 0               # example.c:27:39
        add     a0, a0, a1
.Ltmp29:
        .loc    1 27 5                          # example.c:27:5
        ret
.LBB2_8:
        .loc    1 0 5                           # example.c:0:5
        addi    sp, sp, -32
        .cfi_def_cfa_offset 32
        sw      ra, 28(sp)                      # 4-byte Folded Spill
        .cfi_offset ra, -4
        .loc    1 18 19 is_stmt 1               # example.c:18:19
        fmv.d   fa0, fa5
        fsd     fa5, 16(sp)                     # 8-byte Folded Spill
        fsd     fa4, 0(sp)                      # 8-byte Folded Spill
        fsd     fa3, 8(sp)                      # 8-byte Folded Spill
        call    sqrt
.Ltmp30:
        .loc    1 0 19 is_stmt 0                # example.c:0:19
        fld     fa3, 8(sp)                      # 8-byte Folded Reload
        lui     a1, %hi(.L_MergedGlobals.1)
        addi    a1, a1, %lo(.L_MergedGlobals.1)
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        fld     fa4, 0(sp)                      # 8-byte Folded Reload
        fld     fa5, 16(sp)                     # 8-byte Folded Reload
        lw      ra, 28(sp)                      # 4-byte Folded Reload
        .cfi_restore ra
        addi    sp, sp, 32
        .cfi_def_cfa_offset 0
        j       .LBB2_3
.Ltmp31:
.Lfunc_end2:
        .size   main, .Lfunc_end2-main
        .cfi_endproc
                                        # -- End function
        .type   .L_MergedGlobals,@object        # @_MergedGlobals
        .data
        .p2align        3, 0x0
.L_MergedGlobals:
        .word   0x3fc00000                      # float 1.5
        .word   0x3e99999a                      # float 0.300000012
        .word   0xc0000000                      # float -2
        .word   0x42c88000                      # float 100.25
        .quad   0x400c000000000000              # double 3.5
        .quad   0xbff4000000000000              # double -1.25
        .quad   0x4024000000000000              # double 10
        .quad   0x3fb999999999999a              # double 0.10000000000000001
        .quad   0x401f000000000000              # double 7.75
        .quad   0xc004000000000000              # double -2.5
        .size   .L_MergedGlobals, 64

        .type   .L_MergedGlobals.1,@object      # @_MergedGlobals.1
        .local  .L_MergedGlobals.1
        .comm   .L_MergedGlobals.1,104,8
        .globl  escalas
escalas = .L_MergedGlobals
        .size   escalas, 16
        .globl  datos
datos = .L_MergedGlobals+16
        .size   datos, 48
        .globl  resultados_f
resultados_f = .L_MergedGlobals.1
        .size   resultados_f, 16
        .globl  enteros
enteros = .L_MergedGlobals.1+16
        .size   enteros, 24
        .globl  resultados
resultados = .L_MergedGlobals.1+40
        .size   resultados, 64
        .section        .debug_loclists,"",@progbits
        .word   .Ldebug_list_header_end0-.Ldebug_list_header_start0 # Length
.Ldebug_list_header_start0:
        .half   5                               # Version
        .byte   4                               # Address size
        .byte   0                               # Segment selector size
        .word   6                               # Offset entry count
.Lloclists_table_base0:
        .word   .Ldebug_loc0-.Lloclists_table_base0
        .word   .Ldebug_loc1-.Lloclists_table_base0
        .word   .Ldebug_loc2-.Lloclists_table_base0
        .word   .Ldebug_loc3-.Lloclists_table_base0
        .word   .Ldebug_loc4-.Lloclists_table_base0
        .word   .Ldebug_loc5-.Lloclists_table_base0
.Ldebug_loc0:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Lfunc_begin0-.Lfunc_begin0    #   starting offset
        .uleb128 .Ltmp2-.Lfunc_begin0           #   ending offset
        .byte   1                               # Loc expr size
        .byte   90                              # DW_OP_reg10
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp4-.Lfunc_begin0           #   starting offset
        .uleb128 .Ltmp5-.Lfunc_begin0           #   ending offset
        .byte   4                               # Loc expr size
        .byte   163                             # DW_OP_entry_value
        .byte   1                               # 1
        .byte   90                              # DW_OP_reg10
        .byte   159                             # DW_OP_stack_value
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_loc1:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Lfunc_begin0-.Lfunc_begin0    #   starting offset
        .uleb128 .Ltmp2-.Lfunc_begin0           #   ending offset
        .byte   10                              # Loc expr size
        .byte   158                             # DW_OP_implicit_value
        .byte   8                               # 8
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   0                               #  
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp2-.Lfunc_begin0           #   starting offset
        .uleb128 .Ltmp5-.Lfunc_begin0           #   ending offset
        .byte   2                               # Loc expr size
        .byte   144                             # DW_OP_regx
        .byte   47                              # 47
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_loc2:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Lfunc_begin0-.Lfunc_begin0    #   starting offset
        .uleb128 .Ltmp2-.Lfunc_begin0           #   ending offset
        .byte   3                               # Loc expr size
        .byte   17                              # DW_OP_consts
        .byte   0                               # 0
        .byte   159                             # DW_OP_stack_value
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_loc3:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Lfunc_begin1-.Lfunc_begin0    #   starting offset
        .uleb128 .Ltmp8-.Lfunc_begin0           #   ending offset
        .byte   2                               # Loc expr size
        .byte   144                             # DW_OP_regx
        .byte   42                              # 42
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp8-.Lfunc_begin0           #   starting offset
        .uleb128 .Lfunc_end1-.Lfunc_begin0      #   ending offset
        .byte   5                               # Loc expr size
        .byte   163                             # DW_OP_entry_value
        .byte   2                               # 2
        .byte   144                             # DW_OP_regx
        .byte   42                              # 42
        .byte   159                             # DW_OP_stack_value
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_loc4:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp16-.Lfunc_begin0          #   starting offset
        .uleb128 .Ltmp17-.Lfunc_begin0          #   ending offset
        .byte   2                               # Loc expr size
        .byte   144                             # DW_OP_regx
        .byte   44                              # 44
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_loc5:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp28-.Lfunc_begin0          #   starting offset
        .uleb128 .Ltmp29-.Lfunc_begin0          #   ending offset
        .byte   1                               # Loc expr size
        .byte   90                              # DW_OP_reg10
        .byte   0                               # DW_LLE_end_of_list
.Ldebug_list_header_end0:
        .section        .debug_abbrev,"",@progbits
        .byte   1                               # Abbreviation Code
        .byte   17                              # DW_TAG_compile_unit
        .byte   1                               # DW_CHILDREN_yes
        .byte   37                              # DW_AT_producer
        .byte   37                              # DW_FORM_strx1
        .byte   19                              # DW_AT_language
        .byte   5                               # DW_FORM_data2
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   114                             # DW_AT_str_offsets_base
        .byte   23                              # DW_FORM_sec_offset
        .byte   16                              # DW_AT_stmt_list
        .byte   23                              # DW_FORM_sec_offset
        .byte   27                              # DW_AT_comp_dir
        .byte   37                              # DW_FORM_strx1
        .ascii  "\341\177"                      # DW_AT_APPLE_optimized
        .byte   25                              # DW_FORM_flag_present
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   115                             # DW_AT_addr_base
        .byte   23                              # DW_FORM_sec_offset
        .byte   116                             # DW_AT_rnglists_base
        .byte   23                              # DW_FORM_sec_offset
        .ascii  "\214\001"                      # DW_AT_loclists_base
        .byte   23                              # DW_FORM_sec_offset
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   2                               # Abbreviation Code
        .byte   46                              # DW_TAG_subprogram
        .byte   1                               # DW_CHILDREN_yes
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   64                              # DW_AT_frame_base
        .byte   24                              # DW_FORM_exprloc
        .byte   122                             # DW_AT_call_all_calls
        .byte   25                              # DW_FORM_flag_present
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   3                               # Abbreviation Code
        .byte   5                               # DW_TAG_formal_parameter
        .byte   0                               # DW_CHILDREN_no
        .byte   2                               # DW_AT_location
        .byte   34                              # DW_FORM_loclistx
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   4                               # Abbreviation Code
        .byte   5                               # DW_TAG_formal_parameter
        .byte   0                               # DW_CHILDREN_no
        .byte   2                               # DW_AT_location
        .byte   24                              # DW_FORM_exprloc
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   5                               # Abbreviation Code
        .byte   52                              # DW_TAG_variable
        .byte   0                               # DW_CHILDREN_no
        .byte   2                               # DW_AT_location
        .byte   34                              # DW_FORM_loclistx
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   6                               # Abbreviation Code
        .byte   11                              # DW_TAG_lexical_block
        .byte   1                               # DW_CHILDREN_yes
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   7                               # Abbreviation Code
        .byte   46                              # DW_TAG_subprogram
        .byte   1                               # DW_CHILDREN_yes
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   39                              # DW_AT_prototyped
        .byte   25                              # DW_FORM_flag_present
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   63                              # DW_AT_external
        .byte   25                              # DW_FORM_flag_present
        .ascii  "\341\177"                      # DW_AT_APPLE_optimized
        .byte   25                              # DW_FORM_flag_present
        .byte   32                              # DW_AT_inline
        .byte   33                              # DW_FORM_implicit_const
        .byte   1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   8                               # Abbreviation Code
        .byte   5                               # DW_TAG_formal_parameter
        .byte   0                               # DW_CHILDREN_no
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   9                               # Abbreviation Code
        .byte   52                              # DW_TAG_variable
        .byte   0                               # DW_CHILDREN_no
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   10                              # Abbreviation Code
        .byte   11                              # DW_TAG_lexical_block
        .byte   1                               # DW_CHILDREN_yes
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   11                              # Abbreviation Code
        .byte   36                              # DW_TAG_base_type
        .byte   0                               # DW_CHILDREN_no
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   62                              # DW_AT_encoding
        .byte   11                              # DW_FORM_data1
        .byte   11                              # DW_AT_byte_size
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   12                              # Abbreviation Code
        .byte   15                              # DW_TAG_pointer_type
        .byte   0                               # DW_CHILDREN_no
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   13                              # Abbreviation Code
        .byte   46                              # DW_TAG_subprogram
        .byte   1                               # DW_CHILDREN_yes
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   64                              # DW_AT_frame_base
        .byte   24                              # DW_FORM_exprloc
        .byte   122                             # DW_AT_call_all_calls
        .byte   25                              # DW_FORM_flag_present
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   39                              # DW_AT_prototyped
        .byte   25                              # DW_FORM_flag_present
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   63                              # DW_AT_external
        .byte   25                              # DW_FORM_flag_present
        .ascii  "\341\177"                      # DW_AT_APPLE_optimized
        .byte   25                              # DW_FORM_flag_present
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   14                              # Abbreviation Code
        .byte   52                              # DW_TAG_variable
        .byte   0                               # DW_CHILDREN_no
        .byte   2                               # DW_AT_location
        .byte   34                              # DW_FORM_loclistx
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   15                              # Abbreviation Code
        .byte   29                              # DW_TAG_inlined_subroutine
        .byte   1                               # DW_CHILDREN_yes
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   88                              # DW_AT_call_file
        .byte   11                              # DW_FORM_data1
        .byte   89                              # DW_AT_call_line
        .byte   11                              # DW_FORM_data1
        .byte   87                              # DW_AT_call_column
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   16                              # Abbreviation Code
        .byte   5                               # DW_TAG_formal_parameter
        .byte   0                               # DW_CHILDREN_no
        .byte   28                              # DW_AT_const_value
        .byte   13                              # DW_FORM_sdata
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   17                              # Abbreviation Code
        .byte   52                              # DW_TAG_variable
        .byte   0                               # DW_CHILDREN_no
        .byte   2                               # DW_AT_location
        .byte   24                              # DW_FORM_exprloc
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   18                              # Abbreviation Code
        .byte   11                              # DW_TAG_lexical_block
        .byte   0                               # DW_CHILDREN_no
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   19                              # Abbreviation Code
        .byte   29                              # DW_TAG_inlined_subroutine
        .byte   1                               # DW_CHILDREN_yes
        .byte   49                              # DW_AT_abstract_origin
        .byte   19                              # DW_FORM_ref4
        .byte   85                              # DW_AT_ranges
        .byte   35                              # DW_FORM_rnglistx
        .byte   88                              # DW_AT_call_file
        .byte   11                              # DW_FORM_data1
        .byte   89                              # DW_AT_call_line
        .byte   11                              # DW_FORM_data1
        .byte   87                              # DW_AT_call_column
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   20                              # Abbreviation Code
        .byte   11                              # DW_TAG_lexical_block
        .byte   1                               # DW_CHILDREN_yes
        .byte   17                              # DW_AT_low_pc
        .byte   27                              # DW_FORM_addrx
        .byte   18                              # DW_AT_high_pc
        .byte   6                               # DW_FORM_data4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   21                              # Abbreviation Code
        .byte   72                              # DW_TAG_call_site
        .byte   0                               # DW_CHILDREN_no
        .byte   127                             # DW_AT_call_origin
        .byte   19                              # DW_FORM_ref4
        .byte   125                             # DW_AT_call_return_pc
        .byte   27                              # DW_FORM_addrx
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   22                              # Abbreviation Code
        .byte   46                              # DW_TAG_subprogram
        .byte   1                               # DW_CHILDREN_yes
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   39                              # DW_AT_prototyped
        .byte   25                              # DW_FORM_flag_present
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   60                              # DW_AT_declaration
        .byte   25                              # DW_FORM_flag_present
        .byte   52                              # DW_AT_artificial
        .byte   25                              # DW_FORM_flag_present
        .byte   63                              # DW_AT_external
        .byte   25                              # DW_FORM_flag_present
        .ascii  "\341\177"                      # DW_AT_APPLE_optimized
        .byte   25                              # DW_FORM_flag_present
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   23                              # Abbreviation Code
        .byte   5                               # DW_TAG_formal_parameter
        .byte   0                               # DW_CHILDREN_no
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   24                              # Abbreviation Code
        .byte   52                              # DW_TAG_variable
        .byte   0                               # DW_CHILDREN_no
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   63                              # DW_AT_external
        .byte   25                              # DW_FORM_flag_present
        .byte   58                              # DW_AT_decl_file
        .byte   11                              # DW_FORM_data1
        .byte   59                              # DW_AT_decl_line
        .byte   11                              # DW_FORM_data1
        .byte   2                               # DW_AT_location
        .byte   24                              # DW_FORM_exprloc
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   25                              # Abbreviation Code
        .byte   1                               # DW_TAG_array_type
        .byte   1                               # DW_CHILDREN_yes
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   26                              # Abbreviation Code
        .byte   33                              # DW_TAG_subrange_type
        .byte   0                               # DW_CHILDREN_no
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   55                              # DW_AT_count
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   27                              # Abbreviation Code
        .byte   36                              # DW_TAG_base_type
        .byte   0                               # DW_CHILDREN_no
        .byte   3                               # DW_AT_name
        .byte   37                              # DW_FORM_strx1
        .byte   11                              # DW_AT_byte_size
        .byte   11                              # DW_FORM_data1
        .byte   62                              # DW_AT_encoding
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   0                               # EOM(3)
        .section        .debug_info,"",@progbits
.Lcu_begin0:
        .word   .Ldebug_info_end0-.Ldebug_info_start0 # Length of Unit
.Ldebug_info_start0:
        .half   5                               # DWARF version number
        .byte   1                               # DWARF Unit Type
        .byte   4                               # Address Size (in bytes)
        .word   .debug_abbrev                   # Offset Into Abbrev. Section
        .byte   1                               # Abbrev [1] 0xc:0x1b2 DW_TAG_compile_unit
        .byte   0                               # DW_AT_producer
        .half   29                              # DW_AT_language
        .byte   1                               # DW_AT_name
        .word   .Lstr_offsets_base0             # DW_AT_str_offsets_base
        .word   .Lline_table_start0             # DW_AT_stmt_list
        .byte   2                               # DW_AT_comp_dir
                                        # DW_AT_APPLE_optimized
        .byte   0                               # DW_AT_low_pc
        .word   .Lfunc_end2-.Lfunc_begin0       # DW_AT_high_pc
        .word   .Laddr_table_base0              # DW_AT_addr_base
        .word   .Lrnglists_table_base0          # DW_AT_rnglists_base
        .word   .Lloclists_table_base0          # DW_AT_loclists_base
        .byte   2                               # Abbrev [2] 0x2b:0x31 DW_TAG_subprogram
        .byte   0                               # DW_AT_low_pc
        .word   .Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
        .byte   1                               # DW_AT_frame_base
        .byte   82
                                        # DW_AT_call_all_calls
        .word   111                             # DW_AT_abstract_origin
        .byte   3                               # Abbrev [3] 0x37:0x6 DW_TAG_formal_parameter
        .byte   0                               # DW_AT_location
        .word   119                             # DW_AT_abstract_origin
        .byte   4                               # Abbrev [4] 0x3d:0x7 DW_TAG_formal_parameter
        .byte   1                               # DW_AT_location
        .byte   91
        .word   127                             # DW_AT_abstract_origin
        .byte   5                               # Abbrev [5] 0x44:0x6 DW_TAG_variable
        .byte   1                               # DW_AT_location
        .word   135                             # DW_AT_abstract_origin
        .byte   6                               # Abbrev [6] 0x4a:0x11 DW_TAG_lexical_block
        .byte   1                               # DW_AT_low_pc
        .word   .Ltmp5-.Ltmp0                   # DW_AT_high_pc
        .word   143                             # DW_AT_abstract_origin
        .byte   5                               # Abbrev [5] 0x54:0x6 DW_TAG_variable
        .byte   2                               # DW_AT_location
        .word   144                             # DW_AT_abstract_origin
        .byte   0                               # End Of Children Mark
        .byte   0                               # End Of Children Mark
        .byte   2                               # Abbrev [2] 0x5c:0x13 DW_TAG_subprogram
        .byte   2                               # DW_AT_low_pc
        .word   .Lfunc_end1-.Lfunc_begin1       # DW_AT_high_pc
        .byte   1                               # DW_AT_frame_base
        .byte   82
                                        # DW_AT_call_all_calls
        .word   167                             # DW_AT_abstract_origin
        .byte   3                               # Abbrev [3] 0x68:0x6 DW_TAG_formal_parameter
        .byte   3                               # DW_AT_location
        .word   175                             # DW_AT_abstract_origin
        .byte   0                               # End Of Children Mark
        .byte   7                               # Abbrev [7] 0x6f:0x2b DW_TAG_subprogram
        .byte   3                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   7                               # DW_AT_decl_line
                                        # DW_AT_prototyped
        .word   154                             # DW_AT_type
                                        # DW_AT_external
                                        # DW_AT_APPLE_optimized
                                        # DW_AT_inline
        .byte   8                               # Abbrev [8] 0x77:0x8 DW_TAG_formal_parameter
        .byte   5                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   7                               # DW_AT_decl_line
        .word   158                             # DW_AT_type
        .byte   8                               # Abbrev [8] 0x7f:0x8 DW_TAG_formal_parameter
        .byte   6                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   7                               # DW_AT_decl_line
        .word   163                             # DW_AT_type
        .byte   9                               # Abbrev [9] 0x87:0x8 DW_TAG_variable
        .byte   8                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   8                               # DW_AT_decl_line
        .word   154                             # DW_AT_type
        .byte   10                              # Abbrev [10] 0x8f:0xa DW_TAG_lexical_block
        .byte   9                               # Abbrev [9] 0x90:0x8 DW_TAG_variable
        .byte   9                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   9                               # DW_AT_decl_line
        .word   163                             # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   0                               # End Of Children Mark
        .byte   11                              # Abbrev [11] 0x9a:0x4 DW_TAG_base_type
        .byte   4                               # DW_AT_name
        .byte   4                               # DW_AT_encoding
        .byte   8                               # DW_AT_byte_size
        .byte   12                              # Abbrev [12] 0x9e:0x5 DW_TAG_pointer_type
        .word   154                             # DW_AT_type
        .byte   11                              # Abbrev [11] 0xa3:0x4 DW_TAG_base_type
        .byte   7                               # DW_AT_name
        .byte   5                               # DW_AT_encoding
        .byte   4                               # DW_AT_byte_size
        .byte   7                               # Abbrev [7] 0xa7:0x11 DW_TAG_subprogram
        .byte   10                              # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   13                              # DW_AT_decl_line
                                        # DW_AT_prototyped
        .word   154                             # DW_AT_type
                                        # DW_AT_external
                                        # DW_AT_APPLE_optimized
                                        # DW_AT_inline
        .byte   8                               # Abbrev [8] 0xaf:0x8 DW_TAG_formal_parameter
        .byte   11                              # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   13                              # DW_AT_decl_line
        .word   154                             # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   13                              # Abbrev [13] 0xb8:0x7e DW_TAG_subprogram
        .byte   3                               # DW_AT_low_pc
        .word   .Lfunc_end2-.Lfunc_begin2       # DW_AT_high_pc
        .byte   1                               # DW_AT_frame_base
        .byte   82
                                        # DW_AT_call_all_calls
        .byte   21                              # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   15                              # DW_AT_decl_line
                                        # DW_AT_prototyped
        .word   163                             # DW_AT_type
                                        # DW_AT_external
                                        # DW_AT_APPLE_optimized
        .byte   14                              # Abbrev [14] 0xc7:0x9 DW_TAG_variable
        .byte   5                               # DW_AT_location
        .byte   22                              # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   26                              # DW_AT_decl_line
        .word   441                             # DW_AT_type
        .byte   15                              # Abbrev [15] 0xd0:0x31 DW_TAG_inlined_subroutine
        .word   111                             # DW_AT_abstract_origin
        .byte   4                               # DW_AT_low_pc
        .word   .Ltmp14-.Ltmp10                 # DW_AT_high_pc
        .byte   1                               # DW_AT_call_file
        .byte   16                              # DW_AT_call_line
        .byte   21                              # DW_AT_call_column
        .byte   4                               # Abbrev [4] 0xdd:0xb DW_TAG_formal_parameter
        .byte   5                               # DW_AT_location
        .byte   161
        .byte   5
        .byte   35
        .byte   16
        .byte   159
        .word   119                             # DW_AT_abstract_origin
        .byte   16                              # Abbrev [16] 0xe8:0x6 DW_TAG_formal_parameter
        .byte   6                               # DW_AT_const_value
        .word   127                             # DW_AT_abstract_origin
        .byte   17                              # Abbrev [17] 0xee:0x8 DW_TAG_variable
        .byte   2                               # DW_AT_location
        .byte   144
        .byte   47
        .word   135                             # DW_AT_abstract_origin
        .byte   18                              # Abbrev [18] 0xf6:0xa DW_TAG_lexical_block
        .byte   4                               # DW_AT_low_pc
        .word   .Ltmp13-.Ltmp10                 # DW_AT_high_pc
        .word   143                             # DW_AT_abstract_origin
        .byte   0                               # End Of Children Mark
        .byte   19                              # Abbrev [19] 0x101:0x10 DW_TAG_inlined_subroutine
        .word   167                             # DW_AT_abstract_origin
        .byte   0                               # DW_AT_ranges
        .byte   1                               # DW_AT_call_file
        .byte   17                              # DW_AT_call_line
        .byte   21                              # DW_AT_call_column
        .byte   3                               # Abbrev [3] 0x10a:0x6 DW_TAG_formal_parameter
        .byte   4                               # DW_AT_location
        .word   175                             # DW_AT_abstract_origin
        .byte   0                               # End Of Children Mark
        .byte   20                              # Abbrev [20] 0x111:0xf DW_TAG_lexical_block
        .byte   6                               # DW_AT_low_pc
        .word   .Ltmp24-.Ltmp22                 # DW_AT_high_pc
        .byte   9                               # Abbrev [9] 0x117:0x8 DW_TAG_variable
        .byte   9                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   24                              # DW_AT_decl_line
        .word   163                             # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   20                              # Abbrev [20] 0x120:0xf DW_TAG_lexical_block
        .byte   7                               # DW_AT_low_pc
        .word   .Ltmp27-.Ltmp25                 # DW_AT_high_pc
        .byte   9                               # Abbrev [9] 0x126:0x8 DW_TAG_variable
        .byte   9                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   25                              # DW_AT_decl_line
        .word   163                             # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   21                              # Abbrev [21] 0x12f:0x6 DW_TAG_call_site
        .word   310                             # DW_AT_call_origin
        .byte   8                               # DW_AT_call_return_pc
        .byte   0                               # End Of Children Mark
        .byte   22                              # Abbrev [22] 0x136:0xe DW_TAG_subprogram
        .byte   12                              # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   18                              # DW_AT_decl_line
                                        # DW_AT_prototyped
        .word   154                             # DW_AT_type
                                        # DW_AT_declaration
                                        # DW_AT_artificial
                                        # DW_AT_external
                                        # DW_AT_APPLE_optimized
        .byte   23                              # Abbrev [23] 0x13e:0x5 DW_TAG_formal_parameter
        .word   154                             # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   24                              # Abbrev [24] 0x144:0xd DW_TAG_variable
        .byte   13                              # DW_AT_name
        .word   337                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   1                               # DW_AT_decl_line
        .byte   4                               # DW_AT_location
        .byte   161
        .byte   5
        .byte   35
        .byte   16
        .byte   25                              # Abbrev [25] 0x151:0xc DW_TAG_array_type
        .word   154                             # DW_AT_type
        .byte   26                              # Abbrev [26] 0x156:0x6 DW_TAG_subrange_type
        .word   349                             # DW_AT_type
        .byte   6                               # DW_AT_count
        .byte   0                               # End Of Children Mark
        .byte   27                              # Abbrev [27] 0x15d:0x4 DW_TAG_base_type
        .byte   14                              # DW_AT_name
        .byte   8                               # DW_AT_byte_size
        .byte   7                               # DW_AT_encoding
        .byte   24                              # Abbrev [24] 0x161:0xb DW_TAG_variable
        .byte   15                              # DW_AT_name
        .word   364                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   2                               # DW_AT_decl_line
        .byte   2                               # DW_AT_location
        .byte   161
        .byte   5
        .byte   25                              # Abbrev [25] 0x16c:0xc DW_TAG_array_type
        .word   376                             # DW_AT_type
        .byte   26                              # Abbrev [26] 0x171:0x6 DW_TAG_subrange_type
        .word   349                             # DW_AT_type
        .byte   4                               # DW_AT_count
        .byte   0                               # End Of Children Mark
        .byte   11                              # Abbrev [11] 0x178:0x4 DW_TAG_base_type
        .byte   16                              # DW_AT_name
        .byte   4                               # DW_AT_encoding
        .byte   4                               # DW_AT_byte_size
        .byte   24                              # Abbrev [24] 0x17c:0xd DW_TAG_variable
        .byte   17                              # DW_AT_name
        .word   393                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   3                               # DW_AT_decl_line
        .byte   4                               # DW_AT_location
        .byte   161
        .byte   9
        .byte   35
        .byte   40
        .byte   25                              # Abbrev [25] 0x189:0xc DW_TAG_array_type
        .word   154                             # DW_AT_type
        .byte   26                              # Abbrev [26] 0x18e:0x6 DW_TAG_subrange_type
        .word   349                             # DW_AT_type
        .byte   8                               # DW_AT_count
        .byte   0                               # End Of Children Mark
        .byte   24                              # Abbrev [24] 0x195:0xb DW_TAG_variable
        .byte   18                              # DW_AT_name
        .word   364                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   4                               # DW_AT_decl_line
        .byte   2                               # DW_AT_location
        .byte   161
        .byte   9
        .byte   24                              # Abbrev [24] 0x1a0:0xd DW_TAG_variable
        .byte   19                              # DW_AT_name
        .word   429                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   5                               # DW_AT_decl_line
        .byte   4                               # DW_AT_location
        .byte   161
        .byte   9
        .byte   35
        .byte   16
        .byte   25                              # Abbrev [25] 0x1ad:0xc DW_TAG_array_type
        .word   163                             # DW_AT_type
        .byte   26                              # Abbrev [26] 0x1b2:0x6 DW_TAG_subrange_type
        .word   349                             # DW_AT_type
        .byte   6                               # DW_AT_count
        .byte   0                               # End Of Children Mark
        .byte   11                              # Abbrev [11] 0x1b9:0x4 DW_TAG_base_type
        .byte   20                              # DW_AT_name
        .byte   7                               # DW_AT_encoding
        .byte   4                               # DW_AT_byte_size
        .byte   0                               # End Of Children Mark
.Ldebug_info_end0:
        .section        .debug_rnglists,"",@progbits
        .word   .Ldebug_list_header_end1-.Ldebug_list_header_start1 # Length
.Ldebug_list_header_start1:
        .half   5                               # Version
        .byte   4                               # Address size
        .byte   0                               # Segment selector size
        .word   1                               # Offset entry count
.Lrnglists_table_base0:
        .word   .Ldebug_ranges0-.Lrnglists_table_base0
.Ldebug_ranges0:
        .byte   4                               # DW_RLE_offset_pair
        .uleb128 .Ltmp16-.Lfunc_begin0          #   starting offset
        .uleb128 .Ltmp18-.Lfunc_begin0          #   ending offset
        .byte   4                               # DW_RLE_offset_pair
        .uleb128 .Ltmp19-.Lfunc_begin0          #   starting offset
        .uleb128 .Ltmp20-.Lfunc_begin0          #   ending offset
        .byte   0                               # DW_RLE_end_of_list
.Ldebug_list_header_end1:
        .section        .debug_str_offsets,"",@progbits
        .word   96                              # Length of String Offsets Set
        .half   5
        .half   0
.Lstr_offsets_base0:
        .section        .debug_str,"MS",@progbits,1
.Linfo_string0:
        .asciz  "clang version 24.0.0git (https://github.com/llvm/llvm-project.git ec8945a051bd3712a4dceb4ca2a56bdde31f6d47)" # string offset=0 ; clang version 24.0.0git (https://github.com/llvm/llvm-project.git ec8945a051bd3712a4dceb4ca2a56bdde31f6d47)
.Linfo_string1:
        .asciz  "/app/example.c"                # string offset=108 ; /app/example.c
.Linfo_string2:
        .asciz  "/app"                          # string offset=123 ; /app
.Linfo_string3:
        .asciz  "promedio"                      # string offset=128 ; promedio
.Linfo_string4:
        .asciz  "double"                        # string offset=137 ; double
.Linfo_string5:
        .asciz  "v"                             # string offset=144 ; v
.Linfo_string6:
        .asciz  "n"                             # string offset=146 ; n
.Linfo_string7:
        .asciz  "int"                           # string offset=148 ; int
.Linfo_string8:
        .asciz  "s"                             # string offset=152 ; s
.Linfo_string9:
        .asciz  "i"                             # string offset=154 ; i
.Linfo_string10:
        .asciz  "polinomio"                     # string offset=156 ; polinomio
.Linfo_string11:
        .asciz  "x"                             # string offset=166 ; x
.Linfo_string12:
        .asciz  "__builtin_sqrt"                # string offset=168 ; __builtin_sqrt
.Linfo_string13:
        .asciz  "datos"                         # string offset=183 ; datos
.Linfo_string14:
        .asciz  "__ARRAY_SIZE_TYPE__"           # string offset=189 ; __ARRAY_SIZE_TYPE__
.Linfo_string15:
        .asciz  "escalas"                       # string offset=209 ; escalas
.Linfo_string16:
        .asciz  "float"                         # string offset=217 ; float
.Linfo_string17:
        .asciz  "resultados"                    # string offset=223 ; resultados
.Linfo_string18:
        .asciz  "resultados_f"                  # string offset=234 ; resultados_f
.Linfo_string19:
        .asciz  "enteros"                       # string offset=247 ; enteros
.Linfo_string20:
        .asciz  "unsigned int"                  # string offset=255 ; unsigned int
.Linfo_string21:
        .asciz  "main"                          # string offset=268 ; main
.Linfo_string22:
        .asciz  "u"                             # string offset=273 ; u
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
        .word   .Linfo_string19
        .word   .Linfo_string20
        .word   .Linfo_string21
        .word   .Linfo_string22
        .section        .debug_addr,"",@progbits
        .word   .Ldebug_addr_end0-.Ldebug_addr_start0 # Length of contribution
.Ldebug_addr_start0:
        .half   5                               # DWARF version number
        .byte   4                               # Address size
        .byte   0                               # Segment selector size
.Laddr_table_base0:
        .word   .Lfunc_begin0
        .word   .Ltmp0
        .word   .Lfunc_begin1
        .word   .Lfunc_begin2
        .word   .Ltmp10
        .word   .L_MergedGlobals
        .word   .Ltmp22
        .word   .Ltmp25
        .word   .Ltmp30
        .word   .L_MergedGlobals.1
.Ldebug_addr_end0:
        .ident  "clang version 24.0.0git (https://github.com/llvm/llvm-project.git ec8945a051bd3712a4dceb4ca2a56bdde31f6d47)"
        .section        ".note.GNU-stack","",@progbits
        .addrsig
        .addrsig_sym .L_MergedGlobals
        .addrsig_sym .L_MergedGlobals.1
        .section        .debug_line,"",@progbits
.Lline_table_start0:
