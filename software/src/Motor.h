// Motor.h - speed and direction control of the two drive motors
//
// Each motor has its own bridge in a DRV8833, but both bridges get the same signals,
// so the motors are controlled as if they were a single one.

#pragma once
#include <Arduino.h>
#include <atomic>

// Drives a DRV8833. Speed is -100 (full reverse) to 100 (full forward).
// setTarget(), stop() and keepAlive() may be called from any task.
class Motor {
public:
    // Sets up the PWM outputs with the motor stopped. Call once from setup().
    void begin();
    // Moves the actual speed towards the target and checks the safety timeout.
    void update(); // call often from loop()

    void setTarget(int percent); // ramps to the new speed
    void stop();                 // stops without ramp
    void keepAlive();            // the driver is still there

    // The speed last asked for. The actual speed may still be ramping towards it.
    int target() const { return _target; }

private:
    // Converts a speed to PWM signals for the DRV8833 inputs.
    void write(float percent);

    // The web server runs in a different task from loop(). Atomic variables let
    // the two tasks share these values safely without a lock.
    std::atomic<int> _target{0};
    std::atomic<bool> _stopNow{false};
    std::atomic<uint32_t> _lastContact{0};
    // Used only by update(), so these need no protection.
    float _speed = 0;
    uint32_t _lastUpdate = 0;
};
