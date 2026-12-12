"""Tira uma foto com a webcam USB (via fswebcam).

Uso: python3 tools/foto.py [--se-preciso]
--se-preciso: só fotografa se a última foto tiver mais que visao_intervalo_horas.
Instale no Pi: sudo apt install fswebcam
"""
import datetime
import glob
import os
import shutil
import subprocess
import sys

from common import FOTOS, agora, config, imprimir


def ultima_foto():
    fotos = sorted(glob.glob(os.path.join(FOTOS, "*.jpg")))
    return fotos[-1] if fotos else None


def main():
    cfg = config()
    ultima = ultima_foto()
    if "--se-preciso" in sys.argv and ultima:
        idade = agora() - datetime.datetime.fromtimestamp(os.path.getmtime(ultima))
        if idade < datetime.timedelta(hours=cfg["visao_intervalo_horas"]):
            imprimir({"foto": None, "motivo": "última foto ainda é recente", "ultima": ultima})
            return
    if not shutil.which("fswebcam"):
        imprimir({"foto": None, "motivo": "fswebcam não instalado (sudo apt install fswebcam)"})
        return
    caminho = os.path.join(FOTOS, agora().strftime("%Y%m%d-%H%M") + ".jpg")
    r = subprocess.run(
        ["fswebcam", "-q", "-r", "1280x720", "--no-banner", "-S", "10", caminho],
        capture_output=True, text=True,
    )
    if r.returncode != 0 or not os.path.exists(caminho):
        imprimir({"foto": None, "motivo": f"falha na webcam: {r.stderr.strip()}"})
        return
    imprimir({"foto": caminho})


if __name__ == "__main__":
    main()
