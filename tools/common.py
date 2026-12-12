"""Funções compartilhadas: configuração, banco de dados e caminhos."""
import datetime
import json
import os
import sqlite3

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS = os.path.join(RAIZ, "dados")
FOTOS = os.path.join(DADOS, "fotos")
CICLO = os.path.join(DADOS, "ciclo")
LOGS = os.path.join(DADOS, "logs")

for pasta in (DADOS, FOTOS, CICLO, LOGS):
    os.makedirs(pasta, exist_ok=True)


def config():
    with open(os.path.join(RAIZ, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def agora():
    return datetime.datetime.now()


def ts(dt=None):
    return (dt or agora()).isoformat(timespec="seconds")


def db():
    con = sqlite3.connect(os.path.join(DADOS, "estufa.db"))
    con.row_factory = sqlite3.Row
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS leituras (
            ts TEXT, temp REAL, umid_ar REAL,
            solo_bruto REAL, solo_pct REAL, fonte TEXT
        );
        CREATE TABLE IF NOT EXISTS acoes (
            ts TEXT, acao TEXT, segundos REAL, modo TEXT,
            resultado TEXT, motivo TEXT
        );
        """
    )
    return con


def solo_pct(bruto, cfg):
    """Converte a leitura bruta do sensor capacitivo em % de umidade."""
    seco = cfg["solo_calibracao"]["seco"]
    encharcado = cfg["solo_calibracao"]["encharcado"]
    pct = (seco - bruto) / (seco - encharcado) * 100
    return round(max(0.0, min(100.0, pct)), 1)


def imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))
