#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <ESP8266HTTPUpdateServer.h>
#include <ESP8266mDNS.h>
#include <EEPROM.h>
#include <time.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include "creatures.h"
#include "web_ui.h"

#define FW_VERSION "1.1.0"
#define TFT_DC 0
#define TFT_RST 2
#define TFT_BL 5
#define HOSTNAME "dicemon"
#define SETUP_AP "DiceMon-Setup"
#define TZ_INFO "EET-2EEST,M3.5.0/3,M10.5.0/4"
#define SAVE_MAGIC 0xD1CE0002
static_assert(NUM_CREATURES <= 160, "save slots");

Adafruit_ST7789 tft(-1, TFT_DC, TFT_RST);
ESP8266WebServer server(80);
ESP8266HTTPUpdateServer updater;

struct Save {
  uint32_t magic;
  int32_t lastDay;
  uint16_t rolls;
  uint8_t lastDice;
  int8_t lastCreature;
  uint8_t count;
  uint8_t brightness;
  uint8_t blInverted;
  uint8_t pad;
  uint8_t order[160];
} save;

enum Mode { M_GALLERY, M_ROLLING, M_REVEAL, M_SETUP };
Mode mode = M_GALLERY;
bool apMode = false;
unsigned long modeStart = 0, lastFrame = 0, lastStatus = 0, lastShowcase = 0, nextDieFace = 0;
int frame = 0, showIdx = 0, shownCreature = -2, dieFace = 1;

const uint16_t BG = 0x10A3, HEADER = 0x18E6, DIM = 0x9CF3, GOLD = 0xFE8C, SIL = 0x2949;
uint16_t lineBuf[128];

bool isCaught(int id) {
  for (int i = 0; i < save.count; i++) if (save.order[i] == id) return true;
  return false;
}
void writeSave() { EEPROM.put(0, save); EEPROM.commit(); }
void loadSave() {
  EEPROM.begin(sizeof(Save));
  EEPROM.get(0, save);
  if (save.magic != SAVE_MAGIC || save.count > NUM_CREATURES) {
    memset(&save, 0, sizeof(save));
    save.magic = SAVE_MAGIC; save.lastDay = -1; save.lastCreature = -1;
    save.brightness = 80; save.blInverted = 1;
    writeSave();
  }
}

bool timeOk() { return time(nullptr) > 1700000000; }
int32_t todayKey() {
  time_t now = time(nullptr); struct tm t; localtime_r(&now, &t);
  return (t.tm_year + 1900) * 1000 + t.tm_yday;
}
long secsToMidnight() {
  time_t now = time(nullptr); struct tm t; localtime_r(&now, &t);
  return 86400L - (t.tm_hour * 3600L + t.tm_min * 60L + t.tm_sec);
}
bool complete() { return save.count >= NUM_CREATURES; }
bool canRoll() { return timeOk() && !complete() && save.lastDay != todayKey(); }

void setBacklight(uint8_t pct) {
  int v = map(pct, 0, 100, 0, 255);
  analogWrite(TFT_BL, save.blInverted ? 255 - v : v);
}
uint16_t dim565(uint16_t c, int f) {
  int r = ((c >> 11) & 31) * f >> 8, g = ((c >> 5) & 63) * f >> 8, b = (c & 31) * f >> 8;
  return (r << 11) | (g << 5) | b;
}
void centerText(const String& s, int y, int size, uint16_t col, uint16_t bg) {
  tft.fillRect(0, y, 240, 8 * size, bg);
  tft.setTextSize(size); tft.setTextColor(col, bg);
  tft.setCursor((240 - (int)s.length() * 6 * size) / 2, y); tft.print(s);
}
void drawSprite(int id, int f, int x, int y, int scale, uint16_t bg, bool sil = false) {
  const uint8_t* sp = SPRITES[id][f];
  int w = 16 * scale;
  tft.startWrite(); tft.setAddrWindow(x, y, w, w);
  for (int row = 0; row < 16; row++) {
    for (int col = 0; col < 16; col++) {
      uint8_t b = pgm_read_byte(sp + row * 8 + col / 2);
      uint8_t v = (col & 1) ? (b & 15) : (b >> 4);
      uint16_t c = v ? (sil ? SIL : CREATURES[id].pal[v]) : bg;
      for (int k = 0; k < scale; k++) lineBuf[col * scale + k] = c;
    }
    for (int k = 0; k < scale; k++) tft.writePixels(lineBuf, w, true, false);
  }
  tft.endWrite();
}
uint16_t panelColor(int id) { return id < 0 ? 0x2104 : dim565(CREATURES[id].pal[2], 60); }
void drawHeader(const String& left, uint16_t col) {
  tft.fillRect(0, 0, 240, 30, HEADER);
  tft.setTextSize(2); tft.setTextColor(col, HEADER); tft.setCursor(8, 8); tft.print(left);
  String c = String(save.count) + "/" + NUM_CREATURES;
  tft.setTextColor(ST77XX_WHITE, HEADER); tft.setCursor(232 - c.length() * 12, 8); tft.print(c);
  tft.fillRect(0, 30, 240, 3, SIL);
  tft.fillRect(0, 30, 240 * save.count / NUM_CREATURES, 3, GOLD);
}
const char* tierName(int t) { return t == 2 ? "RARE" : t == 1 ? "UNCOMMON" : "COMMON"; }

void drawStatus() {
  String s; uint16_t col = DIM;
  if (apMode) { s = "Setup: join " SETUP_AP; col = GOLD; }
  else if (complete()) { s = "ALL CAUGHT! You are a champion!"; col = GOLD; }
  else if (!timeOk()) s = "Syncing clock...";
  else if (canRoll()) { s = "Roll ready! " + WiFi.localIP().toString(); col = (millis() / 700) % 2 ? GOLD : ST77XX_WHITE; }
  else {
    long r = secsToMidnight(); char b[40];
    snprintf(b, sizeof(b), "Next roll in %02ld:%02ld:%02ld", r / 3600, (r / 60) % 60, r % 60);
    s = b;
  }
  centerText(s, 226, 1, col, BG);
}

void drawCreatureScreen(int id, const String& header, uint16_t headerCol) {
  tft.fillScreen(BG);
  drawHeader(header, headerCol);
  uint16_t pc = panelColor(id);
  tft.fillRoundRect(48, 40, 144, 144, 12, pc);
  if (id >= 0) {
    drawSprite(id, frame, 56, 48, 8, pc);
    centerText(CREATURES[id].name, 190, 2, ST77XX_WHITE, BG);
    String info = "#" + String(id + 1) + " " + ELEMENT_NAMES[CREATURES[id].element] + " - " + tierName(CREATURES[id].tier);
    centerText(info, 210, 1, CREATURES[id].tier == 2 ? GOLD : DIM, BG);
  } else {
    tft.setTextSize(9); tft.setTextColor(DIM, pc); tft.setCursor(97, 80); tft.print("?");
    centerText("Roll your first dice!", 192, 1, ST77XX_WHITE, BG);
  }
  shownCreature = id;
  drawStatus();
}

void drawDie(int v, uint16_t bg) {
  const int cx = 120, cy = 112, s = 104, d = 28, r = 10;
  tft.fillRect(48, 40, 144, 144, bg);
  tft.fillRoundRect(cx - s / 2, cy - s / 2, s, s, 16, ST77XX_WHITE);
  auto pip = [&](int dx, int dy) { tft.fillCircle(cx + dx * d, cy + dy * d, r, 0x2104); };
  if (v % 2) pip(0, 0);
  if (v >= 2) { pip(-1, -1); pip(1, 1); }
  if (v >= 4) { pip(1, -1); pip(-1, 1); }
  if (v == 6) { pip(-1, 0); pip(1, 0); }
}

void drawSetupScreen() {
  tft.fillScreen(BG);
  drawHeader("DiceMon", GOLD);
  centerText("Wi-Fi setup", 60, 2, ST77XX_WHITE, BG);
  centerText("1. On your phone, join", 100, 1, DIM, BG);
  centerText(SETUP_AP, 116, 2, GOLD, BG);
  centerText("2. Open in the browser:", 150, 1, DIM, BG);
  centerText("192.168.4.1", 166, 2, GOLD, BG);
  drawStatus();
}

int pickCreature(int tier) {
  int pool[NUM_CREATURES], n = 0;
  for (int i = 0; i < NUM_CREATURES; i++) if (CREATURES[i].tier == tier && !isCaught(i)) pool[n++] = i;
  if (n == 0)
    for (int i = 0; i < NUM_CREATURES; i++) if (!isCaught(i)) pool[n++] = i;
  return n ? pool[ESP.random() % n] : -1;
}

void startRoll() {
  int dice = 1 + ESP.random() % 6;
  int tier = dice == 6 ? 2 : dice >= 4 ? 1 : 0;
  int id = pickCreature(tier);
  save.lastDice = dice; save.lastCreature = id; save.lastDay = todayKey(); save.rolls++;
  if (id >= 0) save.order[save.count++] = id;
  writeSave();
  mode = M_ROLLING; modeStart = millis(); nextDieFace = 0;
  tft.fillScreen(BG);
  drawHeader("Rolling...", GOLD);
  centerText("", 190, 2, ST77XX_WHITE, BG);
  drawStatus();
}

void sendJson(const String& s) { server.send(200, "application/json", s); }

void handleState() {
  String j = "{\"order\":[";
  for (int i = 0; i < save.count; i++) { if (i) j += ","; j += save.order[i]; }
  j += "],\"rolls\":" + String(save.rolls) + ",\"canRoll\":" + (canRoll() ? "true" : "false");
  j += ",\"timeOk\":" + String(timeOk() ? "true" : "false") + ",\"next\":" + String(timeOk() ? secsToMidnight() : 0);
  j += ",\"last\":" + String(save.lastCreature) + ",\"dice\":" + String(save.lastDice);
  j += ",\"bri\":" + String(save.brightness) + ",\"ip\":\"" + WiFi.localIP().toString() + "\",\"ver\":\"" FW_VERSION "\"}";
  sendJson(j);
}

void handleRoll() {
  if (server.method() != HTTP_POST) { server.send(405, "text/plain", "POST only"); return; }
  if (!timeOk()) { sendJson("{\"ok\":false,\"reason\":\"Clock not synced yet, try again in a minute.\"}"); return; }
  if (complete()) { sendJson("{\"ok\":false,\"reason\":\"You already caught them all!\"}"); return; }
  if (!canRoll()) { sendJson("{\"ok\":false,\"reason\":\"Already rolled today. Come back tomorrow!\"}"); return; }
  startRoll();
  sendJson("{\"ok\":true,\"dice\":" + String(save.lastDice) + ",\"creature\":" + String(save.lastCreature) + "}");
}

void handleSet() {
  if (server.hasArg("bri")) save.brightness = constrain(server.arg("bri").toInt(), 5, 100);
  if (server.hasArg("flip")) save.blInverted ^= 1;
  writeSave(); setBacklight(save.brightness);
  sendJson("{\"ok\":true}");
}

void handleReset() {
  if (server.method() != HTTP_POST || server.arg("confirm") != "yes") { server.send(400, "text/plain", "confirm=yes required"); return; }
  uint8_t b = save.brightness, inv = save.blInverted;
  memset(&save, 0, sizeof(save));
  save.magic = SAVE_MAGIC; save.lastDay = -1; save.lastCreature = -1; save.brightness = b; save.blInverted = inv;
  writeSave();
  mode = M_GALLERY; drawCreatureScreen(-1, "DiceMon", GOLD);
  sendJson("{\"ok\":true}");
}

void handleWifiSave() {
  String s = server.arg("s"), p = server.arg("p");
  if (!s.length()) { server.send(400, "text/plain", "SSID required"); return; }
  server.send(200, "text/html", "<meta name=viewport content='width=device-width'><body style='font:16px sans-serif;padding:20px'>Saved. DiceMon is rebooting and joining <b>" + s + "</b>. Reconnect your phone to your normal Wi-Fi.</body>");
  delay(500);
  WiFi.persistent(true);
  WiFi.begin(s.c_str(), p.c_str());
  delay(1500);
  ESP.restart();
}

void setupWeb() {
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html", apMode ? WIFI_HTML : INDEX_HTML); });
  server.on("/data.js", HTTP_GET, [] {
    server.sendHeader("Cache-Control", "max-age=86400");
    server.send_P(200, "application/javascript", WEB_DATA_JS);
  });
  server.on("/api/state", HTTP_GET, handleState);
  server.on("/api/roll", handleRoll);
  server.on("/api/set", HTTP_POST, handleSet);
  server.on("/api/reset", handleReset);
  server.on("/wifi", HTTP_GET, [] { server.send_P(200, "text/html", WIFI_HTML); });
  server.on("/wifi", HTTP_POST, handleWifiSave);
  server.onNotFound([] {
    if (apMode) { server.sendHeader("Location", "http://192.168.4.1/"); server.send(302); }
    else server.send(404, "text/plain", "Not found");
  });
  updater.setup(&server);
  server.begin();
}

void setup() {
  loadSave();
  analogWriteRange(255);
  pinMode(TFT_BL, OUTPUT);
  tft.init(240, 240, SPI_MODE3);
  tft.setSPISpeed(40000000);
  tft.setRotation(2);
  tft.fillScreen(BG);
  setBacklight(save.brightness);
  drawHeader("DiceMon", GOLD);
  centerText("Connecting to Wi-Fi...", 116, 1, DIM, BG);

  WiFi.mode(WIFI_STA);
  WiFi.hostname(HOSTNAME);
  WiFi.begin();
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) delay(200);

  if (WiFi.status() != WL_CONNECTED) {
    apMode = true;
    WiFi.mode(WIFI_AP);
    WiFi.softAP(SETUP_AP);
    mode = M_SETUP;
    drawSetupScreen();
  } else {
    configTime(TZ_INFO, "pool.ntp.org", "time.google.com");
    MDNS.begin(HOSTNAME);
    MDNS.addService("http", "tcp", 80);
    drawCreatureScreen(save.count ? save.order[save.count - 1] : -1, "DiceMon", GOLD);
  }
  setupWeb();
  modeStart = millis();
}

void loop() {
  server.handleClient();
  if (!apMode) MDNS.update();
  unsigned long now = millis();

  if (mode == M_SETUP) {
    if (now - lastStatus > 1000) { lastStatus = now; }
    if (now - modeStart > 300000UL && WiFi.softAPgetStationNum() == 0) ESP.restart();
    return;
  }

  if (mode == M_ROLLING) {
    unsigned long el = now - modeStart;
    if (el < 1800) {
      if (now >= nextDieFace) {
        int f; do { f = 1 + ESP.random() % 6; } while (f == dieFace);
        dieFace = f; drawDie(dieFace, BG);
        nextDieFace = now + 70 + el / 8;
      }
    } else if (dieFace != save.lastDice || nextDieFace != 0) {
      dieFace = save.lastDice; drawDie(dieFace, BG); nextDieFace = 0;
      int tier = save.lastDice == 6 ? 2 : save.lastDice >= 4 ? 1 : 0;
      centerText("You rolled a " + String(save.lastDice) + "!", 190, 2, ST77XX_WHITE, BG);
      centerText(String(tierName(tier)) + " POOL", 210, 1, tier == 2 ? GOLD : DIM, BG);
    }
    if (el > 2800) {
      mode = M_REVEAL; modeStart = now; frame = 0;
      drawCreatureScreen(save.lastCreature, "NEW CATCH!", GOLD);
    }
    return;
  }

  if (shownCreature >= 0 && now - lastFrame > 450) {
    lastFrame = now; frame ^= 1;
    drawSprite(shownCreature, frame, 56, 48, 8, panelColor(shownCreature));
  }
  if (now - lastStatus > 1000) { lastStatus = now; drawStatus(); }

  if (mode == M_REVEAL) {
    if (now - modeStart > 10000) { mode = M_GALLERY; lastShowcase = now; showIdx = save.count - 1;
      drawCreatureScreen(save.lastCreature, "DiceMon", GOLD); }
    return;
  }

  if (save.count > 1 && now - lastShowcase > 8000) {
    lastShowcase = now;
    showIdx = (showIdx - 1 + save.count) % save.count;
    drawCreatureScreen(save.order[showIdx], "DiceMon", GOLD);
  }
}
