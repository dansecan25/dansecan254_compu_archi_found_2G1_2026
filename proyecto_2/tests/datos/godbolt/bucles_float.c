float muestras[10];
float acumulado;
int cruces;

int main(void) {
    float x = 0.0f, v = 1.0f;
    for (int i = 0; i < 10; i++) {
        float a = -0.3f * x - 0.05f * v;
        v += a * 0.5f;
        x += v * 0.5f;
        muestras[i] = x;
        acumulado += x * x;
        if (i > 0 && (muestras[i] > 0) != (muestras[i - 1] > 0)) cruces++;
    }
    return cruces * 1000 + (int)(acumulado * 10.0f);
}
