# Colaboração entre ChatGPT e Claude Code

Proposta de fluxo compartilhado para desenvolvimento da estufa-ia.

## Papéis

André é o responsável pelas decisões do projeto. ChatGPT e Claude Code podem colaborar na engenharia, revisão, documentação e testes, sem exclusividade de componentes. O Claude Code também tem um papel distinto em execução: o maestro e os especialistas definidos em .claude/agents/. O ciclo operacional não é uma sessão de desenvolvimento.

## Fonte de verdade e transferência de contexto

1. Antes de editar, consultar a branch atual, os commits recentes, as issues e o README.
2. Ler CLAUDE.md e respeitar as restrições existentes. Este documento não substitui as regras do maestro.
3. Trabalhar em branches identificáveis, evitando alterações simultâneas no mesmo arquivo. Não sobrescrever trabalho de outro agente.
4. Registrar mudanças em commits pequenos, com testes realizados, limitações e pendências. Usar pull requests para revisão cruzada e integração à main.
5. Ao entregar trabalho, indicar branch, commit, arquivos modificados, evidências de teste e próximo passo. Não declarar testes que não foram executados.
6. O GitHub é a referência comum de código e documentação. O Notion pode complementar a gestão quando estiver conectado.

Não existe comunicação direta entre sessões de ChatGPT e Claude Code por este protocolo. A troca de contexto ocorre por arquivos, commits, issues e pull requests.

## Restrições existentes

- tools/acionar.py continua sendo a única saída para os atuadores.
- Não alterar travas em config.json, tools/acionar.py ou firmware/esp32/src/main.cpp sem pedido explícito de André.
- O maestro, durante um ciclo automático, deve seguir maestro/PROMPT.md e não editar arquivos.
- Preservar a biblioteca padrão no código operacional existente. O protótipo camera/ tem dependências experimentais próprias, isoladas do fluxo principal.
- O repositório é público. Não versionar credenciais, dados locais, fotografias pessoais ou pesos de modelos.

## Ponto de partida

O checkpoint da câmera está na branch docs/edge-ai-checkpoint-01: [registro experimental](edge-ai-checkpoint-01.md) e [protótipo](../camera/README.md). A integração com o maestro não foi validada. O próximo trabalho deve começar pela revisão desse snapshot, sem assumir equivalência integral com os arquivos locais do Raspberry.

Este fluxo é uma proposta de coordenação, ainda não revisada pelo Claude Code nem incorporada à main.
