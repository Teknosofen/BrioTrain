// config.h - all settings for the BrioTrain firmware

#pragma once
#include <Arduino.h>

// Everything you are likely to change while building the train is in this file.

// ---------- Timing of the main loop ----------
// loop() runs as fast as it can and calls each update() when its interval has
// passed. All values are in milliseconds.
static constexpr uint32_t MOTOR_UPDATE_MS = 5;      // 200 steps per second, a smooth ramp
static constexpr uint32_t HEADLIGHT_UPDATE_MS = 20; // 50 colors per second look continuous
static constexpr uint32_t WIFI_UPDATE_MS = 10;      // also answers name lookups from phones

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
// The DRV8871 is controlled by two logic inputs, IN1 and IN2. "D1" and "D2"
// are the pin names printed on the XIAO board (GPIO3 and GPIO4).
// Do not use D0, D8 or D9 on the ESP32-C3: the chip reads them at start-up to
// choose its boot mode, and a connected circuit could keep it from starting.
// D6 is best avoided too, because it sends out text during start-up.
static constexpr uint8_t PIN_MOTOR_IN1 = D1;
static constexpr uint8_t PIN_MOTOR_IN2 = D2;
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
static constexpr uint8_t PIN_LED_DATA = D10;
// The order in which the LED expects its three color bytes.
// true  = red, green, blue: round 5 mm LED, Adafruit 1938
// false = green, red, blue: the usual square WS2812 on a small circuit board
// If red and green are swapped on the train, change this value.
static constexpr bool LED_ORDER_RGB = true;
// Color until the user has chosen one, written as 0xRRGGBB.
static constexpr uint32_t LED_DEFAULT_COLOR = 0xFFB450; // warm white
// A chosen color is saved to flash when it has been left unchanged for this long.
// Flash wears out after many writes, and dragging in the color picker produces
// many colors per second, so they must not all be saved.
static constexpr uint32_t LED_SAVE_DELAY_MS = 2000;
