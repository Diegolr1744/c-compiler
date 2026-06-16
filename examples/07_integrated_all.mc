int suma(int a, int b) {
    return a + b;
}

int factorial(int n) {
    if (n <= 1) {
        return 1;
    } else {
        return n * factorial(n - 1);
    }
}

float mitad(float x) {
    return x / 2.0;
}

int main() {
    int i;
    int total;
    int opcion;
    float f;

    i = 0;
    total = 0;
    opcion = 2;
    f = mitad(5);

    while (i < 3) {
        total = total + i;
        i = i + 1;
    }

    for (i = 0; i < 3; i = i + 1) {
        total = total + suma(i, 1);
    }

    do {
        total = total + 1;
        i = i - 1;
    } while (i > 0);

    switch (opcion) {
        case 1:
            total = total + 10;
            break;
        case 2:
            total = total + factorial(5);
            break;
        default:
            total = total + 30;
            break;
    }

    printf(total);
    printf(f);
    return total;
}
