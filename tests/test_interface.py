"""Testes de tela: abrem o app inteiro sem lançar exceção."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_painel_vazio_abre(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path/'v.db'}")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
