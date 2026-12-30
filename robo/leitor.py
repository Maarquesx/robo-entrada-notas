"""Lê o XML da nota e confere se os dados fecham antes de abrir o navegador."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree


class NotaInvalida(Exception):
    """O arquivo não pode ser lançado. A mensagem diz o motivo."""


@dataclass(frozen=True)
class Nota:
    numero: str
    fornecedor: str
    emissao: date
    total: Decimal


def _texto(raiz, caminho):
    valor = (raiz.findtext(caminho) or "").strip()
    if not valor:
        raise NotaInvalida(f"campo obrigatório ausente: {caminho}")
    return valor


def _decimal(texto, campo):
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise NotaInvalida(f"valor inválido em {campo}: {texto}") from None
    if not valor.is_finite() or valor <= 0:
        raise NotaInvalida(f"valor inválido em {campo}: {texto}")
    return valor


def ler_nota(arquivo):
    conteudo = Path(arquivo).read_bytes()
    # Uma nota nunca precisa de DOCTYPE; recusar evita ataques por entidades XML.
    if b"<!DOCTYPE" in conteudo.upper():
        raise NotaInvalida("XML com DOCTYPE não é aceito")
    try:
        raiz = ElementTree.fromstring(conteudo)
    except ElementTree.ParseError:
        raise NotaInvalida("XML malformado") from None

    try:
        emissao = date.fromisoformat(_texto(raiz, "emissao"))
    except ValueError:
        raise NotaInvalida("data de emissão inválida") from None

    itens = raiz.findall("itens/item")
    if not itens:
        raise NotaInvalida("nota sem itens")
    soma = sum(
        _decimal(_texto(item, "quantidade"), "quantidade")
        * _decimal(_texto(item, "valorUnitario"), "valorUnitario")
        for item in itens
    ).quantize(Decimal("0.01"))

    total = _decimal(_texto(raiz, "total"), "total").quantize(Decimal("0.01"))
    if soma != total:
        raise NotaInvalida(f"total {total} diferente da soma dos itens {soma}")

    return Nota(_texto(raiz, "numero"), _texto(raiz, "fornecedor"), emissao, total)
