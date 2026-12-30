# estufa-ia

Uma estufa em que o Claude cuida de um tomateiro: um **maestro** coordena quatro **agentes especialistas** (solo, clima, luz e visão), decide o que fazer e aciona os relés por um único script com travas de segurança.

Inspirado no experimento de Martin DeVido, em que o Claude manteve um tomateiro vivo por conta própria até dar frutos.

Faz parte do hub **NETGROWER**: https://www.netgrower.com.br

## Como funciona

```
ESP32 (AHT10 + solo + relés)  <-- rede local -->  Raspberry Pi 4 (webcam + Claude Code)
                                                     |
                                     a cada hora: scripts/ciclo.sh
                                     1. ler_sensores.py   -> grava leitura
                                     2. foto.py           -> foto a cada 4 h
                                     3. preparar_ciclo.py -> dados/ciclo/*.json
                                     4. maestro (Claude Code)
                                          |- subagentes solo, clima, luz, visao (só leem)
                                          '- tools/acionar.py (única saída, com travas)
```

- **Especialistas** (`.claude/agents/`) só têm permissão de ler arquivos.
- **Maestro** (`maestro/PROMPT.md`) junta os resumos e é o único que pode rodar `tools/acionar.py`.
- **Travas** ficam no código (`tools/acionar.py` e no firmware do ESP32), fora do alcance da IA.
- Toda decisão, inclusive "nada", fica gravada com o motivo em `dados/estufa.db`.

## Preparar o Raspberry Pi (do zero)

Sistema recomendado: **Raspberry Pi OS Lite (64-bit)**, sem interface gráfica, para sobrar memória para o Claude Code. Se preferir Ubuntu, use o Ubuntu Server 24.04 LTS (64-bit), nunca a versão Desktop.

1. No notebook, instale o **Raspberry Pi Imager** (raspberrypi.com/software).
2. Escolha **Raspberry Pi 4 → Raspberry Pi OS (other) → Raspberry Pi OS Lite (64-bit)** e o cartão SD.
3. Na **Personalização**, preencha:
   - **Hostname:** `estufa`
   - **Localização:** fuso `America/Sao_Paulo`, teclado `br`
   - **Usuário:** por exemplo `pi`, com uma senha forte
   - **Wi-Fi:** nome da rede, senha e país `BR`
   - **Acesso remoto:** ative o **SSH** (com senha)
   - **Raspberry Pi Connect:** opcional, pode deixar desligado
4. Grave e espere a verificação terminar. Coloque o cartão no Pi, ligue e aguarde uns 2 minutos.
5. Do notebook, entre por SSH (se `estufa.local` não responder, use o IP que aparece no roteador):

   ```bash
   ssh pi@estufa.local
   ```

6. Atualize e instale o básico:

   ```bash
   sudo apt update && sudo apt full-upgrade -y
   sudo apt install -y git fswebcam sqlite3
   free -h   # confira a RAM: 4 GB ou mais é o ideal
   ```

## Começar em modo simulado (sem hardware)

O `config.json` vem com `"modo": "simulacao"` e `"fonte_sensores": "simulado"`: os sensores são simulados e nenhum relé é acionado. Dá para testar o ciclo inteiro hoje.

No Raspberry Pi (Raspberry Pi OS 64-bit):

```bash
git clone https://github.com/Andrealves1001/estufa-ia.git
cd estufa-ia
chmod +x scripts/ciclo.sh

# Claude Code (uma vez): instale e faça login com a sua conta Pro
curl -fsSL https://claude.ai/install.sh | bash
claude          # siga o link de login e depois saia com /exit

# Teste as peças
python3 tools/ler_sensores.py
python3 tools/preparar_ciclo.py
python3 tools/acionar.py nada --motivo "teste manual"

# Um ciclo completo com o maestro
./scripts/ciclo.sh
tail -n 40 dados/logs/ciclos.log
```

Depois, agende com `crontab -e` usando `scripts/crontab.exemplo`.

## Ver as decisões

```bash
sqlite3 dados/estufa.db "SELECT ts, acao, resultado, motivo FROM acoes ORDER BY ts DESC LIMIT 10;"
```

## Ligar o hardware

1. **ESP32:** abra `firmware/esp32` no PlatformIO, copie `include/secrets.exemplo.h` para `include/secrets.h` com o seu Wi-Fi e grave. O IP aparece no monitor serial.
2. **Ligações padrão:** AHT10 no I2C (SDA 21, SCL 22); sensor de solo no GPIO 34; relés da bomba, luz e ventilador nos GPIO 26, 27 e 25. Ajuste no topo do `main.cpp` se precisar.
3. **Calibrar o solo:** leia `solo_bruto` com o sensor no substrato seco e depois encharcado, e coloque os valores em `solo_calibracao` no `config.json`.
4. **Webcam:** `sudo apt install fswebcam` no Pi.
5. No `config.json`, troque `fonte_sensores` para `"esp32"` e ajuste `esp32_url`.
6. Rode alguns dias em `"simulacao"` lendo o log. Só então mude `modo` para `"real"`, e libere a rega por último.

**Segurança elétrica:** bomba e ventilador de baixa tensão podem ir nos relés comuns. Luz ou aquecedor em 127/220 V pedem relé próprio para essa tensão ou tomada inteligente, com fiação isolada.

## Custos

Com o Claude Code logado numa assinatura Pro ou Max, não há custo extra: o uso sai da cota do plano (a mesma do app). O `ciclo.sh` remove `ANTHROPIC_API_KEY` do ambiente para não cair na cobrança da API por engano. Para economizar cota: especialistas em Haiku, ciclo de hora em hora e visão a cada 4 h.
