int contador;
int bandera;
int historial[4];

int main(void) {
    historial[0] = __atomic_fetch_add(&contador, 5, __ATOMIC_SEQ_CST);
    historial[1] = __atomic_fetch_or(&contador, 0x30, __ATOMIC_RELAXED);
    int esperado = 0;
    historial[2] = __atomic_compare_exchange_n(&bandera, &esperado, 7, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST);
    historial[3] = __atomic_exchange_n(&bandera, 9, __ATOMIC_ACQUIRE) + __atomic_fetch_and(&contador, 0x1F, __ATOMIC_RELEASE);
    __atomic_fetch_max(&contador, 100, __ATOMIC_SEQ_CST);
    return contador + bandera;
}
