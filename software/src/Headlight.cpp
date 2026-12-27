// Headlight.cpp - see Headlight.h for an overview

#include "Headlight.h"
#include "config.h"

void Headlight::begin() {
    // Send the color right away. A WS2812 keeps its last color through a
    // processor reset, so it may be showing something old.
    set(true, LED_DEFAULT_COLOR);
    update();
}

void Headlight::set(bool on, uint32_t rgb) {
    // Store the values first and raise the flag last, so update() never acts on
    // a half-finished change. The mask keeps only the 24 color bits.
    _on = on;
    _color = rgb & 0xFFFFFF;
    _changed = true;
}

void Headlight::update() {
    // Only loop() talks to the LED, which keeps two tasks from sending at once.
    if (_changed.exchange(false)) {
        // Black (0) is how a WS2812 is turned off.
        const uint32_t rgb = _on ? _color.load() : 0;
        // Part of the ESP32 Arduino core; it creates the precise WS2812 timing in
        // hardware. Each argument is one byte, so the shifts pick out R, G and B.
        neopixelWrite(PIN_LED_DATA, rgb >> 16, rgb >> 8, rgb);
    }
}
