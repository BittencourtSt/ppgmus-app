"""Configuração central da aplicação.

Todas as configurações vêm de variáveis de ambiente ou de `st.secrets` (no Streamlit
Community Cloud). Nenhuma outra camada lê segredos diretamente: elas recebem a
`Configuracao` pronta.

    DATABASE_URL    endereço do banco (padrão: SQLite local, arquivo ppgmus.db)
    ADMIN_PASSWORD  senha das páginas que alteram o banco (sem ela, não há senha)
"""
from __future__ import annotations

import os
from dataclasses import dataclass

DATABASE_URL_PADRAO = "sqlite:///ppgmus.db"


def ler_segredo(nome: str) -> str | None:
    """Lê uma configuração da variável de ambiente ou, se não houver, de st.secrets."""
    valor = os.environ.get(nome)
    if valor:
        return valor
    try:
        import streamlit as st

        return st.secrets[nome]
    except Exception:  # sem arquivo de segredos ou sem a chave
        return None


def _normalizar_url(url: str) -> str:
    # "postgres://" e "postgresql://" puros usam o driver psycopg2 (o do requirements.txt).
    for prefixo in ("postgres://", "postgresql://"):
        if url.startswith(prefixo):
            return "postgresql+psycopg2://" + url[len(prefixo):]
    return url


@dataclass(frozen=True)
class Configuracao:
    database_url: str = DATABASE_URL_PADRAO
    admin_password: str | None = None
    ano_minimo_valido: int = 1990     # datas anteriores (ex.: 1970-01-01) são inválidas

    @property
    def exige_senha(self) -> bool:
        return bool(self.admin_password)


def carregar_configuracao() -> Configuracao:
    return Configuracao(
        database_url=_normalizar_url(ler_segredo("DATABASE_URL") or DATABASE_URL_PADRAO),
        admin_password=ler_segredo("ADMIN_PASSWORD"),
    )
