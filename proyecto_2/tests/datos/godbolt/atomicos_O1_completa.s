        .attribute      4, 16
        .attribute      5, "rv32i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_zcf1p0"
        .file   "example.c"
        .file   0 "/app" "/app/example.c" md5 0xdb9d2f2e71376ae8d63d7da9be4a2fa1
        .text
        .globl  main                            # -- Begin function main
        .p2align        1
        .type   main,@function
main:                                   # @main
.Lfunc_begin0:
        .cfi_sections .debug_frame
        .cfi_startproc
# %bb.0:
        .file   1 "example.c" md5 0xdb9d2f2e71376ae8d63d7da9be4a2fa1
        .loc    1 6 20 prologue_end             # example.c:6:20
        lui     a0, %hi(.L_MergedGlobals)
        addi    a0, a0, %lo(.L_MergedGlobals)
        li      a1, 5
        amoadd.w.aqrl   a1, a1, (a0)
        .loc    1 7 20                          # example.c:7:20
        li      a2, 48
        .loc    1 6 18                          # example.c:6:18
        sw      a1, 8(a0)
        .loc    1 7 20                          # example.c:7:20
        amoor.w a1, a2, (a0)
        .loc    1 7 18                          # example.c:7:18
        sw      a1, 12(a0)
.Ltmp0:
        #DEBUG_VALUE: main:esperado <- 0
        .loc    1 9 20 is_stmt 0                # example.c:9:20
        addi    a1, a0, 4
        li      a2, 7
.Ltmp1:
.LBB0_1:                                # =>This Inner Loop Header: Depth=1
        lr.w.aqrl       a3, (a1)
        bnez    a3, .LBB0_3
# %bb.2:                                #   in Loop: Header=BB0_1 Depth=1
        sc.w.rl a4, a2, (a1)
        bnez    a4, .LBB0_1
.LBB0_3:
        .loc    1 9 20 is_stmt 1                # example.c:9:20
        seqz    a2, a3
        .loc    1 9 18 is_stmt 0                # example.c:9:18
        sw      a2, 16(a0)
        .loc    1 10 20 is_stmt 1               # example.c:10:20
        li      a2, 9
        amoswap.w.aq    a1, a2, (a1)
        .loc    1 10 73                         # example.c:10:73
        li      a2, 31
        amoand.w.rl     a2, a2, (a0)
        .loc    1 10 71                         # example.c:10:71
        add     a1, a1, a2
        .loc    1 10 18 is_stmt 0               # example.c:10:18
        sw      a1, 20(a0)
        .loc    1 11 5 is_stmt 1                # example.c:11:5
        li      a1, 100
        amomax.w.aqrl   zero, a1, (a0)
        .loc    1 12 12                         # example.c:12:12
        lw      a1, 0(a0)
        .loc    1 12 23 is_stmt 0               # example.c:12:23
        lw      a0, 4(a0)
        .loc    1 12 21                         # example.c:12:21
        add     a0, a0, a1
        .loc    1 12 5                          # example.c:12:5
        ret
.Ltmp2:
.Lfunc_end0:
        .size   main, .Lfunc_end0-main
        .cfi_endproc
                                        # -- End function
        .type   .L_MergedGlobals,@object        # @_MergedGlobals
        .local  .L_MergedGlobals
        .comm   .L_MergedGlobals,24,4
        .globl  contador
contador = .L_MergedGlobals
        .size   contador, 4
        .globl  bandera
bandera = .L_MergedGlobals+4
        .size   bandera, 4
        .globl  historial
historial = .L_MergedGlobals+8
        .size   historial, 16
        .section        .debug_loclists,"",@progbits
        .word   .Ldebug_list_header_end0-.Ldebug_list_header_start0 # Length
.Ldebug_list_header_start0:
        .half   5                               # Version
        .byte   4                               # Address size
        .byte   0                               # Segment selector size
        .word   1                               # Offset entry count
.Lloclists_table_base0:
        .word   .Ldebug_loc0-.Lloclists_table_base0
.Ldebug_loc0:
        .byte   4                               # DW_LLE_offset_pair
        .uleb128 .Ltmp0-.Lfunc_begin0           #   starting offset
        .uleb128 .Ltmp1-.Lfunc_begin0           #   ending offset
        .byte   3                               # Loc expr size
        .byte   17                              # DW_OP_consts
        .byte   0                               # 0
        .byte   159                             # DW_OP_stack_value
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
        .byte   3                               # Abbreviation Code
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
        .byte   4                               # Abbreviation Code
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
        .byte   5                               # Abbreviation Code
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
        .byte   6                               # Abbreviation Code
        .byte   1                               # DW_TAG_array_type
        .byte   1                               # DW_CHILDREN_yes
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   7                               # Abbreviation Code
        .byte   33                              # DW_TAG_subrange_type
        .byte   0                               # DW_CHILDREN_no
        .byte   73                              # DW_AT_type
        .byte   19                              # DW_FORM_ref4
        .byte   55                              # DW_AT_count
        .byte   11                              # DW_FORM_data1
        .byte   0                               # EOM(1)
        .byte   0                               # EOM(2)
        .byte   8                               # Abbreviation Code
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
        .byte   1                               # Abbrev [1] 0xc:0x6e DW_TAG_compile_unit
        .byte   0                               # DW_AT_producer
        .half   29                              # DW_AT_language
        .byte   1                               # DW_AT_name
        .word   .Lstr_offsets_base0             # DW_AT_str_offsets_base
        .word   .Lline_table_start0             # DW_AT_stmt_list
        .byte   2                               # DW_AT_comp_dir
                                        # DW_AT_APPLE_optimized
        .byte   0                               # DW_AT_low_pc
        .word   .Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
        .word   .Laddr_table_base0              # DW_AT_addr_base
        .word   .Lloclists_table_base0          # DW_AT_loclists_base
        .byte   2                               # Abbrev [2] 0x27:0x19 DW_TAG_subprogram
        .byte   0                               # DW_AT_low_pc
        .word   .Lfunc_end0-.Lfunc_begin0       # DW_AT_high_pc
        .byte   1                               # DW_AT_frame_base
        .byte   82
                                        # DW_AT_call_all_calls
        .byte   8                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   5                               # DW_AT_decl_line
                                        # DW_AT_prototyped
        .word   75                              # DW_AT_type
                                        # DW_AT_external
                                        # DW_AT_APPLE_optimized
        .byte   3                               # Abbrev [3] 0x36:0x9 DW_TAG_variable
        .byte   0                               # DW_AT_location
        .byte   9                               # DW_AT_name
        .byte   1                               # DW_AT_decl_file
        .byte   8                               # DW_AT_decl_line
        .word   75                              # DW_AT_type
        .byte   0                               # End Of Children Mark
        .byte   4                               # Abbrev [4] 0x40:0xb DW_TAG_variable
        .byte   3                               # DW_AT_name
        .word   75                              # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   1                               # DW_AT_decl_line
        .byte   2                               # DW_AT_location
        .byte   161
        .byte   1
        .byte   5                               # Abbrev [5] 0x4b:0x4 DW_TAG_base_type
        .byte   4                               # DW_AT_name
        .byte   5                               # DW_AT_encoding
        .byte   4                               # DW_AT_byte_size
        .byte   4                               # Abbrev [4] 0x4f:0xd DW_TAG_variable
        .byte   5                               # DW_AT_name
        .word   75                              # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   2                               # DW_AT_decl_line
        .byte   4                               # DW_AT_location
        .byte   161
        .byte   1
        .byte   35
        .byte   4
        .byte   4                               # Abbrev [4] 0x5c:0xd DW_TAG_variable
        .byte   6                               # DW_AT_name
        .word   105                             # DW_AT_type
                                        # DW_AT_external
        .byte   1                               # DW_AT_decl_file
        .byte   3                               # DW_AT_decl_line
        .byte   4                               # DW_AT_location
        .byte   161
        .byte   1
        .byte   35
        .byte   8
        .byte   6                               # Abbrev [6] 0x69:0xc DW_TAG_array_type
        .word   75                              # DW_AT_type
        .byte   7                               # Abbrev [7] 0x6e:0x6 DW_TAG_subrange_type
        .word   117                             # DW_AT_type
        .byte   4                               # DW_AT_count
        .byte   0                               # End Of Children Mark
        .byte   8                               # Abbrev [8] 0x75:0x4 DW_TAG_base_type
        .byte   7                               # DW_AT_name
        .byte   8                               # DW_AT_byte_size
        .byte   7                               # DW_AT_encoding
        .byte   0                               # End Of Children Mark
.Ldebug_info_end0:
        .section        .debug_str_offsets,"",@progbits
        .word   44                              # Length of String Offsets Set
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
        .asciz  "contador"                      # string offset=128 ; contador
.Linfo_string4:
        .asciz  "int"                           # string offset=137 ; int
.Linfo_string5:
        .asciz  "bandera"                       # string offset=141 ; bandera
.Linfo_string6:
        .asciz  "historial"                     # string offset=149 ; historial
.Linfo_string7:
        .asciz  "__ARRAY_SIZE_TYPE__"           # string offset=159 ; __ARRAY_SIZE_TYPE__
.Linfo_string8:
        .asciz  "main"                          # string offset=179 ; main
.Linfo_string9:
        .asciz  "esperado"                      # string offset=184 ; esperado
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
        .section        .debug_addr,"",@progbits
        .word   .Ldebug_addr_end0-.Ldebug_addr_start0 # Length of contribution
.Ldebug_addr_start0:
        .half   5                               # DWARF version number
        .byte   4                               # Address size
        .byte   0                               # Segment selector size
.Laddr_table_base0:
        .word   .Lfunc_begin0
        .word   .L_MergedGlobals
.Ldebug_addr_end0:
        .ident  "clang version 24.0.0git (https://github.com/llvm/llvm-project.git ec8945a051bd3712a4dceb4ca2a56bdde31f6d47)"
        .section        ".note.GNU-stack","",@progbits
        .addrsig
        .addrsig_sym .L_MergedGlobals
        .section        .debug_line,"",@progbits
.Lline_table_start0:
