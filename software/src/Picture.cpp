// Picture.cpp - see Picture.h for an overview

#include "Picture.h"
#include <LittleFS.h>
#include <esp_rom_crc.h>

// web/picture.raw is linked into the firmware by "embed_files" in platformio.ini. The
// linker creates this symbol name from the file path. tools/picture.py checks its size.
extern const uint8_t ORIGINAL[] asm("_binary_web_picture_raw_start");

namespace {
constexpr char FILE_NAME[] = "/picture.raw";
// A new picture is written here first, and renamed when it is complete.
constexpr char UPLOAD_NAME[] = "/upload.raw";
} // namespace

const uint8_t *Picture::original() { return ORIGINAL; }

void Picture::useOriginal() {
    _custom = false;
    _id = esp_rom_crc32_le(0, ORIGINAL, BYTES);
}

void Picture::begin() {
    useOriginal();
    // "true" means: format the file system if it cannot be opened.
    if (!LittleFS.begin(true)) {
        Serial.println("No file system, only the original picture can be used");
        return;
    }
    // Left behind if the power was cut during an upload.
    if (LittleFS.exists(UPLOAD_NAME)) LittleFS.remove(UPLOAD_NAME);

    if (!LittleFS.exists(FILE_NAME)) return;
    File file = LittleFS.open(FILE_NAME, "r");
    if (!file || file.size() != BYTES) return;
    // Calculate the id from the whole file, one small piece at a time.
    uint8_t buffer[512];
    uint32_t id = 0;
    size_t total = 0;
    while (const size_t length = file.read(buffer, sizeof(buffer))) {
        id = esp_rom_crc32_le(id, buffer, length);
        total += length;
    }
    // A file that cannot be read to the end is not used.
    if (total != BYTES) return;
    _id = id;
    _custom = true;
}

size_t Picture::read(uint8_t *buffer, size_t length, size_t offset) const {
    File file = LittleFS.open(FILE_NAME, "r");
    if (!file || !file.seek(offset)) return 0;
    return file.read(buffer, length); // the file is closed when "file" goes out of scope
}

bool Picture::uploadBegin() {
    _received = 0;
    _uploadId = 0;
    _upload = LittleFS.open(UPLOAD_NAME, "w");
    return static_cast<bool>(_upload);
}

void Picture::uploadWrite(const uint8_t *data, size_t length) {
    // If a write fails, or there is too much data, _received ends up different from
    // BYTES and uploadEnd() rejects the picture.
    if (_received + length > BYTES) {
        _received = BYTES + 1;
        return;
    }
    _received += _upload.write(data, length);
    _uploadId = esp_rom_crc32_le(_uploadId, data, length);
}

bool Picture::uploadEnd() {
    _upload.close();
    // rename() replaces the old picture in one step, so there is never half a picture.
    if (_received != BYTES || !LittleFS.rename(UPLOAD_NAME, FILE_NAME)) {
        LittleFS.remove(UPLOAD_NAME);
        return false;
    }
    _id = _uploadId;
    _custom = true;
    return true;
}

void Picture::uploadCancel() {
    _upload.close();
    LittleFS.remove(UPLOAD_NAME);
}

bool Picture::reset() {
    if (_custom && !LittleFS.remove(FILE_NAME)) return false;
    useOriginal();
    return true;
}
