"""Sistema web inventado para o robô ter onde trabalhar.

De propósito, ele tem dois defeitos comuns em sistemas antigos:
- aceita a mesma nota duas vezes sem reclamar;
- pode gravar e mesmo assim mostrar uma tela de erro (opção --falhas).
"""

import argparse
import sqlite3
import threading
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

CAMPOS = ("fornecedor", "numero", "emissao", "total")

PAGINA = """<!doctype html><html lang="pt-br"><meta charset="utf-8"><title>{titulo}</title>
<style>
 body{{font:16px/1.5 "Segoe UI",system-ui,sans-serif;margin:0;background:#f4f6fa;color:#0f1b33}}
 header{{background:#0b1736;color:#fff;padding:16px 32px}} header a{{color:#c3cee6;margin-left:28px;text-decoration:none}}
 main{{max-width:680px;margin:32px auto;background:#fff;padding:28px 36px 32px;border-radius:12px}}
 h1{{font-size:26px;line-height:1.2;margin:0 0 16px}}
 label{{display:block;margin:12px 0 4px;color:#55617a}}
 input{{font:inherit;width:100%;padding:9px 12px;box-sizing:border-box;border:1px solid #aab6cc;border-radius:8px}}
 button{{font:inherit;font-weight:600;margin-top:20px;padding:10px 28px;background:#2456d6;color:#fff;border:0;border-radius:8px}}
 table{{width:100%;border-collapse:collapse}} th{{color:#55617a;font-size:14px}}
 th,td{{text-align:left;padding:12px 12px 12px 0;border-bottom:1px solid #dde3ee}}
</style>
<header><b>Almoxarifado Fictício</b><a href="/notas">Consulta</a><a href="/notas/nova">Nova nota</a></header>
<main><h1>{titulo}</h1>{corpo}</main></html>"""

FORMULARIO = """<form method="post" action="/notas">
<label for="fornecedor">Fornecedor</label><input id="fornecedor" name="fornecedor" required>
<label for="numero">Número</label><input id="numero" name="numero" required>
<label for="emissao">Emissão</label><input id="emissao" name="emissao" type="date" required>
<label for="total">Total</label><input id="total" name="total" required>
<button>Gravar</button></form>"""


class Tratador(BaseHTTPRequestHandler):
    def responder(self, titulo, corpo, status=200):
        dados = PAGINA.format(titulo=titulo, corpo=corpo).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/notas/nova":
            self.responder("Nova nota", FORMULARIO)
        elif url.path in ("/", "/notas"):
            filtro = {k: v[0] for k, v in parse_qs(url.query).items() if k in CAMPOS}
            linhas = "".join(
                "<tr>" + "".join(f"<td>{escape(valor)}</td>" for valor in nota) + "</tr>"
                for nota in self.server.consultar(filtro)
            )
            titulos = "<tr><th>Fornecedor</th><th>Número</th><th>Emissão</th><th>Total</th></tr>"
            self.responder("Notas gravadas", f"<table><thead>{titulos}</thead><tbody>{linhas}</tbody></table>")
        else:
            self.responder("Página não encontrada", "", 404)

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        dados = parse_qs(self.rfile.read(tamanho).decode())
        nota = [dados.get(campo, [""])[0].strip() for campo in CAMPOS]
        if urlsplit(self.path).path != "/notas" or not all(nota):
            self.responder("Dados incompletos", "", 400)
        elif self.server.gravar(nota):
            self.responder("Nota gravada", "<p>Registro concluído.</p>")
        else:
            self.responder("Erro inesperado", "<p>Tente novamente.</p>", 500)

    def log_message(self, *_):
        pass


class SistemaFicticio(ThreadingHTTPServer):
    def __init__(self, porta=0, banco=":memory:", falhas=0):
        super().__init__(("127.0.0.1", porta), Tratador)
        self.falhas = falhas
        self.trava = threading.Lock()
        self.banco = sqlite3.connect(banco, check_same_thread=False)
        self.banco.execute("CREATE TABLE IF NOT EXISTS notas (fornecedor, numero, emissao, total)")

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_port}"

    def consultar(self, filtro=None):
        filtro = filtro or {}
        onde = " AND ".join(f"{campo} = ?" for campo in filtro) or "1 = 1"
        with self.trava:
            return self.banco.execute(f"SELECT * FROM notas WHERE {onde}", list(filtro.values())).fetchall()

    def gravar(self, nota):
        """Grava sempre. Devolve False quando deve fingir que deu erro."""
        with self.trava, self.banco:
            self.banco.execute("INSERT INTO notas VALUES (?, ?, ?, ?)", nota)
            if self.falhas:
                self.falhas -= 1
                return False
            return True

    def __enter__(self):
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.shutdown()
        self.server_close()
        self.banco.close()


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser(description="Sobe o sistema fictício.")
    opcoes.add_argument("--porta", type=int, default=8000)
    opcoes.add_argument("--falhas", type=int, default=0, help="quantas gravações vão mostrar erro mesmo gravando")
    args = opcoes.parse_args()
    servidor = SistemaFicticio(args.porta, falhas=args.falhas)
    print(f"Sistema fictício em {servidor.url} (Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
