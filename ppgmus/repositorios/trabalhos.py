"""Acesso ao banco para as tabelas `trabalhos` e `classificacoes`.

Os repositórios só fazem consultas e gravações: não têm regra de negócio. Cada um recebe
uma `Connection` já aberta, para que o serviço decida o que entra na mesma transação.
"""
from __future__ import annotations

import pandas as pd
from sqlalchemy import Connection, delete, select, update

from ppgmus.modelos.tabelas import FACETA_ASSUNTO, FACETA_TIPO, classificacoes, sugestoes, trabalhos


class TrabalhoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def chaves_existentes(self) -> set[str]:
        return {linha[0] for linha in self.conn.execute(select(trabalhos.c.chave))}

    def inserir(self, valores: dict) -> int:
        """Grava um trabalho e devolve o id gerado."""
        resultado = self.conn.execute(trabalhos.insert().values(**valores))
        return resultado.inserted_primary_key[0]

    def inserir_varios(self, linhas: list[dict]) -> None:
        """Grava vários trabalhos em uma única viagem ao banco (muito mais rápido que um a um)."""
        if linhas:
            self.conn.execute(trabalhos.insert(), linhas)

    def ids_por_chave(self) -> dict[str, int]:
        return {chave: id_ for id_, chave in self.conn.execute(select(trabalhos.c.id, trabalhos.c.chave))}

    def atualizar_status(self, trabalho_id: int, status: str) -> None:
        self.conn.execute(update(trabalhos).where(trabalhos.c.id == trabalho_id).values(status=status))

    def listar(self) -> pd.DataFrame:
        return pd.read_sql(select(trabalhos).order_by(trabalhos.c.id), self.conn)


class ClassificacaoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def substituir(self, trabalho_id: int, tipos: list[str], assuntos: list[str]) -> None:
        """Troca todas as classificações de um trabalho pelas listas recebidas."""
        self.conn.execute(delete(classificacoes).where(classificacoes.c.trabalho_id == trabalho_id))
        linhas = ([{"trabalho_id": trabalho_id, "faceta": FACETA_TIPO, "categoria": c} for c in tipos]
                  + [{"trabalho_id": trabalho_id, "faceta": FACETA_ASSUNTO, "categoria": c} for c in assuntos])
        if linhas:
            self.conn.execute(classificacoes.insert(), linhas)

    def inserir_varias(self, linhas: list[dict]) -> None:
        """Grava as classificações de vários trabalhos de uma vez (trabalhos recém-criados)."""
        if linhas:
            self.conn.execute(classificacoes.insert(), linhas)

    def listar(self) -> pd.DataFrame:
        return pd.read_sql(select(classificacoes).order_by(classificacoes.c.id), self.conn)


class SugestaoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    def inserir_varias(self, linhas: list[dict]) -> None:
        """Guarda as sugestões automáticas originais (nunca são alteradas depois)."""
        if linhas:
            self.conn.execute(sugestoes.insert(), linhas)

    def listar(self) -> pd.DataFrame:
        return pd.read_sql(select(sugestoes).order_by(sugestoes.c.id), self.conn)
