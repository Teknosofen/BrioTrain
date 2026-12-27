// main.cpp - BrioTrain firmware, start-up and main loop
//
// Two tasks share the work: the web server receives commands in its own task and
// stores what is wanted, and loop() carries it out. The parts are:
//
//   Motor      speed ramp, safety stop and DRV8871 control
//   Headlight  front WS2812 LED
//   TrainWifi  access point and home network
//   WebUi      control page and HTTP API
//
// All settings are in include/config.h.

#include "Headlight.h"
#include "Motor.h"
#include "TrainWifi.h"
#include "WebUi.h"
#include <Arduino.h>

// Global because the web server keeps using them after setup() has finished.
static Motor motor;
static Headlight headlight;
static TrainWifi wifi;

// Runs once at power-on or reset.
void setup() {
    motor.begin(); // first, so the motor outputs are defined right away
    // Status messages over USB, readable with "pio device monitor".
    Serial.begin(115200);
    headlight.begin();
    wifi.begin();
    // Last, because the web server needs the network to be up.
    startWebUi(motor, headlight, wifi);
}

// Runs over and over. Nothing here may block for long, because the motor ramp and
// the safety stop depend on it.
void loop() {
    motor.update();
    headlight.update();
    wifi.update();
    // Gives other tasks time to run. 200 rounds per second is plenty for a
    // smooth ramp.
    delay(5);
}
