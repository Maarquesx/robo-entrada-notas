# Robô de entrada de notas

[![testes](https://github.com/Maarquesx/robo-entrada-notas/actions/workflows/testes.yml/badge.svg)](https://github.com/Maarquesx/robo-entrada-notas/actions/workflows/testes.yml)

Lê notas em XML, preenche um formulário web e confere se cada uma foi gravada, **sem repetir a gravação quando o sistema falha**.

![Robô preenchendo o formulário do sistema fictício, gravando e consultando as notas](docs/demonstracao.gif)

> Projeto de demonstração, escrito do zero. O sistema, os fornecedores e as notas são inventados.

## O problema

Digitar notas em um sistema web é repetitivo, e automatizar traz um risco novo: o sistema mostra um erro, mas a nota foi gravada. Um robô que só "tenta de novo" cria uma nota duplicada.

Este robô trata a tela de erro como dúvida, não como resposta. Quem decide é a consulta ao sistema.

## Como funciona

```mermaid
flowchart LR
    A[Lê o XML] --> B{Total fecha?}
    B -- não --> R[Recusada]
    B -- sim --> C{Já está no sistema?}
    C -- sim --> J[Já existia]
    C -- não --> D[Preenche e relê a tela]
    D --> E{Modo gravar?}
    E -- não --> S[Simulada]
    E -- sim --> F[Grava e consulta]
    F -- encontrou 1 --> G[Gravada]
    F -- qualquer outro caso --> P[Para e pede conferência]
```

- **Simula por padrão.** Só grava com `--gravar`.
- **Uma nota por vez.** A próxima só começa depois que a anterior foi confirmada.
- **Na dúvida, para.** O resto da pasta espera alguém conferir.
- **Um clique, um envio.** Quando a conexão cai no meio do envio, o Chromium pode repetir o formulário sozinho. Um teste daqui mostrou uma nota gravada duas vezes com um clique só, e por isso o robô controla o envio.

## Como rodar

Precisa de Python 3.11 ou mais novo.

```
python -m pip install -r requirements.txt
python -m playwright install chromium
python demo.py
```

Se você já tem Edge ou Chrome, pode pular a segunda linha. Use `python demo.py --visivel` para ver o navegador trabalhando.

A demonstração simula, grava com o sistema falhando de propósito e roda de novo:

```
2. Gravação (na primeira nota o sistema grava, mas mostra erro)
  nota-1001.xml              gravada                  confirmada na consulta
  nota-1002.xml              gravada                  confirmada na consulta
  nota-1003-total-errado.xml recusada                 total 180.00 diferente da soma dos itens 150.00
  Notas no sistema: 2

3. Mesma pasta outra vez
  nota-1001.xml              já existia               nada foi feito
  nota-1002.xml              já existia               nada foi feito
```

### Passo a passo, em dois terminais

```
python -m sistema_ficticio.servidor
```

```
python -m robo
python -m robo --gravar
```

O relatório em CSV e as fotos da tela ficam na pasta `saida`.

## Testes

```
python -m unittest
```

Os testes abrem um navegador de verdade contra o sistema fictício e cobrem erro na tela com a nota gravada, conexão que cai, sistema fora do ar e campo que não ficou como deveria.

## Organização

| Arquivo | Papel |
|---|---|
| `robo/leitor.py` | lê e valida o XML |
| `robo/sistema.py` | tudo que depende da tela |
| `robo/fluxo.py` | a ordem do trabalho e as decisões |
| `sistema_ficticio/servidor.py` | o sistema web inventado |

## Limites

- O robô reconhece a nota por fornecedor e número.
- Se duas pessoas ou robôs gravarem a mesma nota no mesmo instante, a duplicidade só aparece na consulta, e o robô para.
