signed char sc[8] = {-128, -1, 0, 1, 127, -50, 33, -7};
unsigned char uc[8] = {255, 128, 0, 1, 127, 200, 33, 7};
short sh[4] = {-32768, 32767, -1, 1234};
unsigned short ush[4] = {65535, 32768, 1, 4321};
int r[16];
unsigned bits;

static int aplicar(int (*f)(int, int), int a, int b) { return f(a, b); }
static int suma(int a, int b) { return a + b; }
static int resta(int a, int b) { return a - b; }

int main(void) {
    for (int i = 0; i < 8; i++) r[i] = sc[i] * uc[i] + (sc[i] >> 2) + (uc[i] >> 3);
    for (int i = 0; i < 4; i++) r[8 + i] = sh[i] / 7 + ush[i] % 9 + (short)(sh[i] * 3);
    int (*ops[2])(int, int) = {suma, resta};
    r[12] = aplicar(ops[0], 40, 2) * aplicar(ops[1], 10, 13);
    unsigned x = 0xF0F0A5A5u;
    r[13] = __builtin_popcount(x) + __builtin_clz(x >> 4) * 100;
    r[14] = (int)((x << 3) | (x >> 29)) ^ (int)~x;
    r[15] = (unsigned)r[0] / 3u + (unsigned)-r[1] % 10u;
    bits = x & ~(x - 1);
    return r[12];
}
