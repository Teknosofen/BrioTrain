// TrainWifi.h - the train's access point and its link to the home network

#pragma once
#include <Arduino.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <atomic>
#include <mutex>

// Keeps the train's own access point running at all times, and also joins a
// home network when one has been saved. Also looks after the train's name, since it is
// used for the access point and the network address.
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

    // Saves a new name and restarts the train, so that everything starts with it.
    // An empty name brings back the default one.
    void rename(const String &name);

    // The train's name, and the address made from it: "Lilla Åke" has the address
    // http://lilla-ake.local. Neither changes until the restart, so they can be read
    // from any task without a lock.
    const String &name() const { return _name; }
    const String &host() const { return _host; }
    // Turns a name into an address, using only the characters allowed there.
    static String makeHost(const String &name);

    // Current link state and network name, shown on the web page.
    State state() const { return _state; }
    String ssid();

private:
    // Saves and applies what configure() was given.
    void applyRequest();
    // Saves what rename() was given and prepares the restart.
    void applyName();
    // Starts connecting without waiting for the result.
    void connect();

    // Answers name lookups from phones on the access point.
    DNSServer _dns;
    // Settings in flash memory, kept when the power is off.
    Preferences _prefs;
    std::mutex _mutex; // guards the five fields below
    // The network in use, followed by a new one waiting to be applied.
    String _ssid, _password;
    String _newSsid, _newPassword;
    String _newName;
    // Set by configure() and rename() in the web server task and handled by update().
    std::atomic<bool> _requestPending{false};
    std::atomic<bool> _renamePending{false};
    std::atomic<State> _state{State::NotConfigured};
    // millis() when the current state began, for timeouts and retries.
    uint32_t _stateSince = 0;
    // Set once by begin().
    String _name, _host;
    // Used only by update(): a restart is coming, and when it was decided.
    bool _restarting = false;
    uint32_t _restartSince = 0;
};
