long long valores[6] = {123456789012LL, -987654321098LL, 42, -7, 1LL << 40, 3};
unsigned long long sinsigno[3] = {18446744073709551615ULL, 1000000007ULL, 12345ULL};
long long r[12];

int main(void) {
    r[0] = valores[0] / valores[3];
    r[1] = valores[1] % valores[2];
    r[2] = valores[0] * valores[3];
    r[3] = valores[4] >> 7;
    r[4] = valores[1] >> 3;
    r[5] = (long long)((unsigned long long)valores[1] >> 5);
    r[6] = sinsigno[0] / sinsigno[1];
    r[7] = sinsigno[0] % sinsigno[2];
    r[8] = valores[2] << 33;
    r[9] = valores[0] / valores[5] + valores[1] / valores[5];
    r[10] = valores[1] % valores[3];
    r[11] = (valores[0] > valores[1]) + (sinsigno[1] < sinsigno[2]);
    return (int)(r[0] ^ r[1]);
}
