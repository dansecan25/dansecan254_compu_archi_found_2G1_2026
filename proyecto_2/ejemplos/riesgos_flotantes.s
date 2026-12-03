# Riesgos con la extensión D: la unidad de riesgos distingue los bancos.
#
# f5 (ft5) y x5 (t0) son registros distintos: fadd.d que escribe ft5 no
# crea dependencia con una instrucción que lee t0. Las dependencias reales
# entre flotantes se resuelven igual que con enteros (stalls o adelantamiento),
# y fld seguido de uso es un riesgo de carga-uso.
#
# Además, la FPU es una unidad larga: cada operación flotante pasa 4 ciclos en
# EX (latencia de la FPU = 4 veces la ALU), así que los dos segmentados suman
# 3 stalls estructurales por instrucción flotante, aun con forwarding.
main:
        lui     a0, %hi(valores)
        addi    a0, a0, %lo(valores)
        fld     ft0, 0(a0)
        fld     ft1, 8(a0)
        fadd.d  ft5, ft0, ft1       # carga-uso con ft1
        addi    t0, zero, 3         # t0 = x5: no depende de ft5
        fcvt.d.w ft2, t0            # depende de t0 (banco entero)
        fmul.d  ft3, ft5, ft2       # depende de ft5 y ft2
        fsd     ft3, 16(a0)         # (2.5 + 0.25) * 3 = 8.25
        ret

valores:
        .quad   0x4004000000000000  # 2.5
        .quad   0x3fd0000000000000  # 0.25
        .quad   0
