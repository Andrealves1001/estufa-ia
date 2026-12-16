# Checkpoint 01: visão computacional local

Data: 15/12/2026  
Status: prova de conceito funcional de Edge AI.

## Objetivo e escopo

Validar captura de imagens, streaming e detecção local de objetos em Raspberry Pi 4. Este experimento é independente do ciclo de agentes da estufa descrito no README principal. A integração com o maestro e a avaliação de saúde vegetal ainda não foram realizadas.

## Ambiente experimental

| Componente | Configuração |
| --- | --- |
| Hardware | Raspberry Pi 4, 8 GB RAM |
| Sistema | Ubuntu 26.10 Desktop, aarch64, kernel 7.3.0-1003-raspi |
| Armazenamento | microSD 64 GB, 48 GB livres na medição inicial |
| Webcam | XWF-1080P, Sunplus SPCA2281 (USB 1bcf:2281) |
| Captura | V4L2, /dev/video0, MJPEG |
| Software | Python em venv, Flask, OpenCV 5.1.0, FFmpeg |
| Modelo | MobileNet SSD COCO, ONNX |

O Ubuntu Desktop é a configuração experimental validada nesta sessão, não uma substituição da recomendação de sistema do README principal.

## Marcos concluídos

- Inicialização com vídeo após adicionar `video=HDMI-A-1:1280x720@60D` à linha de parâmetros do kernel. A causa raiz da falha HDMI não foi isolada.
- Acesso remoto SSH e reconhecimento da webcam.
- Captura estática de 1920 × 1080; modo MJPEG de 30 FPS anunciado pelo dispositivo.
- Streaming HTTP MJPEG no Flask, com resolução solicitada de 1280 × 720 e 15 FPS.
- Captura manual com armazenamento local e nome de arquivo com timestamp.
- Migração de Caffe para ONNX devido à ausência de `readNetFromCaffe` no OpenCV instalado.
- Inferência local em imagem estática e no vídeo ao vivo.
- Benchmark de inferência com diferentes quantidades de threads.

## Arquitetura do protótipo

```text
Webcam USB
  -> OpenCV / V4L2
      -> MobileNet SSD (ONNX)
          -> detecções e retângulos
              -> Flask / MJPEG
                  -> navegador na rede local
      -> captura manual / JPEG
```

Arquivos existentes no ambiente de desenvolvimento local:

- `app.py`: captura, streaming, armazenamento manual.
- `detector.py`: pré-processamento, inferência e desenho das detecções.
- `models/mobilenet.onnx`: pesos do modelo.
- `captures/`: imagens locais.

Rotas: `/`, `/video`, `/capture`. O servidor de desenvolvimento roda na porta 5000. Não possui autenticação; não expor à internet.

## Modelo

Origem: [OpenCV Contribution, MobileNet SSD COCO](https://huggingface.co/opencv/opencv_contribution/tree/1665027bde1413f4733f53719d95925e1ce212ac/ssd_mobilenet_v1_coco_2017_11_17).

Arquivo: `ssd_mobilenet_v1_coco_2017_11_17_2026jul.onnx`. Entrada utilizada: RGB, 300 × 300 pixels. Limiar de confiança reduzido de 0,5 para 0,3 para diagnóstico.

A detecção está funcional, mas foram observadas classificações incorretas e sobreposição de caixas. Em particular, a classe gato foi confundida com cachorro, inclusive com confiança elevada. O modelo não foi treinado para diagnosticar saúde vegetal.

## Benchmark

Mesma imagem estática, cinco execuções medidas por configuração após aquecimento. O tempo inclui a função de detecção, não exclusivamente a chamada de inferência.

| Threads OpenCV | Tempo médio | Inferências/s | Redução de latência |
| ---: | ---: | ---: | ---: |
| 1 | 2576,65 ms | 0,39 | Referência |
| 2 | 2419,81 ms | 0,41 | 6,1% |
| 4 | 2362,88 ms | 0,42 | 8,3% |

Durante o streaming foi observado um núcleo em 100%, 2,05 GiB de RAM total utilizada, 219 MiB de memória residente da aplicação e swap não utilizado. São observações pontuais, não um perfil completo.

## Pendências

- Versionar os arquivos reais do protótipo local e registrar dependências exatas.
- Separar captura, streaming e inferência para evitar bloqueio de vídeo.
- Avaliar qualidade das detecções e falsos positivos.
- Testar outros motores de inferência, se necessário; ONNX Runtime ainda não foi validado.
- Validar captura automática, que não consta no último app.py apresentado.
- Integrar ao fluxo da estufa e ao agente de visão, em etapa posterior.

## Registro e privacidade

Checkpoint reconstruído a partir dos logs e comandos do experimento. Não inclui imagens pessoais, IPs locais, credenciais, pesos de modelo ou código não inspecionado diretamente no Raspberry. O código da estufa existente não foi alterado.
