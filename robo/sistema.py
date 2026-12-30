"""Tudo o que depende da tela do sistema fica aqui. Mudou a tela, muda só este arquivo."""

from urllib.parse import urlencode

from playwright.sync_api import Error


def valor_na_tela(valor):
    return f"{valor:.2f}".replace(".", ",")


def _enviar_uma_vez(rota):
    """Entrega o formulário sem deixar o navegador reenviar.

    Quando a conexão cai no meio do envio, o Chromium pode repetir o POST por conta
    própria, sem avisar a página. Em um sistema sem trava, isso duplica a nota.
    """
    if rota.request.method != "POST":
        rota.continue_()
        return
    try:
        resposta = rota.fetch(max_redirects=0, timeout=10_000)
    except Error:
        rota.abort()
    else:
        rota.fulfill(response=resposta)


class Sistema:
    def __init__(self, pagina, url):
        self.pagina = pagina
        self.url = url.rstrip("/")
        pagina.route(f"{self.url}/notas", _enviar_uma_vez)

    def quantas_gravadas(self, nota):
        """Consulta o sistema e devolve quantos registros existem para a nota."""
        filtro = urlencode({"fornecedor": nota.fornecedor, "numero": nota.numero})
        resposta = self.pagina.goto(f"{self.url}/notas?{filtro}")
        # Sem esta checagem, uma página de erro pareceria "nenhuma nota encontrada".
        if resposta is None or not resposta.ok:
            raise RuntimeError("a consulta do sistema não respondeu")
        return self.pagina.locator("tbody tr").count()

    def preencher(self, nota):
        """Preenche o formulário e devolve os campos que ficaram diferentes do esperado."""
        self.pagina.goto(f"{self.url}/notas/nova")
        esperado = {
            "Fornecedor": nota.fornecedor,
            "Número": nota.numero,
            "Emissão": nota.emissao.isoformat(),
            "Total": valor_na_tela(nota.total),
        }
        for rotulo, valor in esperado.items():
            self.pagina.get_by_label(rotulo).fill(valor)
        return [
            rotulo
            for rotulo, valor in esperado.items()
            if self.pagina.get_by_label(rotulo).input_value() != valor
        ]

    def gravar(self):
        with self.pagina.expect_navigation():
            self.pagina.get_by_role("button", name="Gravar").click()

    def foto(self, arquivo):
        self.pagina.screenshot(path=str(arquivo))
