// Diagnostics.cpp - reports the state of the train over USB, once a second
//
// Only part of the "diagnostics" build in platformio.ini, never of the normal firmware.
// It is the complete firmware plus this file, so the train can be used as usual meanwhile:
//
//   pio run -e diagnostics -t upload
//   pio device monitor
//
// Upload the normal firmware again when done: pio run -t upload
//
// Example: 42 s | home -61 dBm good, channel 10 | phones 1 | free memory 194292, lowest 192036
//
//   home      signal from the home network. Closer to 0 is better: -60 is good, -80 is
//             weak and -90 barely works. First check the antenna if it is low.
//   phones    connected to the train's own network
//   memory    in bytes. A number that keeps falling means a memory leak.
//   A lost connection is reported with its reason. If the lines stop or the time starts
//   over from 0, the program has hung or restarted.

#include <Arduino.h>
#include <WiFi.h>

namespace {
const char *quality(int rssi) {
    if (rssi >= -67) return "good";
    if (rssi >= -75) return "fair";
    if (rssi >= -85) return "weak";
    return "very weak, check the antenna";
}

void onDisconnect(WiFiEvent_t, WiFiEventInfo_t info) {
    const auto reason = static_cast<wifi_err_reason_t>(info.wifi_sta_disconnected.reason);
    Serial.printf("Home network disconnected: %s (%d)\n", WiFi.disconnectReasonName(reason),
                  static_cast<int>(reason));
}

// Runs as a task of its own, so that it reports even if loop() should hang.
void report(void *) {
    WiFi.onEvent(onDisconnect, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
    while (true) {
        // Pauses only this task, not the train.
        vTaskDelay(pdMS_TO_TICKS(1000));
        char home[64] = "not connected";
        if (WiFi.status() == WL_CONNECTED) {
            const int rssi = WiFi.RSSI();
            snprintf(home, sizeof(home), "%d dBm %s, channel %d", rssi, quality(rssi),
                     static_cast<int>(WiFi.channel()));
        }
        Serial.printf("%lu s | home %s | phones %d | free memory %u, lowest %u\n",
                      millis() / 1000, home, WiFi.softAPgetStationNum(),
                      static_cast<unsigned>(ESP.getFreeHeap()),
                      static_cast<unsigned>(ESP.getMinFreeHeap()));
    }
}
} // namespace

// The Arduino framework calls this function before setup(), if it exists. That way
// main.cpp needs no changes for the diagnostics.
extern "C" void initVariant() { xTaskCreate(report, "diagnostics", 4096, nullptr, 1, nullptr); }
