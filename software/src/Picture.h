// Picture.h - the picture at the top of the control page
//
// There is always one picture. The original is built into the firmware. The user can
// replace it with one of their own, which is kept in the flash file system (LittleFS)
// and survives both restarts and firmware uploads.
//
// Both have the same format: 240 x 240 pixels, 2 bytes each (RGB565, high byte first).
// The browser converts photos to this format and draws them, so the train only stores
// and sends bytes.

#pragma once
#include <Arduino.h>
#include <FS.h>

// After begin(), all functions must be called from the same task: the web server's.
class Picture {
  public:
    static constexpr size_t BYTES = 240 * 240 * 2;

    // Opens the file system and looks for a picture chosen by the user. The very first
    // time, the file system is formatted, which takes a moment.
    void begin();

    // A number calculated from the contents. The page compares it with the picture it
    // shows, to know when to fetch a new one.
    uint32_t id() const { return _id; }
    // True if the user has chosen a picture.
    bool isCustom() const { return _custom; }

    // The original picture, BYTES long.
    static const uint8_t *original();
    // Reads up to "length" bytes of the user's picture, starting at "offset". Returns how
    // many were read. The file is closed again at once, because an open file cannot be
    // replaced: a slow phone would otherwise prevent others from changing the picture.
    size_t read(uint8_t *buffer, size_t length, size_t offset) const;

    // Receiving a new picture, piece by piece. The old one stays in use until uploadEnd()
    // has checked that everything arrived, so an interrupted upload does no harm.
    bool uploadBegin();
    void uploadWrite(const uint8_t *data, size_t length);
    bool uploadEnd(); // returns false if the picture could not be saved
    void uploadCancel();

    // Goes back to the original picture. Returns false on failure.
    bool reset();

  private:
    void useOriginal();

    bool _custom = false;
    uint32_t _id = 0;
    // Upload in progress
    File _upload;
    size_t _received = 0;    // bytes saved so far
    uint32_t _uploadId = 0;  // becomes _id when the upload is complete
};
