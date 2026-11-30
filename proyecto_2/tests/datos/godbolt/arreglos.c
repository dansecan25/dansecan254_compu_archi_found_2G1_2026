struct punto { int x, y; double peso; };
struct punto global[3];
int salida[16];
char texto[32];

static int clasificar(int v) {
    switch (v) {
    case 0: return 11;
    case 1: return 22;
    case 2: return 33;
    case 3: return 44;
    case 4: return 55;
    case 5: return 66;
    default: return -1;
    }
}

int main(void) {
    int local[12] = {9, 4, 7, 1, 8, 2, 6, 3, 5, 0, 11, 10};
    int ceros[20] = {0};
    struct punto p = {3, -4, 2.5};
    const char *mensaje = "hola mundo";
    for (int i = 0; i < 12; i++)
        for (int j = 0; j < 11 - i; j++)
            if (local[j] > local[j + 1]) { int t = local[j]; local[j] = local[j + 1]; local[j + 1] = t; }
    for (int i = 0; i < 12; i++) salida[i] = local[i] + ceros[i];
    for (int i = 0; i < 3; i++) { global[i] = p; global[i].x += i; }
    for (int i = 0; i < 4; i++) salida[12 + i] = clasificar(local[i] * 2);
    int n = 0;
    while (mensaje[n]) { texto[n] = mensaje[n] - 32 * (mensaje[n] != ' '); n++; }
    return n + salida[5];
}
