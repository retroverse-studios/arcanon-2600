/* Is the shuffle fair? The cartridge's dice and its deal, copied from Rand
 * (src/cart_fixed.inc) and TaDeal (src/table.inc), run far more often than the
 * console's own code can be.
 *
 *   fair stats PACK DRAWS DEALS SEED     PACK 22 or 78, DRAWS a frame: chi-square, and how many there are to be free
 *   fair hands PACK DRAWS DEALS SEED     the hands themselves, which tests/test_game.py compares with the cartridge's
 *
 * A frame turns the dice once, and then draws one card or two. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ROLLS 3                                 /* for each draw: only the last is used */
static uint32_t dice;

static int roll(void) {
    for (int i = 0; i < 8; i++) {
        int c = dice & 1;
        dice >>= 1;
        if (c) dice ^= 0x80200003u;
    }
    return dice & 255;
}

int main(int argc, char **argv) {
    if (argc != 6) return 2;
    int hands = !strcmp(argv[1], "hands"), n = atoi(argv[2]), draws = atoi(argv[3]), m = 2 * n, mask = n == 22 ? 63 : 255;
    long deals = atol(argv[4]);
    static long place[6][156], beside[78][78];
    dice = strtoul(argv[5], 0, 0);
    for (long h = 0; h < deals; h++) {
        int d[6], k = 0;
        for (int t = 0; k < 6; t++) {
            int b, same = 0;
            if (t % draws == 0) roll();
            for (int i = 0; i < ROLLS; i++) b = roll();
            b &= mask;
            if (b >= m) continue;
            for (int i = 0; i < k; i++) same |= (d[i] ^ b) < 2;
            if (!same) d[k++] = b;
        }
        if (hands) {
            for (int i = 0; i < 6; i++) printf("%d%c", d[i], i < 5 ? ' ' : '\n');
            continue;
        }
        for (int i = 0; i < 6; i++) place[i][d[i]]++;
        for (int i = 0; i < 5; i++) beside[d[i] >> 1][d[i + 1] >> 1]++;
        for (int i = roll() % 7; i >= 0; i--) roll();   /* the reading, before the next */
    }
    if (hands) return 0;
    double x = 0, y = 0, e = (double)deals / m, f = 5.0 * deals / n / (n - 1);
    for (int i = 0; i < 6; i++) for (int j = 0; j < m; j++) x += (place[i][j] - e) * (place[i][j] - e) / e;
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j) y += (beside[i][j] - f) * (beside[i][j] - f) / f;
    printf("%.1f %d %.1f %d\n", x, 6 * (m - 1), y, n * (n - 1) - 1);
    return 0;
}
