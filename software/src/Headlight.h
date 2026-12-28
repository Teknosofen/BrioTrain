// Headlight.h - the RGB LED at the front of the locomotive

#pragma once
#include <Arduino.h>
#include <Preferences.h>
#include <atomic>

// Front WS2812 RGB LED. set() may be called from any task.
class Headlight {
public:
    // Turns the LED on in the color used last time, or the default color the first
    // time. Call once from setup().
    void begin();
    // Sends a changed color to the LED, and saves it to flash once the user has
    // settled on it. Does nothing if nothing has changed.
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

    // Only used by begin() and update(), so these need no protection.
    Preferences _prefs;        // storage in flash that survives power-off
    uint32_t _savedColor = 0;  // the color that is in flash now
    uint32_t _lastChange = 0;  // millis() when the setting last changed
};
