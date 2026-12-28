// Headlight.cpp - see Headlight.h for an overview

#include "Headlight.h"
#include "config.h"

void Headlight::begin() {
    // Load the saved color. The second value is used when nothing is saved yet.
    _prefs.begin("light");
    _savedColor = _prefs.getUInt("color", LED_DEFAULT_COLOR);
    // Send the color right away. A WS2812 keeps its last color through a
    // processor reset, so it may be showing something old. The light always starts
    // switched on; only the color is remembered.
    set(true, _savedColor);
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
        // hardware. Each variable is one byte, so the shifts pick out R, G and B.
        const uint8_t red = rgb >> 16;
        const uint8_t green = rgb >> 8;
        const uint8_t blue = rgb;
        // neopixelWrite() always sends its second color (green) before its first
        // (red). For an LED that wants red first, the two are swapped here.
        if (LED_ORDER_RGB) {
            neopixelWrite(PIN_LED_DATA, green, red, blue);
        } else {
            neopixelWrite(PIN_LED_DATA, red, green, blue);
        }
        // Every change restarts the waiting time before saving.
        _lastChange = millis();
    }

    // Save the color when it has been left alone for a while. Comparing with the
    // saved color avoids writing the same value again.
    const uint32_t color = _color;
    if (color != _savedColor && millis() - _lastChange >= LED_SAVE_DELAY_MS) {
        _prefs.putUInt("color", color);
        // Set even if the write failed, so a fault cannot cause endless retries.
        _savedColor = color;
    }
}
