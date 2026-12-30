"""A ordem do trabalho: ler, consultar, preencher, gravar e conferir."""

from dataclasses import dataclass
from pathlib import Path

from playwright.sync_api import Error as ErroDoNavegador

from .leitor import NotaInvalida, ler_nota

SIMULADA = "simulada"
GRAVADA = "gravada"
JA_EXISTIA = "já existia"
RECUSADA = "recusada"
PARADA = "parada para conferência"


@dataclass(frozen=True)
class Resultado:
    arquivo: str
    situacao: str
    detalhe: str = ""


def processar_nota(arquivo, sistema, gravar=False, pasta_fotos=None):
    arquivo = Path(arquivo)

    def fim(situacao, detalhe=""):
        return Resultado(arquivo.name, situacao, detalhe)

    try:
        nota = ler_nota(arquivo)
    except NotaInvalida as motivo:
        return fim(RECUSADA, str(motivo))

    try:
        if sistema.quantas_gravadas(nota):
            return fim(JA_EXISTIA, "nada foi feito")

        diferentes = sistema.preencher(nota)
        if pasta_fotos:
            sistema.foto(Path(pasta_fotos) / f"{arquivo.stem}.png")
        if diferentes:
            return fim(PARADA, "campo diferente na tela: " + ", ".join(diferentes))
        if not gravar:
            return fim(SIMULADA, "formulário preenchido e conferido, sem gravar")
    except (ErroDoNavegador, RuntimeError):
        return fim(PARADA, "o sistema falhou antes da gravação")

    # Daqui em diante um erro não diz se gravou ou não. Quem decide é a consulta.
    try:
        sistema.gravar()
    except ErroDoNavegador:
        pass
    try:
        encontradas = sistema.quantas_gravadas(nota)
    except (ErroDoNavegador, RuntimeError):
        return fim(PARADA, "gravação incerta: a consulta não respondeu")
    if encontradas == 1:
        return fim(GRAVADA, "confirmada na consulta")
    return fim(PARADA, f"a consulta encontrou {encontradas} registro(s) depois de gravar")


def processar_pasta(pasta, sistema, gravar=False, pasta_fotos=None):
    """Processa uma nota por vez e para na primeira que exigir conferência."""
    resultados = []
    for arquivo in sorted(Path(pasta).glob("*.xml")):
        resultado = processar_nota(arquivo, sistema, gravar, pasta_fotos)
        resultados.append(resultado)
        if resultado.situacao == PARADA:
            break
    return resultados
