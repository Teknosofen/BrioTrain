// config.h - all settings for the BrioTrain firmware

#pragma once
#include <Arduino.h>

// Everything you are likely to change while building the train is in this file.

// ---------- Network ----------
// Name of the Wi-Fi network that the train itself creates.
static constexpr char AP_SSID[] = "BrioTrain";
// Password for that network. An open network is the easiest to join, but it
// also lets anyone nearby drive the train.
static constexpr char AP_PASSWORD[] = "";      // empty = open; otherwise 8-63 characters
// Name announced on the network with mDNS, which adds the ".local" ending.
static constexpr char HOSTNAME[] = "briotrain"; // http://briotrain.local

// How long to try to join the home network before giving up.
static constexpr uint32_t WIFI_CONNECT_TIMEOUT_MS = 15000;
// How long to wait after a failure before trying the home network again.
static constexpr uint32_t WIFI_RETRY_INTERVAL_MS = 60000;

// ---------- Motor (DRV8871, both motors in parallel) ----------
// The DRV8871 is controlled by two logic inputs, IN1 and IN2. "D0" and "D1"
// are the pin names printed on the XIAO board (GPIO1 and GPIO2).
static constexpr uint8_t PIN_MOTOR_IN1 = D0;
static constexpr uint8_t PIN_MOTOR_IN2 = D1;
static constexpr bool MOTOR_REVERSED = false;  // true if "forward" runs backwards

// PWM frequency. The DRV8871 accepts up to 200 kHz.
static constexpr uint32_t MOTOR_PWM_HZ = 20000; // above hearing range
// The supply is higher than the motors are rated for, so the firmware caps the
// PWM duty cycle at MOTOR_MAX_VOLTAGE / MOTOR_SUPPLY_VOLTAGE. With 9 V and 6 V
// that is 67 %. Set these to match your hardware.
static constexpr float MOTOR_SUPPLY_VOLTAGE = 9.0f; // DC/DC boost output
static constexpr float DRIVER_MIN_VOLTAGE = 6.5f;   // DRV8871 data sheet limit
static constexpr float MOTOR_MAX_VOLTAGE = 6.0f; // limits the duty cycle
// Motors need a certain push before they turn at all. Speed 1-100 % is mapped
// to the range from this duty cycle up to the cap above, so that low speeds
// move the train instead of just making it hum. Range 0.0-1.0.
static constexpr float MOTOR_MIN_DUTY = 0.20f;  // duty at which the train just starts to roll
// Gentle acceleration keeps wagons coupled and limits the current peak drawn
// from the cell. 100 means standstill to full speed in one second.
static constexpr float MOTOR_RAMP_PER_S = 100.0f; // speed change, percent per second

// Stop if the phone that is driving has not been heard from for this long.
// The web page reports in once a second while driving, so this allows for a
// couple of lost messages.
static constexpr uint32_t DRIVE_TIMEOUT_MS = 3000;

// ---------- Front RGB LED (WS2812) ----------
// A WS2812 has its own controller chip and needs only one data wire (DIN).
static constexpr uint8_t PIN_LED_DATA = D8;
// Color at power-on, written as 0xRRGGBB.
static constexpr uint32_t LED_DEFAULT_COLOR = 0xFFB450; // warm white
