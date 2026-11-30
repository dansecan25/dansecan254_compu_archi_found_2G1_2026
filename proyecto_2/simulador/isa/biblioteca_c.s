# Funciones de la biblioteca de C que clang (rv32gc) llama por su cuenta.
#
# El simulador no tiene sistema operativo ni libc. Si el programa llama a
# una de estas funciones y no la define, el ensamblador agrega solo esa
# (y las que ella use) al final del texto. Cada función empieza en una
# etiqueta global en la columna 0; sus etiquetas internas son .Lbib_*.
# Solo usan registros temporales y de argumentos (convención de la greencard).

# memcpy(destino a0, origen a1, n a2) -> destino
memcpy:
        mv      t0, a0
        beqz    a2, .Lbib_memcpy_fin
.Lbib_memcpy_ciclo:
        lbu     t1, 0(a1)
        sb      t1, 0(t0)
        addi    a1, a1, 1
        addi    t0, t0, 1
        addi    a2, a2, -1
        bnez    a2, .Lbib_memcpy_ciclo
.Lbib_memcpy_fin:
        ret

# memmove(destino a0, origen a1, n a2) -> destino; las zonas pueden solaparse
memmove:
        bgeu    a1, a0, memcpy          # destino antes del origen: hacia adelante es seguro
        add     t0, a0, a2
        add     a1, a1, a2
        beqz    a2, .Lbib_memmove_fin
.Lbib_memmove_ciclo:
        addi    a1, a1, -1
        addi    t0, t0, -1
        lbu     t1, 0(a1)
        sb      t1, 0(t0)
        addi    a2, a2, -1
        bnez    a2, .Lbib_memmove_ciclo
.Lbib_memmove_fin:
        ret

# memset(destino a0, byte a1, n a2) -> destino
memset:
        mv      t0, a0
        beqz    a2, .Lbib_memset_fin
.Lbib_memset_ciclo:
        sb      a1, 0(t0)
        addi    t0, t0, 1
        addi    a2, a2, -1
        bnez    a2, .Lbib_memset_ciclo
.Lbib_memset_fin:
        ret

# memcmp(a a0, b a1, n a2) -> diferencia del primer byte distinto (sin signo), o 0
memcmp:
        beqz    a2, .Lbib_memcmp_iguales
.Lbib_memcmp_ciclo:
        lbu     t0, 0(a0)
        lbu     t1, 0(a1)
        bne     t0, t1, .Lbib_memcmp_distintos
        addi    a0, a0, 1
        addi    a1, a1, 1
        addi    a2, a2, -1
        bnez    a2, .Lbib_memcmp_ciclo
.Lbib_memcmp_iguales:
        li      a0, 0
        ret
.Lbib_memcmp_distintos:
        sub     a0, t0, t1
        ret

# strlen(cadena a0) -> bytes antes del 0 final
strlen:
        mv      t0, a0
.Lbib_strlen_ciclo:
        lbu     t1, 0(t0)
        beqz    t1, .Lbib_strlen_fin
        addi    t0, t0, 1
        j       .Lbib_strlen_ciclo
.Lbib_strlen_fin:
        sub     a0, t0, a0
        ret

# División de 64 bits sin signo por restas sucesivas (un bit por vuelta).
# Entrada: dividendo a1:a0, divisor a3:a2 (alto:bajo).
# Salida: cociente a1:a0, resto a3:a2. Divisor 0: cociente con todos los bits en 1.
__sim_udivmod64:
        li      t0, 0                   # cociente t1:t0
        li      t1, 0
        li      t2, 0                   # resto t3:t2
        li      t3, 0
        li      t4, 64
.Lbib_div_ciclo:
        srli    t6, t3, 31              # bit que sale del resto al desplazarlo
        slli    t3, t3, 1               # resto = resto << 1 | bit alto del dividendo
        srli    t5, t2, 31
        or      t3, t3, t5
        slli    t2, t2, 1
        srli    t5, a1, 31
        or      t2, t2, t5
        slli    a1, a1, 1               # dividendo <<= 1
        srli    t5, a0, 31
        or      a1, a1, t5
        slli    a0, a0, 1
        slli    t1, t1, 1               # cociente <<= 1
        srli    t5, t0, 31
        or      t1, t1, t5
        slli    t0, t0, 1
        bnez    t6, .Lbib_div_resta     # el resto pasó de 64 bits: seguro es >= divisor
        bltu    t3, a3, .Lbib_div_sigue
        bne     t3, a3, .Lbib_div_resta
        bltu    t2, a2, .Lbib_div_sigue
.Lbib_div_resta:
        sltu    t5, t2, a2              # préstamo de la parte baja
        sub     t2, t2, a2
        sub     t3, t3, a3
        sub     t3, t3, t5
        ori     t0, t0, 1
.Lbib_div_sigue:
        addi    t4, t4, -1
        bnez    t4, .Lbib_div_ciclo
        mv      a0, t0
        mv      a1, t1
        mv      a2, t2
        mv      a3, t3
        ret

# unsigned long long / unsigned long long
__udivdi3:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        call    __sim_udivmod64
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# unsigned long long % unsigned long long
__umoddi3:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        call    __sim_udivmod64
        mv      a0, a2
        mv      a1, a3
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# long long / long long: divide los valores absolutos y corrige el signo
__divdi3:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        xor     t0, a1, a3
        srli    t0, t0, 31              # 1 si los signos difieren
        sw      t0, 8(sp)
        bgez    a1, .Lbib_divdi3_divisor
        snez    t1, a0                  # dividendo = -dividendo (64 bits)
        neg     a0, a0
        neg     a1, a1
        sub     a1, a1, t1
.Lbib_divdi3_divisor:
        bgez    a3, .Lbib_divdi3_dividir
        snez    t1, a2
        neg     a2, a2
        neg     a3, a3
        sub     a3, a3, t1
.Lbib_divdi3_dividir:
        call    __sim_udivmod64
        lw      t0, 8(sp)
        beqz    t0, .Lbib_divdi3_fin
        snez    t1, a0
        neg     a0, a0
        neg     a1, a1
        sub     a1, a1, t1
.Lbib_divdi3_fin:
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# long long % long long: el resto lleva el signo del dividendo
__moddi3:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        srli    t0, a1, 31
        sw      t0, 8(sp)
        bgez    a1, .Lbib_moddi3_divisor
        snez    t1, a0
        neg     a0, a0
        neg     a1, a1
        sub     a1, a1, t1
.Lbib_moddi3_divisor:
        bgez    a3, .Lbib_moddi3_dividir
        snez    t1, a2
        neg     a2, a2
        neg     a3, a3
        sub     a3, a3, t1
.Lbib_moddi3_dividir:
        call    __sim_udivmod64
        mv      a0, a2
        mv      a1, a3
        lw      t0, 8(sp)
        beqz    t0, .Lbib_moddi3_fin
        snez    t1, a0
        neg     a0, a0
        neg     a1, a1
        sub     a1, a1, t1
.Lbib_moddi3_fin:
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# sqrt y sqrtf: con la extensión D/F la raíz es una sola instrucción
sqrt:
        fsqrt.d fa0, fa0
        ret

sqrtf:
        fsqrt.s fa0, fa0
        ret

# exit(código a0): termina la simulación con el código en a0
exit:
        ecall

# abort(): termina la simulación
abort:
        ebreak

# printf, puts y putchar: el simulador no tiene consola, así que no imprimen.
# Están para que un programa que muestra sus resultados igual se pueda correr:
# los resultados se ven en los registros y en la memoria.
printf:
        li      a0, 0                   # caracteres escritos
        ret

puts:
        li      a0, 0                   # no negativo = éxito
        ret

putchar:
        ret                             # devuelve el mismo carácter (a0)
