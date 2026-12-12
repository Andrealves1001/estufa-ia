# estufa-ia

Estufa controlada por um maestro (Claude Code) e quatro subagentes em `.claude/agents/`.

- Código Python só com a biblioteca padrão (roda no Raspberry Pi sem instalar pacotes).
- `tools/acionar.py` é a única saída para os atuadores. Não crie outros caminhos que acionem relés.
- As travas (`config.json` → `travas`, `tools/acionar.py` e `firmware/esp32/src/main.cpp`) só mudam com pedido explícito do André.
- `dados/` é local e fica fora do git. Credenciais de Wi-Fi ficam em `firmware/esp32/include/secrets.h`, também fora do git; o repositório é público.
- Quando rodando como maestro de um ciclo, siga `maestro/PROMPT.md` e não edite arquivos.
