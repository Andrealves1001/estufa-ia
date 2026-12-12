// ESP32 da estufa: lê AHT10 + sensor de solo, aciona relés e tem travas próprias.
//
// HTTP (rede local):
//   GET  /leituras                         -> {"temp":..,"umid_ar":..,"solo_bruto":..}
//   POST /acao?rele=bomba&estado=on&segundos=6
//   POST /acao?rele=luz|ventilador&estado=on|off
//
// Travas no próprio ESP32 (valem mesmo se o Pi errar ou cair):
//   - bomba no máximo BOMBA_MAX_S segundos por comando, e desliga sozinha;
//   - sem contato do Pi por SEM_PI_MS: luz segue o fotoperíodo e o ventilador liga com calor.

#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Wire.h>
#include <Adafruit_AHTX0.h>
#include <time.h>
#include "secrets.h"

// ---------- Pinos (ajuste à sua montagem) ----------
const int PINO_SOLO = 34;        // entrada analógica (ADC1)
const int PINO_BOMBA = 26;
const int PINO_LUZ = 27;
const int PINO_VENT = 25;
const bool RELE_ATIVO_BAIXO = true;  // muitos módulos de relé ligam com LOW

// ---------- Travas locais ----------
const unsigned long BOMBA_MAX_S = 10;
const unsigned long SEM_PI_MS = 3UL * 60 * 60 * 1000;  // 3 horas
const int LUZ_INICIO_H = 6, LUZ_FIM_H = 22;
const float TEMP_MAX_VENT = 30.0;

Adafruit_AHTX0 aht;
WebServer server(80);

unsigned long bombaDesligaEm = 0;
unsigned long ultimoContatoPi = 0;
bool ahtOk = false;

void rele(int pino, bool ligado) {
  digitalWrite(pino, (ligado ^ RELE_ATIVO_BAIXO) ? HIGH : LOW);
}

int lerSolo() {
  long soma = 0;
  for (int i = 0; i < 10; i++) { soma += analogRead(PINO_SOLO); delay(5); }
  return soma / 10;
}

bool lerAht(float &temp, float &umid) {
  if (!ahtOk) return false;
  sensors_event_t h, t;
  if (!aht.getEvent(&h, &t)) return false;
  temp = t.temperature;
  umid = h.relative_humidity;
  return true;
}

void handleLeituras() {
  ultimoContatoPi = millis();
  float temp = NAN, umid = NAN;
  lerAht(temp, umid);
  String json = "{\"temp\":" + String(temp, 1) +
                ",\"umid_ar\":" + String(umid, 1) +
                ",\"solo_bruto\":" + String(lerSolo()) + "}";
  server.send(200, "application/json", json);
}

void handleAcao() {
  ultimoContatoPi = millis();
  String r = server.arg("rele"), e = server.arg("estado");
  bool on = (e == "on");
  if (r == "bomba") {
    unsigned long s = server.arg("segundos").toInt();
    if (!on || s == 0) { rele(PINO_BOMBA, false); bombaDesligaEm = 0; }
    else {
      if (s > BOMBA_MAX_S) s = BOMBA_MAX_S;  // trava local
      rele(PINO_BOMBA, true);
      bombaDesligaEm = millis() + s * 1000;
    }
  } else if (r == "luz") {
    rele(PINO_LUZ, on);
  } else if (r == "ventilador") {
    rele(PINO_VENT, on);
  } else {
    server.send(400, "application/json", "{\"erro\":\"rele invalido\"}");
    return;
  }
  server.send(200, "application/json", "{\"ok\":true}");
}

void modoSemPi() {
  // Fotoperíodo pela hora da internet (NTP). Sem hora válida, não mexe na luz.
  struct tm agora;
  if (getLocalTime(&agora, 100)) {
    bool deveLigar = agora.tm_hour >= LUZ_INICIO_H && agora.tm_hour < LUZ_FIM_H;
    rele(PINO_LUZ, deveLigar);
  }
  float temp, umid;
  if (lerAht(temp, umid)) rele(PINO_VENT, temp > TEMP_MAX_VENT);
}

void setup() {
  Serial.begin(115200);
  for (int p : {PINO_BOMBA, PINO_LUZ, PINO_VENT}) { pinMode(p, OUTPUT); rele(p, false); }

  Wire.begin(21, 22);
  ahtOk = aht.begin();
  Serial.println(ahtOk ? "AHT10 ok" : "AHT10 nao encontrado");

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.print("\nIP: ");
  Serial.println(WiFi.localIP());  // coloque este IP em config.json (esp32_url)

  configTime(-3 * 3600, 0, "pool.ntp.org");  // horário de Brasília

  server.on("/leituras", HTTP_GET, handleLeituras);
  server.on("/acao", HTTP_POST, handleAcao);
  server.begin();
  ultimoContatoPi = millis();
}

void loop() {
  server.handleClient();
  if (bombaDesligaEm && (long)(millis() - bombaDesligaEm) >= 0) {
    rele(PINO_BOMBA, false);
    bombaDesligaEm = 0;
  }
  static unsigned long ultimaChecagem = 0;
  if (millis() - ultimoContatoPi > SEM_PI_MS && millis() - ultimaChecagem > 60000) {
    ultimaChecagem = millis();
    modoSemPi();
  }
}
