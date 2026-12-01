int datos[8] = {5, 3, 8, 1, 9, 2, 7, 4};
float escala = 1.5f;
double promedio;

int suma(int *v, int n) {
    int s = 0;
    for (int i = 0; i < n; i++) s += v[i];
    return s;
}

void ordenar(int *v, int n) {
    for (int i = 0; i < n - 1; i++)
        for (int j = 0; j < n - 1 - i; j++)
            if (v[j] > v[j + 1]) { int t = v[j]; v[j] = v[j + 1]; v[j + 1] = t; }
}

int main(void) {
    ordenar(datos, 8);
    int s = suma(datos, 8);
    promedio = (double)s / 8 * escala;
    return s * 3 / 2 % 7;
}
