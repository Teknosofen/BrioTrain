// TrainWifi.cpp - see TrainWifi.h for an overview

#include "TrainWifi.h"
#include "config.h"
#include <ESPmDNS.h>
#include <WiFi.h>

// sizeof includes the terminating zero, so an empty password has size 1.
static_assert(sizeof(AP_PASSWORD) == 1 || (sizeof(AP_PASSWORD) >= 9 && sizeof(AP_PASSWORD) <= 64),
              "AP_PASSWORD must be empty or 8-63 characters");

// The default name. The last four characters are the end of the serial number (MAC
// address) that every chip gets in the factory.
static String defaultName() {
    // The bytes come in reverse order, so the last ones are in the highest bits.
    const uint64_t mac = ESP.getEfuseMac();
    char name[33]; // longest network name allowed, plus the terminating zero
    snprintf(name, sizeof(name), "%s-%02X%02X", DEFAULT_NAME,
             static_cast<unsigned>(mac >> 32 & 0xFF), static_cast<unsigned>(mac >> 40 & 0xFF));
    return name;
}

String TrainWifi::makeHost(const String &name) {
    String host;
    for (size_t i = 0; i < name.length(); i++) {
        uint8_t c = name[i];
        // Letters outside English take two bytes or more in UTF-8. The common Swedish
        // ones all start with 0xC3 and are replaced by the closest English letter.
        if (c == 0xC3 && i + 1 < name.length()) {
            switch (static_cast<uint8_t>(name[++i])) {
            case 0x85: case 0xA5: // Å å
            case 0x84: case 0xA4: c = 'a'; break; // Ä ä
            case 0x96: case 0xB6: c = 'o'; break; // Ö ö
            case 0x89: case 0xA9: c = 'e'; break; // É é
            default: continue;
            }
        }
        if (c >= 0x80) continue; // part of some other character: leave it out
        if (isalnum(c)) {
            host += static_cast<char>(tolower(c));
        } else if (host.length() > 0 && !host.endsWith("-")) {
            host += '-'; // spaces and signs become one single hyphen
        }
    }
    // A hyphen is not allowed at the end.
    if (host.endsWith("-")) host.remove(host.length() - 1);
    return host;
}

void TrainWifi::begin() {
    // Load the saved network. Both are empty the first time the train starts.
    _prefs.begin("wifi");
    _ssid = _prefs.getString("ssid", "");
    _password = _prefs.getString("password", "");
    _name = _prefs.getString("name", "");
    if (_name.length() == 0) _name = defaultName();
    _host = makeHost(_name);
    // A name with only signs or foreign letters gives no address, so use the default.
    if (_host.length() == 0) _host = makeHost(defaultName());

    // We store the credentials ourselves, so the Wi-Fi library should not.
    WiFi.persistent(false);
    // The host name must be set before the Wi-Fi is started.
    WiFi.setHostname(_host.c_str());
    // AP = our own access point, STA = client on the home network. Both at once.
    WiFi.mode(WIFI_AP_STA);
    // Reconnecting is done in update(): the built-in version scans constantly,
    // which makes the access point unusable while the home network is away.
    WiFi.setAutoReconnect(false);
    if (!WiFi.softAP(_name.c_str(), AP_PASSWORD)) {
        Serial.println("Could not start the access point");
    }
    // Answer every name lookup on the access point with our own address.
    _dns.start(53, "*", WiFi.softAPIP());

    // mDNS is what makes addresses ending in .local work without a router setup.
    if (MDNS.begin(_host.c_str())) {
        MDNS.addService("http", "tcp", 80);
    }
    Serial.printf("Access point \"%s\" at http://%s/\n", _name.c_str(),
                  WiFi.softAPIP().toString().c_str());
    if (_ssid.length() > 0) connect();
}

void TrainWifi::configure(const String &ssid, const String &password) {
    // Only store the request here. The slow work happens in update(), so the web
    // server can answer the phone before the radio may change channel.
    std::lock_guard<std::mutex> lock(_mutex);
    _newSsid = ssid;
    _newPassword = password;
    _requestPending = true;
}

void TrainWifi::rename(const String &name) {
    // Only store the request here, as in configure().
    std::lock_guard<std::mutex> lock(_mutex);
    _newName = name;
    _renamePending = true;
}

String TrainWifi::ssid() {
    // The lock is needed because a String cannot be read safely while another
    // task changes it.
    std::lock_guard<std::mutex> lock(_mutex);
    return _ssid;
}

void TrainWifi::applyRequest() {
    {
        // Hold the lock only while copying, not during the slow flash writes.
        std::lock_guard<std::mutex> lock(_mutex);
        _requestPending = false;
        _ssid = _newSsid;
        _password = _newPassword;
    }
    // Save to flash so the train reconnects by itself after a restart.
    _prefs.putString("ssid", _ssid);
    _prefs.putString("password", _password);
    // Leave the previous network before joining the new one.
    WiFi.disconnect();
    if (_ssid.length() > 0) {
        connect();
    } else {
        _state = State::NotConfigured;
    }
}

void TrainWifi::applyName() {
    String name;
    {
        std::lock_guard<std::mutex> lock(_mutex);
        _renamePending = false;
        name = _newName;
    }
    // An empty text is saved too; begin() then uses the default name.
    _prefs.putString("name", name);
    _restarting = true;
    _restartSince = millis();
}

void TrainWifi::connect() {
    Serial.printf("Connecting to \"%s\"\n", _ssid.c_str());
    // Networks without a password need nullptr rather than an empty text.
    WiFi.begin(_ssid.c_str(), _password.length() > 0 ? _password.c_str() : nullptr);
    _state = State::Connecting;
    _stateSince = millis();
}

void TrainWifi::update() {
    // Handle one waiting name lookup, if there is one.
    _dns.processNextRequest();

    if (_requestPending) applyRequest();
    if (_renamePending) applyName();
    // The motors stop too, because the driver turns them off without signals.
    if (_restarting && millis() - _restartSince > RESTART_DELAY_MS) ESP.restart();

    // Time in the current state. Unsigned subtraction stays correct even when
    // millis() wraps around after 49 days.
    const uint32_t elapsed = millis() - _stateSince;
    const bool linkUp = WiFi.status() == WL_CONNECTED;

    // A small state machine, so nothing here ever blocks the motor control.
    switch (_state.load()) {
    // Nothing to do until a network is saved.
    case State::NotConfigured:
        break;
    // Waiting for the result of connect().
    case State::Connecting:
        if (linkUp) {
            _state = State::Connected;
            Serial.printf("Connected: http://%s.local/ or http://%s/\n", _host.c_str(),
                          WiFi.localIP().toString().c_str());
        } else if (elapsed > WIFI_CONNECT_TIMEOUT_MS) {
            WiFi.disconnect();
            _state = State::Failed;
            _stateSince = millis();
            Serial.println("Could not connect to the home network");
        }
        break;
    // Watch for the link going down.
    case State::Connected:
        if (!linkUp) {
            _state = State::Failed;
            _stateSince = millis();
            Serial.println("Lost the home network");
        }
        break;
    // Wait, then try again.
    case State::Failed:
        // Connecting can move the radio to another channel, so do not disturb
        // anyone who is driving through the access point.
        if (elapsed > WIFI_RETRY_INTERVAL_MS && WiFi.softAPgetStationNum() == 0) {
            connect();
        }
        break;
    }
}
