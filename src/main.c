#include "driver.h"
#include <stdbool.h>
#include <stdint.h>

typedef uint16_t u16;
typedef uint32_t u32;

void gba_main(u32 r15, u32 r14, u32 r13) {
    (void)r15;
    (void)r14;
    (void)r13;

    dinit();
    dclear(C_BLACK);

    // RGB palette.
    for (int16_t i = 0; i <= 31; i++) {
        int16_t x1 = (DISPLAY_WIDTH / 32) * i;
        int16_t x2 = (i + 1) * DISPLAY_WIDTH / 32 - 1;
        drect(x1, 0, x2, 40, C_RGB15(i, 0, 0));
        drect(x1, 40, x2, 80, C_RGB15(0, i, 0));
        drect(x1, 80, x2, 120, C_RGB15(0, 0, i));
        drect(x1, 120, x2, 160, C_RGB15(i, i, i));
    }
    while (true) {
        ;
    }
}
