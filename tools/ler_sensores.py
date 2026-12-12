"""Lê os sensores (ESP32 ou simulado), grava no banco e imprime em JSON.

Uso: python3 tools/ler_sensores.py
Rode pelo cron a cada 5 minutos para formar o histórico.
"""
import datetime
import json
import random
import sys
import urllib.request

from common import config, db, imprimir, solo_pct, ts, agora


def ler_esp32(cfg):
    url = cfg["esp32_url"].rstrip("/") + "/leituras"
    with urllib.request.urlopen(url, timeout=10) as r:
        d = json.loads(r.read().decode())
    return {
        "temp": d["temp"],
        "umid_ar": d["umid_ar"],
        "solo_bruto": d["solo_bruto"],
    }


def ler_simulado(cfg, con):
    """Simula uma planta: o solo seca com o tempo e sobe quando há rega."""
    ultima = con.execute(
        "SELECT ts, solo_pct FROM leituras ORDER BY ts DESC LIMIT 1"
    ).fetchone()
    if ultima:
        horas = (agora() - datetime.datetime.fromisoformat(ultima["ts"])).total_seconds() / 3600
        pct = ultima["solo_pct"] - 1.5 * horas
        regas = con.execute(
            "SELECT SUM(segundos) s FROM acoes WHERE acao='regar' AND resultado IN ('executado','simulado') AND ts > ?",
            (ultima["ts"],),
        ).fetchone()["s"] or 0
        pct += regas * 3
    else:
        pct = 55.0
    pct = max(5.0, min(95.0, pct + random.uniform(-1, 1)))
    seco = cfg["solo_calibracao"]["seco"]
    encharcado = cfg["solo_calibracao"]["encharcado"]
    bruto = seco - pct / 100 * (seco - encharcado)
    hora = agora().hour
    temp = 21 + 6 * max(0, 1 - abs(hora - 14) / 8) + random.uniform(-0.5, 0.5)
    return {
        "temp": round(temp, 1),
        "umid_ar": round(random.uniform(50, 70), 1),
        "solo_bruto": round(bruto),
    }


def main():
    cfg = config()
    con = db()
    fonte = cfg["fonte_sensores"]
    try:
        leitura = ler_esp32(cfg) if fonte == "esp32" else ler_simulado(cfg, con)
    except Exception as e:  # sem leitura, sem registro: o ciclo segue com o histórico
        imprimir({"erro": f"falha ao ler sensores ({fonte}): {e}"})
        sys.exit(1)
    leitura["solo_pct"] = solo_pct(leitura["solo_bruto"], cfg)
    leitura["ts"] = ts()
    leitura["fonte"] = fonte
    con.execute(
        "INSERT INTO leituras VALUES (:ts, :temp, :umid_ar, :solo_bruto, :solo_pct, :fonte)",
        leitura,
    )
    con.commit()
    imprimir(leitura)


if __name__ == "__main__":
    main()
