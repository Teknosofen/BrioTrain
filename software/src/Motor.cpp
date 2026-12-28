// Motor.cpp - see Motor.h for an overview

#include "Motor.h"
#include "config.h"

// Stop the build, with a clear message, if config.h asks for something the
// hardware cannot do.
static_assert(MOTOR_SUPPLY_VOLTAGE >= DRIVER_MIN_VOLTAGE, "Supply too low for the motor driver");

namespace {
// The ESP32 makes PWM with its "LEDC" peripheral. Each output uses a channel.
constexpr uint8_t CH_IN1 = 0; // channels 0 and 1 share one LEDC timer
constexpr uint8_t CH_IN2 = 1;
// 10 bits give 1024 duty cycle steps, 0 to 1023.
constexpr uint8_t PWM_BITS = 10;
constexpr uint32_t PWM_MAX = (1u << PWM_BITS) - 1;
// Highest duty cycle allowed, so the average motor voltage stays within the
// rating. No cap is needed if the supply is below the motor rating.
constexpr float MAX_DUTY =
    MOTOR_MAX_VOLTAGE < MOTOR_SUPPLY_VOLTAGE ? MOTOR_MAX_VOLTAGE / MOTOR_SUPPLY_VOLTAGE : 1.0f;
static_assert(MOTOR_MIN_DUTY < MAX_DUTY, "MOTOR_MIN_DUTY is above the voltage limit");
} // namespace

void Motor::begin() {
    // Configure the PWM channels, then connect them to the pins.
    ledcSetup(CH_IN1, MOTOR_PWM_HZ, PWM_BITS);
    ledcSetup(CH_IN2, MOTOR_PWM_HZ, PWM_BITS);
    ledcAttachPin(PIN_MOTOR_IN1, CH_IN1);
    ledcAttachPin(PIN_MOTOR_IN2, CH_IN2);
    // Make sure the motors are off before anything else starts.
    write(0);
    _lastUpdate = millis();
}

void Motor::setTarget(int percent) {
    // Refresh the timeout first. Otherwise update() could see the new target
    // together with an old timestamp and stop the train immediately.
    keepAlive();
    _target = constrain(percent, -100, 100);
}

void Motor::stop() {
    // The flag tells update() to skip the ramp.
    _target = 0;
    _stopNow = true;
}

void Motor::keepAlive() { _lastContact = millis(); }

void Motor::update() {
    // Read the timestamp first so it can never be newer than "now".
    const uint32_t lastContact = _lastContact;
    const uint32_t now = millis();
    // Largest speed change allowed since the previous call. Using the measured
    // time keeps the ramp correct even if loop() is delayed.
    const float maxStep = MOTOR_RAMP_PER_S * (now - _lastUpdate) / 1000.0f;
    _lastUpdate = now;

    // Safety stop: the phone has locked, closed the page or gone out of range.
    if (_target != 0 && now - lastContact > DRIVE_TIMEOUT_MS) {
        stop();
    }
    // exchange() reads the flag and clears it in one step, so a stop request that
    // arrives at the same moment cannot be lost.
    if (_stopNow.exchange(false)) {
        _speed = 0;
    }
    // Step towards the target, by no more than maxStep in either direction.
    _speed += constrain(_target - _speed, -maxStep, maxStep);
    write(_speed);
}

// The DRV8833 has no direction pin. One input is held high to select the
// direction and the other is pulsed, alternating between drive and brake. This
// gives the same speed control in both directions.
void Motor::write(float percent) {
    // Compensates for motors wired or mounted the other way round.
    if (MOTOR_REVERSED) percent = -percent;
    const float magnitude = fabsf(percent);
    // Treat anything below half a percent as standstill.
    if (magnitude < 0.5f) {
        ledcWrite(CH_IN1, 0); // both low: outputs off, the motors coast
        ledcWrite(CH_IN2, 0);
        return;
    }
    // Map 0-100 % speed to the usable range MOTOR_MIN_DUTY-MAX_DUTY.
    const float duty = MOTOR_MIN_DUTY + (MAX_DUTY - MOTOR_MIN_DUTY) * magnitude / 100.0f;
    // The pulsed input is low while driving and high while braking, so it gets
    // the inverse of the drive duty cycle.
    const uint32_t brake = lroundf((1.0f - duty) * PWM_MAX);
    // Forward: AIN1 and BIN1 high, AIN2 and BIN2 pulsed. Reverse: the other way round.
    ledcWrite(CH_IN1, percent > 0 ? PWM_MAX : brake);
    ledcWrite(CH_IN2, percent > 0 ? brake : PWM_MAX);
}
