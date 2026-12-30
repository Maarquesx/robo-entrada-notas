import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from robo.leitor import NotaInvalida, ler_nota

NOTAS = Path(__file__).parent.parent / "notas"


class TesteLeitor(unittest.TestCase):
    def recusa(self, conteudo, motivo):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "nota.xml"
            arquivo.write_text(conteudo, encoding="utf-8")
            with self.assertRaisesRegex(NotaInvalida, motivo):
                ler_nota(arquivo)

    def test_le_nota_valida(self):
        nota = ler_nota(NOTAS / "nota-1001.xml")
        self.assertEqual(nota.numero, "1001")
        self.assertEqual(nota.fornecedor, "Papelaria Exemplo")
        self.assertEqual(nota.emissao, date(2026, 1, 5))
        self.assertEqual(nota.total, Decimal("195.00"))

    def test_recusa_total_que_nao_fecha(self):
        with self.assertRaisesRegex(NotaInvalida, "diferente da soma"):
            ler_nota(NOTAS / "nota-1003-total-errado.xml")

    def test_recusa_xml_malformado(self):
        self.recusa("<nota>", "malformado")

    def test_recusa_doctype(self):
        self.recusa('<!DOCTYPE nota [<!ENTITY a "b">]><nota/>', "DOCTYPE")

    def test_recusa_campo_ausente(self):
        self.recusa("<nota><numero>1</numero></nota>", "ausente: emissao")

    def test_recusa_valor_que_nao_e_numero(self):
        self.recusa(
            "<nota><emissao>2026-01-05</emissao><itens><item><quantidade>NaN</quantidade>"
            "<valorUnitario>1</valorUnitario></item></itens></nota>",
            "valor inválido em quantidade",
        )


if __name__ == "__main__":
    unittest.main()
