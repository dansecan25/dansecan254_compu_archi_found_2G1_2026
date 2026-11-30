volatile double cero = 0.0;
double entradas[8] = {2.5, -2.5, 3.7, -3.7, 1e10, -1e10, 0.49999999999999994, 4294967295.9};
int a_int[8];
unsigned a_uint[8];
float a_float[8];
double especiales[4];
int clases[4];

int main(void) {
    for (int i = 0; i < 8; i++) {
        a_int[i] = (int)entradas[i];
        a_uint[i] = (unsigned)entradas[i];
        a_float[i] = (float)entradas[i];
    }
    especiales[0] = cero / cero;            /* NaN */
    especiales[1] = 1.0 / cero;             /* +inf */
    especiales[2] = -1.0 / cero;            /* -inf */
    especiales[3] = (double)(-2147483647 - 1) + (double)4294967295u;
    clases[0] = especiales[0] == especiales[0];
    clases[1] = especiales[1] > 1e308;
    clases[2] = __builtin_isnan(especiales[0]) + 2 * __builtin_isinf(especiales[2]);
    clases[3] = (int)(float)16777217;       /* no cabe exacto en float */
    return clases[0] + clases[1] * 10 + clases[2] * 100;
}
