// WebUi.h - web server with the control page and the HTTP API

#pragma once
#include "Headlight.h"
#include "Motor.h"
#include "Picture.h"
#include "TrainWifi.h"

// Serves the control page and the HTTP API described in software/README.md.
// The objects are used for as long as the server runs, so they must never be
// destroyed. In main.cpp they are global for that reason.
void startWebUi(Motor &motor, Headlight &headlight, Picture &picture, TrainWifi &wifi);
