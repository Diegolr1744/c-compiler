int main() {
    int i;
    int total;

    i = 0;
    total = 0;

    while (i < 3) {
        total = total + i;
        i = i + 1;
    }

    for (i = 0; i < 3; i = i + 1) {
        total = total + 2;
    }

    do {
        total = total + 1;
        i = i - 1;
    } while (i > 0);

    printf(total);
    return total;
}
