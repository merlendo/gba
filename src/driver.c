#include "driver.h"
#include <stdint.h>

volatile uint16_t *vram_addr = (void *)0x06000000;
volatile uint16_t *lcd_dispcnt_addr = (void *)0x04000000; // LCD Display Control

void dinit(void) {
    // configure the LCD
    // - select mode 3 : full screen Video RAM
    // - select background 2 : required by the mode 3
    *lcd_dispcnt_addr = 0x0403;
}

void dclear(color_t color) {
    for (uint16_t i = 0; i < DISPLAY_WIDTH * DISPLAY_HEIGHT; i++) {
        vram_addr[i] = color;
    }
}

void dpixel(int x, int y, color_t color) {
    if (x < 0 || y < 0 || x >= DISPLAY_WIDTH || y >= DISPLAY_HEIGHT)
        return;
    vram_addr[y * DISPLAY_WIDTH + x] = color;
}

void dline(int16_t x1, int16_t y1, int16_t x2, int16_t y2, color_t color) {
}

void drect(int16_t x1, int16_t y1, int16_t x2, int16_t y2, color_t color) {
    // The rectangle is out of bound.
    if (x1 >= DISPLAY_WIDTH || y1 >= DISPLAY_HEIGHT || x2 < 0 || y2 < 0)
        return;

    // Swap the corner if wrong values.
    if (x1 > x2) {
        x1 = x1 ^ x2;
        x2 = x1 ^ x2;
        x1 = x1 ^ x2;
    }
    if (y1 > y2) {
        y1 = y1 ^ y2;
        y2 = y1 ^ y2;
        y1 = y1 ^ y2;
    }

    // Clipping.
    if (x1 < 0)
        x1 = 0;
    if (y1 < 0)
        y1 = 0;
    if (x2 >= DISPLAY_WIDTH)
        x2 = DISPLAY_WIDTH - 1;
    if (y2 >= DISPLAY_HEIGHT)
        y2 = DISPLAY_HEIGHT - 1;

    // Fill rectangle.
    int16_t width_rectangle = x2 - x1 + 1;
    int16_t height_rectangle = y2 - y1 + 1;
    for (int16_t y = 0; y < height_rectangle; y++) {
        volatile uint16_t *line = vram_addr + (y1 + y) * DISPLAY_WIDTH + x1;
        for (int16_t x = 0; x < width_rectangle; x++) {
            line[x] = color;
        }
    }
}

color_t dgetpixel(int x, int y) {
    if (x < 0 || y < 0 || x >= DISPLAY_WIDTH || y >= DISPLAY_HEIGHT)
        return C_NONE;
    return vram_addr[y * DISPLAY_WIDTH + x];
}
