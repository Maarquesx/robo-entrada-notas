"""Linha de comando: python -m robo (simula) ou python -m robo --gravar."""

import argparse
import csv
from pathlib import Path

from .fluxo import PARADA, processar_pasta
from .navegador import abrir_pagina
from .sistema import Sistema


def mostrar(resultados):
    for r in resultados:
        print(f"  {r.arquivo:<26} {r.situacao:<24} {r.detalhe}")


def main():
    opcoes = argparse.ArgumentParser(prog="robo", description="Lança notas em XML no sistema fictício.")
    opcoes.add_argument("--pasta", default="notas", help="pasta com os XMLs")
    opcoes.add_argument("--url", default="http://127.0.0.1:8000", help="endereço do sistema")
    opcoes.add_argument("--gravar", action="store_true", help="grava de verdade; sem isto, só simula")
    opcoes.add_argument("--visivel", action="store_true", help="mostra o navegador trabalhando")
    opcoes.add_argument("--saida", default="saida", help="pasta do relatório e das fotos da tela")
    args = opcoes.parse_args()

    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    print("GRAVANDO" if args.gravar else "SIMULAÇÃO: nada será gravado")
    with abrir_pagina(args.visivel) as pagina:
        resultados = processar_pasta(args.pasta, Sistema(pagina, args.url), args.gravar, saida)
    mostrar(resultados)

    with open(saida / "relatorio.csv", "w", newline="", encoding="utf-8-sig") as f:
        planilha = csv.writer(f, delimiter=";")
        planilha.writerow(["arquivo", "situacao", "detalhe"])
        planilha.writerows([r.arquivo, r.situacao, r.detalhe] for r in resultados)

    return 1 if any(r.situacao == PARADA for r in resultados) else 0


if __name__ == "__main__":
    raise SystemExit(main())
