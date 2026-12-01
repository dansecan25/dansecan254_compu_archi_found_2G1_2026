#define N 4
double A[N][N] = {{1, 2, 3, 4}, {0.5, -1, 2.25, 8}, {3, 3, 3, 3}, {-2, 0.125, 7, 1}};
double B[N][N] = {{2, 0, 1, 0}, {1, 1, 0, 0.5}, {0, -3, 4, 1}, {1.5, 2, 0, -1}};
double C[N][N];
float traza;

int main(void) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            double s = 0;
            for (int k = 0; k < N; k++) s += A[i][k] * B[k][j];
            C[i][j] = s;
        }
    float t = 0;
    for (int i = 0; i < N; i++) t += (float)C[i][i];
    traza = t;
    return (int)t;
}
