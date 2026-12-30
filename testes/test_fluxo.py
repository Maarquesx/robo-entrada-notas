"""Testes de ponta a ponta: navegador de verdade contra o sistema fictício."""

import unittest
from pathlib import Path

from robo.fluxo import GRAVADA, JA_EXISTIA, PARADA, RECUSADA, SIMULADA, processar_nota, processar_pasta
from robo.navegador import abrir_pagina
from robo.sistema import Sistema
from sistema_ficticio.servidor import SistemaFicticio

NOTAS = Path(__file__).parent.parent / "notas"
NOTA = NOTAS / "nota-1001.xml"


class TesteFluxo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.navegador = cls.enterClassContext(abrir_pagina()).context.browser

    def setUp(self):
        # Uma aba nova por teste: depois de uma falha de conexão, a aba antiga pode ficar instável.
        self.pagina = self.navegador.new_page()
        self.addCleanup(self.pagina.close)

    def abrir(self, falhas=0):
        servidor = self.enterContext(SistemaFicticio(falhas=falhas))
        return servidor, Sistema(self.pagina, servidor.url)

    def test_simulacao_nao_grava(self):
        servidor, sistema = self.abrir()
        situacoes = [r.situacao for r in processar_pasta(NOTAS, sistema)]
        self.assertEqual(situacoes, [SIMULADA, SIMULADA, RECUSADA])
        self.assertEqual(servidor.consultar(), [])

    def test_grava_os_dados_certos(self):
        servidor, sistema = self.abrir()
        self.assertEqual(processar_nota(NOTA, sistema, gravar=True).situacao, GRAVADA)
        self.assertEqual(servidor.consultar(), [("Papelaria Exemplo", "1001", "2026-01-05", "195,00")])

    def test_rodar_de_novo_nao_duplica(self):
        servidor, sistema = self.abrir()
        processar_pasta(NOTAS, sistema, gravar=True)
        situacoes = [r.situacao for r in processar_pasta(NOTAS, sistema, gravar=True)]
        self.assertEqual(situacoes, [JA_EXISTIA, JA_EXISTIA, RECUSADA])
        self.assertEqual(len(servidor.consultar()), 2)

    def test_erro_na_tela_com_nota_gravada_nao_duplica(self):
        servidor, sistema = self.abrir(falhas=1)
        self.assertEqual(processar_nota(NOTA, sistema, gravar=True).situacao, GRAVADA)
        self.assertEqual(len(servidor.consultar()), 1)

    def test_conexao_que_cai_depois_de_gravar_nao_duplica(self):
        servidor, sistema = self.abrir()
        gravar_original = servidor.gravar

        def gravar_e_cair(nota):
            gravar_original(nota)
            raise ConnectionError

        servidor.gravar = gravar_e_cair
        servidor.handle_error = lambda *_: None
        # Se a consulta responder, a nota é confirmada; se não, o robô para. Nunca regrava.
        self.assertIn(processar_nota(NOTA, sistema, gravar=True).situacao, (GRAVADA, PARADA))
        self.assertEqual(len(servidor.consultar()), 1)

    def test_para_quando_a_gravacao_nao_aparece_na_consulta(self):
        servidor, sistema = self.abrir()
        servidor.gravar = lambda nota: False
        resultados = processar_pasta(NOTAS, sistema, gravar=True)
        self.assertEqual([r.situacao for r in resultados], [PARADA])

    def test_para_quando_o_campo_fica_diferente_na_tela(self):
        servidor, sistema = self.abrir()
        sistema.preencher = lambda nota: ["Total"]
        self.assertEqual(processar_nota(NOTA, sistema, gravar=True).situacao, PARADA)
        self.assertEqual(servidor.consultar(), [])

    def test_para_quando_o_sistema_esta_fora_do_ar(self):
        sistema = Sistema(self.pagina, "http://127.0.0.1:9")
        self.assertEqual(processar_nota(NOTA, sistema, gravar=True).situacao, PARADA)


if __name__ == "__main__":
    unittest.main()
