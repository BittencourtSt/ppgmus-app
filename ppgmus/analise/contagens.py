"""Cálculos sobre o DataFrame de trabalhos. Funções puras: recebem dados e devolvem números.

As colunas `tipos` e `assuntos` contêm listas: um trabalho com duas categorias conta nas
duas. Por isso as somas por categoria passam do total de trabalhos.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations, product

import pandas as pd

from ppgmus.modelos.tabelas import STATUS_CONFIRMADO


def producao_por_ano(df: pd.DataFrame) -> pd.Series:
    """Número de trabalhos por ano (só os que têm data válida), em ordem cronológica."""
    contagem = df.dropna(subset=["ano"]).groupby("ano").size()
    contagem.index = contagem.index.astype(int)
    return contagem


def contar_categorias(df: pd.DataFrame, coluna: str) -> pd.Series:
    """Quantos trabalhos têm cada categoria, do maior para o menor."""
    return df[coluna].explode().dropna().value_counts()


def contar_cruzamento(df: pd.DataFrame) -> Counter:
    """Quantos trabalhos têm cada par (assunto, tipo de pesquisa)."""
    pares: Counter = Counter()
    for tipos, assuntos in zip(df["tipos"], df["assuntos"]):
        for assunto, tipo in product(assuntos, tipos):
            pares[(assunto, tipo)] += 1
    return pares


def contar_assuntos_juntos(df: pd.DataFrame) -> Counter:
    """Quantos trabalhos têm cada par de assuntos ao mesmo tempo."""
    pares: Counter = Counter()
    for assuntos in df["assuntos"]:
        for a, b in combinations(sorted(set(assuntos)), 2):
            pares[(a, b)] += 1
    return pares


def ranking_orientadores(df: pd.DataFrame, n: int = 10) -> pd.Series:
    return df["orientador"].dropna().value_counts().head(n)


def resumo_geral(df: pd.DataFrame) -> dict:
    """Números dos cartões do topo do painel."""
    total = len(df)
    confirmados = int((df["status"] == STATUS_CONFIRMADO).sum()) if total else 0
    anos = df["ano"].dropna()
    return {
        "total": total,
        "orientadores": int(df["orientador"].dropna().nunique()),
        "ano_min": int(anos.min()) if not anos.empty else None,
        "ano_max": int(anos.max()) if not anos.empty else None,
        "confirmados": confirmados,
        "a_revisar": total - confirmados,
        "pct_confirmados": (100 * confirmados / total) if total else 0.0,
    }
