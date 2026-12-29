// WebUi.cpp - see WebUi.h for an overview
//
// The request handlers below run in the web server's own task, not in loop().
// They must be quick, and only use functions that are safe to call from any task.

#include "WebUi.h"
#include <ArduinoJson.h>
#include <ESPAsyncWebServer.h>
#include <WiFi.h>

// web/index.html is linked into the firmware by "embed_txtfiles" in
// platformio.ini. The linker creates this symbol name from the file path.
extern const char INDEX_HTML[] asm("_binary_web_index_html_start");

namespace {
// Port 80 is the standard port, so the address needs no port number.
AsyncWebServer server(80);

// The request that is sending a new picture right now, or nullptr. A picture arrives in
// many pieces, and two phones must not write to the same file at the same time.
AsyncWebServerRequest *uploader = nullptr;

// Sends a JSON document as the reply.
void sendJson(AsyncWebServerRequest *request, const JsonDocument &doc) {
    String body;
    serializeJson(doc, body);
    AsyncWebServerResponse *response = request->beginResponse(200, "application/json", body);
    // Live data must never be served from the browser's cache.
    response->addHeader("Cache-Control", "no-store");
    request->send(response);
}

// Reads a form field from the request body. Returns false if it is missing.
bool field(AsyncWebServerRequest *request, const char *name, String &value) {
    // "true" means: look in the POST body, not in the address.
    if (!request->hasParam(name, true)) return false;
    value = request->getParam(name, true)->value();
    return true;
}

// Converts text to a number. Returns false unless all of the text is a number,
// which String::toInt() would not tell us.
bool parseNumber(const String &text, int base, long &value) {
    // strtol() sets "end" to the first character it could not use.
    char *end = nullptr;
    value = strtol(text.c_str(), &end, base);
    return text.length() > 0 && *end == '\0';
}

// Names used for the Wi-Fi states in the API.
const char *stateName(TrainWifi::State state) {
    switch (state) {
    case TrainWifi::State::Connecting: return "connecting";
    case TrainWifi::State::Connected: return "connected";
    case TrainWifi::State::Failed: return "failed";
    default: return "not_configured";
    }
}

// Network search. A scan takes a few seconds, so the first request starts it and
// the page asks again until the result is ready.
void sendScan(AsyncWebServerRequest *request) {
    JsonDocument doc;
    JsonArray networks = doc["networks"].to<JsonArray>();
    // The number of networks found, or a negative code while there is no result.
    const int found = WiFi.scanComplete();
    if (found >= 0) {
        for (int i = 0; i < found; i++) {
            JsonObject network = networks.add<JsonObject>();
            network["ssid"] = WiFi.SSID(i);
            network["rssi"] = WiFi.RSSI(i);
        }
        // Free the memory. The next request then starts a new scan.
        WiFi.scanDelete();
    } else if (found == WIFI_SCAN_FAILED) { // also means "not started yet"
        WiFi.scanNetworks(true);
    }
    doc["scanning"] = found < 0;
    sendJson(request, doc);
}
} // namespace

void startWebUi(Motor &motor, Headlight &headlight, Picture &picture, TrainWifi &wifi) {
    // --- Control page ---
    server.on("/", HTTP_GET, [](AsyncWebServerRequest *request) {
        request->send(200, "text/html", INDEX_HTML);
    });

    // --- Status, requested by the page once a second ---
    server.on("/api/status", HTTP_GET, [&](AsyncWebServerRequest *request) {
        // Only the phone that is driving keeps the train running. Others that just
        // have the page open must not prevent the safety stop.
        if (request->hasParam("driving")) motor.keepAlive();
        // Format the color the way HTML color fields expect: #rrggbb.
        char color[8];
        snprintf(color, sizeof(color), "#%06x", static_cast<unsigned>(headlight.color()));
        JsonDocument doc;
        doc["name"] = wifi.name();
        doc["host"] = wifi.host();
        doc["speed"] = motor.target();
        doc["light"]["on"] = headlight.isOn();
        doc["light"]["color"] = color;
        // As text, because the page only compares it.
        doc["picture"]["id"] = String(picture.id(), HEX);
        doc["picture"]["custom"] = picture.isCustom();
        doc["wifi"]["state"] = stateName(wifi.state());
        doc["wifi"]["ssid"] = wifi.ssid();
        doc["wifi"]["ip"] = WiFi.localIP().toString();
        sendJson(request, doc);
    });

    // --- Drive: speed -100 to 100, negative is reverse ---
    server.on("/api/drive", HTTP_POST, [&](AsyncWebServerRequest *request) {
        String text;
        long speed;
        if (!field(request, "speed", text) || !parseNumber(text, 10, speed) || speed < -100 ||
            speed > 100) {
            request->send(400, "text/plain", "speed must be -100 to 100");
            return;
        }
        motor.setTarget(speed);
        // 204 means "done, nothing to send back".
        request->send(204);
    });

    // --- Stop at once ---
    server.on("/api/stop", HTTP_POST, [&](AsyncWebServerRequest *request) {
        motor.stop();
        request->send(204);
    });

    // --- Front LED ---
    server.on("/api/light", HTTP_POST, [&](AsyncWebServerRequest *request) {
        String on, text;
        long color;
        if (!field(request, "on", on) || !field(request, "color", text) || text.length() != 7 ||
            text[0] != '#' || !parseNumber(text.substring(1), 16, color)) {
            request->send(400, "text/plain", "need on=0|1 and color=#rrggbb");
            return;
        }
        headlight.set(on == "1", color);
        request->send(204);
    });

    // --- Name of the train ---
    server.on("/api/name", HTTP_POST, [&](AsyncWebServerRequest *request) {
        String name;
        bool valid = field(request, "name", name);
        name.trim();
        // The name is also the name of the Wi-Fi network, which can be 32 bytes long.
        valid = valid && name.length() <= 32;
        // Control characters, such as line breaks, would make the network hard to join.
        for (const char c : name) valid = valid && static_cast<uint8_t>(c) >= ' ' && c != 0x7F;
        if (!valid) {
            request->send(400, "text/plain",
                          "The name can have 32 characters. Letters like \u00e5, \u00e4 and \u00f6 count as two.");
            return;
        }
        motor.stop();
        wifi.rename(name);
        request->send(204);
    });

    // --- Picture at the top of the page ---
    // This address must come before the shorter /api/picture, which would match it too.
    server.on("/api/picture/reset", HTTP_POST, [&](AsyncWebServerRequest *request) {
        motor.stop(); // see the upload below
        if (picture.reset()) {
            request->send(204);
        } else {
            request->send(503, "text/plain", "Could not change the picture. Try again.");
        }
    });

    server.on("/api/picture", HTTP_GET, [&](AsyncWebServerRequest *request) {
        const String type = "application/octet-stream";
        AsyncWebServerResponse *response;
        if (picture.isCustom()) {
            // The server calls this function each time it has room to send some more.
            const uint32_t id = picture.id();
            response = request->beginResponse(
                type, Picture::BYTES, [&picture, id](uint8_t *buffer, size_t space, size_t sent) {
                    // If the picture was changed meanwhile, end here instead of mixing the
                    // two. The page then notices that data is missing, and tries again.
                    if (picture.id() != id) return static_cast<size_t>(0);
                    return picture.read(buffer, min(space, Picture::BYTES - sent), sent);
                });
        } else {
            response = request->beginResponse(200, type, Picture::original(), Picture::BYTES);
        }
        // The page asks for /api/picture?id=..., so a new picture has a new address and the
        // browser may keep this one. That saves a second or so each time the page is opened.
        const bool current = request->hasParam("id") &&
                             request->getParam("id")->value() == String(picture.id(), HEX);
        response->addHeader("Cache-Control", current ? "max-age=31536000" : "no-store");
        request->send(response);
    });

    // The body is the picture itself. The second function below receives it piece by piece,
    // and the first one is called at the end to answer.
    server.on(
        "/api/picture", HTTP_POST,
        [&](AsyncWebServerRequest *request) {
            if (uploader != request) {
                // The upload was never started, see below.
                if (request->contentLength() != Picture::BYTES) {
                    request->send(400, "text/plain", "The picture must be 115200 bytes");
                } else {
                    request->send(503, "text/plain", "Could not save the picture. Try again.");
                }
                return;
            }
            uploader = nullptr;
            if (picture.uploadEnd()) {
                request->send(204);
            } else {
                request->send(503, "text/plain", "Could not save the picture. Try again.");
            }
        },
        nullptr, // for files sent from a form, which we do not use
        [&](AsyncWebServerRequest *request, uint8_t *data, size_t length, size_t index,
            size_t total) {
            if (index == 0) {
                if (uploader != nullptr || total != Picture::BYTES) return;
                // Writing to flash pauses the rest of the program for short moments, so do
                // not do it at speed.
                motor.stop();
                if (!picture.uploadBegin()) return;
                uploader = request;
                // If the phone disappears half way, make room for the next attempt.
                request->onDisconnect([&picture, request]() {
                    if (uploader != request) return;
                    uploader = nullptr;
                    picture.uploadCancel();
                });
            }
            if (uploader == request) picture.uploadWrite(data, length);
        });

    // --- Wi-Fi setup ---
    server.on("/api/wifi/scan", HTTP_GET, sendScan);

    server.on("/api/wifi/forget", HTTP_POST, [&](AsyncWebServerRequest *request) {
        wifi.forget();
        request->send(204);
    });

    server.on("/api/wifi/connect", HTTP_POST, [&](AsyncWebServerRequest *request) {
        String ssid, password;
        // A missing password is accepted, since open networks have none.
        field(request, "password", password);
        // These length limits come from the Wi-Fi standard.
        if (!field(request, "ssid", ssid) || ssid.length() == 0 || ssid.length() > 32 ||
            (password.length() != 0 && (password.length() < 8 || password.length() > 63))) {
            request->send(400, "text/plain",
                          "Need a network name, and a password of 8-63 characters or none");
            return;
        }
        wifi.configure(ssid, password);
        request->send(204);
    });

    // On the access point, send everything else to the control page. This is
    // what makes phones open the page by themselves after joining.
    server.onNotFound([](AsyncWebServerRequest *request) {
        if (request->client()->localIP() == WiFi.softAPIP()) {
            request->redirect("http://" + WiFi.softAPIP().toString() + "/");
        } else {
            request->send(404, "text/plain", "Not found");
        }
    });

    server.begin();
}
