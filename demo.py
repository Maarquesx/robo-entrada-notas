"""Demonstração completa: simula, grava com o sistema falhando e roda de novo sem duplicar."""

import argparse
from pathlib import Path

from robo.__main__ import mostrar
from robo.fluxo import processar_pasta
from robo.navegador import abrir_pagina
from robo.sistema import Sistema
from sistema_ficticio.servidor import SistemaFicticio

NOTAS = Path(__file__).parent / "notas"

opcoes = argparse.ArgumentParser(description="Demonstração do robô.")
opcoes.add_argument("--visivel", action="store_true", help="mostra o navegador trabalhando")
args = opcoes.parse_args()

with SistemaFicticio(falhas=1) as servidor, abrir_pagina(args.visivel) as pagina:
    sistema = Sistema(pagina, servidor.url)

    print("1. Simulação")
    mostrar(processar_pasta(NOTAS, sistema))
    print(f"  Notas no sistema: {len(servidor.consultar())}\n")

    print("2. Gravação (na primeira nota o sistema grava, mas mostra erro)")
    mostrar(processar_pasta(NOTAS, sistema, gravar=True))
    print(f"  Notas no sistema: {len(servidor.consultar())}\n")

    print("3. Mesma pasta outra vez")
    mostrar(processar_pasta(NOTAS, sistema, gravar=True))
    print(f"  Notas no sistema: {len(servidor.consultar())}")
