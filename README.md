# Robô de entrada de notas

Automação em Python que lê notas em XML, lança cada uma em um sistema web e **só segue depois de confirmar a gravação**.

![O robô consulta o sistema, preenche a nota, grava e confirma](docs/demonstracao.gif)

**Python · Playwright · SQLite · testes de ponta a ponta**

## O que ele resolve

Lançar notas à mão consome tempo e abre espaço para erro de digitação. Um robô simples resolve a digitação, mas cria outro risco: lançar a mesma nota duas vezes. Este foi projetado para os dois problemas.

| Garantia | Como |
|---|---|
| **Nada é gravado sem querer** | O modo padrão é simulação; gravar exige `--gravar` |
| **O que foi digitado é o que está na tela** | Cada campo é relido antes de gravar |
| **Sem lançamento repetido** | Consulta antes e depois, e controla o envio do formulário |
| **Problema não se espalha** | Uma nota por vez; na dúvida, o robô para e pede conferência |
| **Tudo fica registrado** | Relatório em CSV e foto da tela de cada nota |

## Decisões de projeto

- **Confirmar pela consulta, não pela mensagem da tela.** O resultado só vale quando a nota aparece no sistema.
- **Um clique, um envio.** Durante os testes, descobri que o Chromium pode reenviar um formulário sozinho quando a conexão cai. O robô intercepta o envio para garantir que ele aconteça uma única vez.
- **Tela separada da regra.** Se o sistema mudar de layout, só `robo/sistema.py` muda.

```mermaid
flowchart TD
    A[Lê e valida o XML] --> B{Já está no sistema?}
    B -- sim --> C[Registra e segue]
    B -- não --> D[Preenche e relê a tela]
    D --> E[Grava uma vez]
    E --> F{Aparece na consulta?}
    F -- sim --> G[Confirmada]
    F -- não --> H[Para e pede conferência]
```

## Como rodar

Python 3.11 ou mais novo.

```
python -m pip install -r requirements.txt
python -m playwright install chromium
python demo.py --visivel
```

A demonstração sobe um sistema fictício e mostra a simulação, a gravação e uma segunda rodada sem repetição.

Para usar em dois terminais: `python -m sistema_ficticio.servidor` em um; `python -m robo` e `python -m robo --gravar` no outro.

## Testes

```
python -m unittest
```

São 14 testes. Os de ponta a ponta usam um navegador de verdade e cobrem queda de conexão, sistema fora do ar e resposta enganosa do sistema.

## Segurança e dados

- Sem senhas, chaves ou endereços no código.
- XML com `DOCTYPE` é recusado, para evitar ataques por entidades.
- O sistema fictício só responde no próprio computador.
- Sistema, fornecedores e notas são inventados. Projeto autoral, escrito do zero para demonstração.
