int fibs[15];
int busquedas[4];
int ordenados[10] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29};

int fib(int n) { return n < 2 ? n : fib(n - 1) + fib(n - 2); }

int buscar(int *v, int lo, int hi, int x) {
    if (lo > hi) return -1;
    int m = (lo + hi) / 2;
    if (v[m] == x) return m;
    return v[m] < x ? buscar(v, m + 1, hi, x) : buscar(v, lo, m - 1, x);
}

unsigned mcd(unsigned a, unsigned b) { return b ? mcd(b, a % b) : a; }

int main(void) {
    for (int i = 0; i < 15; i++) fibs[i] = fib(i);
    busquedas[0] = buscar(ordenados, 0, 9, 13);
    busquedas[1] = buscar(ordenados, 0, 9, 4);
    busquedas[2] = buscar(ordenados, 0, 9, 29);
    busquedas[3] = mcd(1071, 462) * 1000 + (-17 / 5) * 10 + (-17 % 5);
    return fibs[14];
}
