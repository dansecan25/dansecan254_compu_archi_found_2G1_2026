int resultado[3];
int main(void) {
    int v[100] = {0};
    char nombre[40] = "simulador de riscv";
    for (int i = 0; i < 100; i++) v[i] = i * i % 37;
    int s = 0;
    for (int i = 0; i < 100; i++) s += v[i];
    int n = 0;
    while (nombre[n]) n++;
    resultado[0] = s; resultado[1] = n; resultado[2] = nombre[3];
    return s;
}
