"""Única porta de saída para os atuadores. As travas ficam AQUI, fora do alcance da IA.

Uso:
  python3 tools/acionar.py regar --segundos 6 --motivo "solo em 28% e caindo"
  python3 tools/acionar.py luz_ligar --motivo "início do fotoperíodo"
  python3 tools/acionar.py nada --motivo "tudo dentro do esperado"

Toda chamada, inclusive "nada", fica registrada com o motivo.
Em modo "simulacao" (config.json) nada é enviado ao ESP32.
"""
import argparse
import datetime
import urllib.parse
import urllib.request

from common import agora, config, db, imprimir, ts

ACOES = {
    "regar": ("bomba", "on"),
    "luz_ligar": ("luz", "on"),
    "luz_desligar": ("luz", "off"),
    "ventilador_ligar": ("ventilador", "on"),
    "ventilador_desligar": ("ventilador", "off"),
    "nada": (None, None),
}


def checar_rega(segundos, cfg, con):
    """Devolve o motivo da recusa, ou None se a rega pode acontecer."""
    t = cfg["travas"]
    if segundos <= 0:
        return "informe --segundos maior que zero"
    if segundos > t["rega_max_segundos"]:
        return f"rega acima do máximo de {t['rega_max_segundos']} s"
    validas = "acao='regar' AND resultado IN ('executado','simulado')"
    hoje = agora().strftime("%Y-%m-%d")
    n_hoje = con.execute(
        f"SELECT COUNT(*) n FROM acoes WHERE {validas} AND ts >= ?", (hoje,)
    ).fetchone()["n"]
    if n_hoje >= t["regas_max_dia"]:
        return f"limite de {t['regas_max_dia']} regas por dia atingido"
    ultima = con.execute(
        f"SELECT ts FROM acoes WHERE {validas} ORDER BY ts DESC LIMIT 1"
    ).fetchone()
    if ultima:
        horas = (agora() - datetime.datetime.fromisoformat(ultima["ts"])).total_seconds() / 3600
        if horas < t["intervalo_min_regas_horas"]:
            return f"última rega há {horas:.1f} h; mínimo é {t['intervalo_min_regas_horas']} h"
    solo = con.execute(
        "SELECT solo_pct FROM leituras ORDER BY ts DESC LIMIT 1"
    ).fetchone()
    if solo and solo["solo_pct"] > t["solo_pct_max_para_regar"]:
        return f"solo em {solo['solo_pct']}%, acima de {t['solo_pct_max_para_regar']}%"
    return None


def enviar_esp32(rele, estado, segundos, cfg):
    params = {"rele": rele, "estado": estado}
    if segundos:
        params["segundos"] = segundos
    url = cfg["esp32_url"].rstrip("/") + "/acao?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("acao", choices=ACOES)
    p.add_argument("--segundos", type=float, default=0)
    p.add_argument("--motivo", required=True)
    a = p.parse_args()

    cfg = config()
    con = db()
    modo = cfg["modo"]
    recusa = checar_rega(a.segundos, cfg, con) if a.acao == "regar" else None

    if a.acao == "nada":
        resultado = "registrado"
    elif recusa:
        resultado = "recusado"
    elif modo != "real":
        resultado = "simulado"
    else:
        rele, estado = ACOES[a.acao]
        try:
            enviar_esp32(rele, estado, a.segundos if a.acao == "regar" else 0, cfg)
            resultado = "executado"
        except Exception as e:
            resultado = "erro"
            recusa = f"falha ao falar com o ESP32: {e}"

    motivo = a.motivo + (f" | trava: {recusa}" if recusa else "")
    con.execute(
        "INSERT INTO acoes VALUES (?, ?, ?, ?, ?, ?)",
        (ts(), a.acao, a.segundos, modo, resultado, motivo),
    )
    con.commit()
    imprimir({"acao": a.acao, "resultado": resultado, "modo": modo, "detalhe": recusa})


if __name__ == "__main__":
    main()
