"""Aplicação dos filtros do painel e opções disponíveis para cada filtro."""
from __future__ import annotations

import pandas as pd

from ppgmus.modelos.esquemas import Filtros
from ppgmus.modelos.tabelas import STATUS_CONFIRMADO


def opcoes(df: pd.DataFrame) -> dict:
    """Valores possíveis de cada filtro, tirados de TODOS os dados (não só dos já filtrados)."""
    anos = df["ano"].dropna().astype(int)
    return {
        "anos": (int(anos.min()), int(anos.max())) if not anos.empty else None,
        "orientadores": sorted(df["orientador"].dropna().unique()),
        "assuntos": sorted(df["assuntos"].explode().dropna().unique()),
        "tipos": sorted(df["tipos"].explode().dropna().unique()),
    }


def aplicar(df: pd.DataFrame, filtros: Filtros) -> pd.DataFrame:
    if filtros.periodo:
        df = df[df["ano"].between(*filtros.periodo)]
    if filtros.orientadores:
        df = df[df["orientador"].isin(filtros.orientadores)]
    if filtros.assuntos:
        df = df[df["assuntos"].map(lambda lista: any(a in lista for a in filtros.assuntos))]
    if filtros.tipos:
        df = df[df["tipos"].map(lambda lista: any(t in lista for t in filtros.tipos))]
    if filtros.so_confirmados:
        df = df[df["status"] == STATUS_CONFIRMADO]
    return df
