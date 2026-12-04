"""Conexão com o banco de dados.

Por padrão usa SQLite (arquivo `ppgmus.db`, ótimo para desenvolver e testar). Para colocar
online, defina `DATABASE_URL` apontando para um PostgreSQL (por exemplo, o do Supabase).
O restante do código não muda: é só trocar a URL.
"""
from __future__ import annotations

from sqlalchemy import Engine, create_engine

from ppgmus.modelos.tabelas import metadata


def criar_engine(url: str) -> Engine:
    """Cria a conexão e cria as tabelas que faltam."""
    engine = create_engine(url, pool_pre_ping=True)
    metadata.create_all(engine)
    return engine

