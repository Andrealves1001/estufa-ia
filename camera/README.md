# Protótipo de visão computacional

Checkpoint de 15/12/2026. Consulte o [registro experimental](../docs/edge-ai-checkpoint-01.md).

## Proveniência

O app.py foi reconstruído a partir da saída de cat e das duas alterações sed confirmadas no terminal. O detector.py foi reconstruído a partir do código fornecido durante a sessão e do ajuste de confiança para 0,3. A equivalência byte a byte com os arquivos do Raspberry ainda não foi verificada. Não foram feitas otimizações nem correções de classificação neste snapshot.

## Reprodução

No Raspberry Pi com webcam USB compatível com V4L2, a partir da pasta camera:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install flask opencv-python-headless
mkdir -p models
wget -O models/mobilenet.onnx https://huggingface.co/opencv/opencv_contribution/resolve/1665027bde1413f4733f53719d95925e1ce212ac/ssd_mobilenet_v1_coco_2017_11_17/ssd_mobilenet_v1_coco_2017_11_17_2026jul.onnx
python -u app.py
```

A versão de OpenCV observada no experimento é 5.1.0; as versões exatas das dependências instaladas ainda precisam ser coletadas com pip freeze. Os comandos acima não são uma reprodução com versões travadas.

Abra a porta 5000 do Raspberry no navegador da rede local. Não exponha esse servidor de desenvolvimento à internet. O streaming executa a inferência em cada frame, com latência elevada; o dicionário de classes é parcial e existem falsos positivos. Use apenas uma aba de streaming, pois o detector compartilhado ainda não tem proteção para inferências simultâneas.

As capturas, pesos do modelo e ambiente virtual não são versionados. Captura automática, integração ao maestro e análise de saúde vegetal não fazem parte da implementação validada.
