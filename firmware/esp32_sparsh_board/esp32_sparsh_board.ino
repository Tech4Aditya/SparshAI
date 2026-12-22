/*
 * SparshAI 6-dot Braille cell firmware starter
 * Transport: USB serial, newline-delimited JSON, 115200 baud.
 * Hardware assumption: six micro-servos with a mechanically safe linkage.
 * This is a bench prototype sketch, not a validated assistive device.
 * Add a physical emergency-stop and guarded power stage before user testing.
 * Dependency: ArduinoJson v7 and ESP32Servo.
 */
#include <ArduinoJson.h>
#include <ESP32Servo.h>

static const uint8_t DOT_COUNT = 6;
// Avoid GPIO12 (MTDI strapping pin) on classic ESP32 boards. Confirm these
// pins against your exact ESP32 module before wiring.
static const uint8_t SERVO_PINS[DOT_COUNT] = {13, 14, 25, 26, 27, 32};
static const int DOT_DOWN_ANGLE = 15;
static const int DOT_UP_ANGLE = 75;
static const uint16_t SERVO_SETTLE_MS = 220;

Servo dots[DOT_COUNT];
String inputLine;
uint8_t currentCell = 0;

void respond(bool ok, const char* action, const char* message) {
  JsonDocument response;
  response["ok"] = ok;
  response["action"] = action;
  response["message"] = message;
  response["cell_index"] = currentCell;
  serializeJson(response, Serial);
  Serial.println();
}

void clearCell() {
  for (uint8_t i = 0; i < DOT_COUNT; i++) dots[i].write(DOT_DOWN_ANGLE);
  delay(SERVO_SETTLE_MS);
}

bool setCell(JsonArrayConst raisedDots) {
  bool shouldRaise[DOT_COUNT] = {false, false, false, false, false, false};
  for (JsonVariantConst value : raisedDots) {
    if (!value.is<int>()) return false;
    int dot = value.as<int>();
    if (dot < 1 || dot > 6) return false;
    shouldRaise[dot - 1] = true;
  }
  for (uint8_t i = 0; i < DOT_COUNT; i++) {
    dots[i].write(shouldRaise[i] ? DOT_UP_ANGLE : DOT_DOWN_ANGLE);
  }
  delay(SERVO_SETTLE_MS);
  return true;
}

void handleCommand(const String& line) {
  JsonDocument request;
  DeserializationError error = deserializeJson(request, line);
  if (error) { respond(false, "PARSE", "Invalid JSON command"); return; }

  const char* action = request["action"] | "";
  if (strcmp(action, "SET_CELL") == 0) {
    JsonArrayConst raisedDots = request["dots"].as<JsonArrayConst>();
    if (!setCell(raisedDots)) { respond(false, "SET_CELL", "Dot positions must be integers 1 through 6"); return; }
    currentCell = request["cell_index"] | currentCell;
    respond(true, "SET_CELL", "Braille cell updated");
  } else if (strcmp(action, "CLEAR") == 0 || strcmp(action, "STOP") == 0) {
    clearCell();
    respond(true, action, "Cell lowered to safe default");
  } else if (strcmp(action, "NEXT") == 0) {
    currentCell = min((int)currentCell + 1, 19);
    clearCell();
    respond(true, "NEXT", "Advanced cell index; cell cleared for next symbol");
  } else if (strcmp(action, "PREV") == 0) {
    currentCell = currentCell == 0 ? 0 : currentCell - 1;
    clearCell();
    respond(true, "PREV", "Moved to previous cell index; cell cleared");
  } else {
    respond(false, "UNKNOWN", "Unsupported action");
  }
}

void setup() {
  Serial.begin(115200);
  inputLine.reserve(512);
  for (uint8_t i = 0; i < DOT_COUNT; i++) {
    dots[i].setPeriodHertz(50);
    dots[i].attach(SERVO_PINS[i], 500, 2400);
    if (!dots[i].attached()) {
      respond(false, "BOOT", "Servo attach failed; check pin map and power");
      while (true) delay(1000);
    }
  }
  clearCell();
  respond(true, "BOOT", "SparshAI six-dot cell ready");
}

void loop() {
  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\n') {
      inputLine.trim();
      if (inputLine.length()) handleCommand(inputLine);
      inputLine = "";
    } else if (ch != '\r') {
      if (inputLine.length() < 500) inputLine += ch;
      else { inputLine = ""; respond(false, "INPUT", "Command too long"); }
    }
  }
}
