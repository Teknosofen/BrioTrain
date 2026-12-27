// Headlight.h - the RGB LED at the front of the locomotive

#pragma once
#include <Arduino.h>
#include <atomic>

// Front WS2812 RGB LED. set() may be called from any task.
class Headlight {
public:
    // Turns the LED on in its default color. Call once from setup().
    void begin();
    // Sends a changed color to the LED. Does nothing if nothing has changed.
    void update(); // call from loop()
    // Stores the new setting; rgb is 0xRRGGBB. The color is remembered while the
    // light is off.
    void set(bool on, uint32_t rgb);

    // Current setting, shown on the web page.
    bool isOn() const { return _on; }
    uint32_t color() const { return _color; }

private:
    // Written by the web server task and read by loop(), hence atomic.
    std::atomic<bool> _on{true};
    std::atomic<uint32_t> _color{0};
    std::atomic<bool> _changed{false};
};
