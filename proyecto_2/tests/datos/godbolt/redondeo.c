double resultados[5];
int banderas[2];
float tercios[5];

int main(void) {
    volatile double a = 1.0, b = 3.0;
    volatile float x = 2.0f, y = 3.0f;
    for (int modo = 0; modo < 5; modo++) {
        __asm__ volatile("fsrm %0" : : "r"(modo));
        resultados[modo] = a / b;
        tercios[modo] = x / y;
    }
    __asm__ volatile("fsrm %0" : : "r"(0));
    unsigned f;
    __asm__ volatile("frflags %0" : "=r"(f));
    banderas[0] = f;
    __asm__ volatile("fsflags zero");
    volatile double z = 0.0;
    double d = a / z;
    __asm__ volatile("frflags %0" : "=r"(f));
    banderas[1] = f + (d > 0);
    return banderas[0] + banderas[1];
}
