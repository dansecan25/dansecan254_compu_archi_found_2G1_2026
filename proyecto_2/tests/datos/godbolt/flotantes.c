double datos[6] = {3.5, -1.25, 10.0, 0.1, 7.75, -2.5};
float escalas[4] = {1.5f, 0.3f, -2.0f, 100.25f};
double resultados[8];
float resultados_f[4];
int enteros[6];

double promedio(double *v, int n) {
    double s = 0;
    for (int i = 0; i < n; i++) s += v[i];
    return s / n;
}

double polinomio(double x) { return 3.0 * x * x - 2.5 * x + 1.0; }

int main(void) {
    resultados[0] = promedio(datos, 6);
    resultados[1] = polinomio(datos[3]);
    resultados[2] = __builtin_sqrt(datos[2]);
    resultados[3] = datos[0] * escalas[1];
    resultados[4] = (double)(datos[1] < datos[5]) + (datos[4] >= 7.75);
    resultados[5] = datos[2] / 3.0;
    resultados[6] = -datos[4] + __builtin_fabs(datos[1]);
    resultados[7] = __builtin_fmin(datos[0], datos[5]);
    for (int i = 0; i < 4; i++) resultados_f[i] = escalas[i] * escalas[i] + 0.5f;
    for (int i = 0; i < 6; i++) enteros[i] = (int)(datos[i] * 3);
    unsigned u = (unsigned)(escalas[3]);
    return (int)(resultados[0] * 100) + u;
}
