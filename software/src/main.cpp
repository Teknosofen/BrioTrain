// main.cpp - BrioTrain firmware, start-up and main loop
//
// Two tasks share the work: the web server receives commands in its own task and
// stores what is wanted, and loop() carries it out. The parts are:
//
//   Motor      speed ramp, safety stop and DRV8833 control
//   Headlight  front WS2812 LED
//   TrainWifi  access point and home network
//   Picture    picture at the top of the control page
//   WebUi      control page and HTTP API
//
// All settings are in include/config.h.

#include "Headlight.h"
#include "Motor.h"
#include "Picture.h"
#include "TrainWifi.h"
#include "WebUi.h"
#include "config.h"
#include <Arduino.h>

// Global because the web server keeps using them after setup() has finished.
static Motor motor;
static Headlight headlight;
static Picture picture;
static TrainWifi wifi;

// Returns true when "interval" milliseconds have passed since it last did so.
// "last" remembers that moment, so every use needs a variable of its own.
static bool elapsed(uint32_t &last, uint32_t interval) {
    const uint32_t now = millis();
    // Unsigned subtraction stays correct when millis() wraps around after 49 days.
    if (now - last < interval) return false;
    last = now;
    return true;
}

// Runs once at power-on or reset.
void setup() {
    motor.begin(); // first, so the motor outputs are defined right away
    // Status messages over USB, readable with "pio device monitor".
    Serial.begin(115200);
    headlight.begin();
    picture.begin();
    wifi.begin();
    // Last, because the web server needs the network to be up.
    startWebUi(motor, headlight, picture, wifi);
}

// Runs over and over without any delay(), and starts each update() when it is due.
// Nothing here may block for long, because the motor ramp and the safety stop
// depend on it. The Wi-Fi and web server tasks have higher priority and interrupt
// this loop whenever they have work to do, so it does not need to pause for them.
void loop() {
    // "static" keeps the values from one round to the next.
    static uint32_t lastMotor = 0;
    static uint32_t lastHeadlight = 0;
    static uint32_t lastWifi = 0;

    if (elapsed(lastMotor, MOTOR_UPDATE_MS)) motor.update();
    if (elapsed(lastHeadlight, HEADLIGHT_UPDATE_MS)) headlight.update();
    if (elapsed(lastWifi, WIFI_UPDATE_MS)) wifi.update();
}
