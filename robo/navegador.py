"""Abre o primeiro navegador disponível: o Chromium do Playwright, o Edge ou o Chrome."""

from contextlib import contextmanager

from playwright.sync_api import Error, sync_playwright


@contextmanager
def abrir_pagina(visivel=False):
    with sync_playwright() as p:
        navegador = None
        for canal in (None, "msedge", "chrome"):
            try:
                navegador = p.chromium.launch(channel=canal, headless=not visivel)
                break
            except Error:
                continue
        if navegador is None:
            raise SystemExit("Nenhum navegador encontrado. Rode: python -m playwright install chromium")
        try:
            pagina = navegador.new_page(viewport={"width": 900, "height": 620})
            pagina.set_default_timeout(10_000)
            yield pagina
        finally:
            navegador.close()
