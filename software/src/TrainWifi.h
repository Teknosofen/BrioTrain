// TrainWifi.h - the train's access point and its link to the home network

#pragma once
#include <Arduino.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <atomic>
#include <mutex>

// Keeps the train's own access point running at all times, and also joins a
// home network when one has been saved.
class TrainWifi {
public:
    // State of the home network link. The access point is always on.
    enum class State { NotConfigured, Connecting, Connected, Failed };

    // Starts the access point and, if one is saved, joins the home network.
    void begin();
    // Answers name lookups and handles connecting, timeouts and retries.
    void update(); // call often from loop()

    // May be called from any task; the work is done in update().
    // Saves a network and connects to it. An empty name removes the saved one.
    void configure(const String &ssid, const String &password);
    void forget() { configure("", ""); }

    // Current link state and network name, shown on the web page.
    State state() const { return _state; }
    String ssid();

private:
    // Saves and applies what configure() was given.
    void applyRequest();
    // Starts connecting without waiting for the result.
    void connect();

    // Answers name lookups from phones on the access point.
    DNSServer _dns;
    // Settings in flash memory, kept when the power is off.
    Preferences _prefs;
    std::mutex _mutex; // guards the four fields below
    // The network in use, followed by a new one waiting to be applied.
    String _ssid, _password;
    String _newSsid, _newPassword;
    // Set by configure() in the web server task and handled by update().
    std::atomic<bool> _requestPending{false};
    std::atomic<State> _state{State::NotConfigured};
    // millis() when the current state began, for timeouts and retries.
    uint32_t _stateSince = 0;
};
