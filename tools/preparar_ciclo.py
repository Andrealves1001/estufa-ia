"""Prepara os arquivos que cada especialista vai ler neste ciclo.

Escreve em dados/ciclo/: solo.json, clima.json, luz.json, visao.json.
Os especialistas só têm permissão de LER arquivos; quem junta os dados é este script.
"""
import datetime
import glob
import json
import os

from common import CICLO, FOTOS, agora, config, db, imprimir, ts


def por_hora(linhas, campos):
    """Mantém uma leitura por hora para o histórico não ficar enorme."""
    vistos, saida = set(), []
    for l in linhas:
        chave = l["ts"][:13]
        if chave not in vistos:
            vistos.add(chave)
            saida.append({"ts": l["ts"], **{c: l[c] for c in campos}})
    return saida


def salvar(nome, dados):
    with open(os.path.join(CICLO, nome), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def estado_atual(acoes, ligar, desligar):
    for a in reversed(acoes):
        if a["acao"] in (ligar, desligar) and a["resultado"] in ("executado", "simulado"):
            return "ligado" if a["acao"] == ligar else "desligado"
    return "desconhecido"


def main():
    cfg = config()
    con = db()
    desde = ts(agora() - datetime.timedelta(hours=24))
    leituras = [dict(r) for r in con.execute(
        "SELECT * FROM leituras WHERE ts > ? ORDER BY ts DESC", (desde,))]
    acoes = [dict(r) for r in con.execute(
        "SELECT * FROM acoes WHERE ts > ? ORDER BY ts", (desde,))]
    atual = leituras[0] if leituras else None
    travas = cfg["travas"]

    salvar("solo.json", {
        "agora": ts(),
        "solo_pct_atual": atual and atual["solo_pct"],
        "historico_24h_por_hora": por_hora(leituras, ["solo_pct"]),
        "regas_24h": [a for a in acoes if a["acao"] == "regar"],
        "travas": {k: travas[k] for k in (
            "rega_max_segundos", "regas_max_dia",
            "intervalo_min_regas_horas", "solo_pct_max_para_regar")},
    })
    salvar("clima.json", {
        "agora": ts(),
        "temp_atual": atual and atual["temp"],
        "umid_ar_atual": atual and atual["umid_ar"],
        "historico_24h_por_hora": por_hora(leituras, ["temp", "umid_ar"]),
        "ventilador": estado_atual(acoes, "ventilador_ligar", "ventilador_desligar"),
        "temp_max_ventilador": travas["temp_max_ventilador"],
    })
    salvar("luz.json", {
        "agora": ts(),
        "luz": estado_atual(acoes, "luz_ligar", "luz_desligar"),
        "fotoperiodo": {"inicio": travas["luz_inicio"], "fim": travas["luz_fim"]},
    })
    fotos = sorted(glob.glob(os.path.join(FOTOS, "*.jpg")))
    salvar("visao.json", {
        "agora": ts(),
        "foto_atual": fotos[-1] if fotos else None,
        "foto_anterior": fotos[-2] if len(fotos) > 1 else None,
    })
    imprimir({"ok": True, "leituras_24h": len(leituras), "acoes_24h": len(acoes)})


if __name__ == "__main__":
    main()
