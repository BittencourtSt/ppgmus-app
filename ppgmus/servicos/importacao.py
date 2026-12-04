"""Importação de planilhas (a planilha corrigida pelo notebook do Colab)."""
from __future__ import annotations

from datetime import date, datetime

import pandas as pd

from ppgmus.dominio.texto import formatar_nome, unificar_variantes
from ppgmus.modelos.esquemas import NovoTrabalho, ResultadoImportacao
from ppgmus.servicos.trabalhos import TrabalhoServico

# Colunas da planilha do projeto -> campos de NovoTrabalho
COLUNAS_PLANILHA = {
    "Titulo": "titulo",
    "Autores": "autor",
    "Orientador": "orientador",
    "Data": "data",
    "Palavras-chave": "palavras_chave",
    "Resumo": "resumo",
    "Abstract": "abstract",
    "URI": "uri",
    "Citação (ABNT)": "citacao",
}
COLUNAS_OBRIGATORIAS = ("Titulo", "Autores")


class ImportacaoServico:
    def __init__(self, trabalhos: TrabalhoServico):
        self.trabalhos = trabalhos

    @staticmethod
    def ler_arquivo(arquivo, nome: str) -> pd.DataFrame:
        """Lê um .csv ou .xlsx (objeto de arquivo ou caminho) em um DataFrame."""
        if nome.lower().endswith(".csv"):
            return pd.read_csv(arquivo)
        return pd.read_excel(arquivo)

    @staticmethod
    def colunas_ausentes(df: pd.DataFrame) -> list[str]:
        return [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]

    @staticmethod
    def linhas_deslocadas(df: pd.DataFrame) -> pd.Series:
        """Máscara das linhas em que o campo Orientador veio com uma data, sinal de que as
        colunas foram coladas fora do lugar na planilha."""
        if "Orientador" not in df.columns:
            return pd.Series(False, index=df.index)
        return df["Orientador"].map(lambda v: isinstance(v, (datetime, date)))

    def importar_planilha(self, df: pd.DataFrame) -> ResultadoImportacao:
        ausentes = self.colunas_ausentes(df)
        if ausentes:
            raise ValueError(f"A planilha precisa ter as colunas: {', '.join(ausentes)}")

        df = df.copy()
        deslocada = self.linhas_deslocadas(df)
        puladas = df.loc[deslocada, "Titulo"].astype(str).tolist()
        df = df.loc[~deslocada].copy()
        if "Orientador" in df.columns:
            df["Orientador"] = unificar_variantes(df["Orientador"].map(formatar_nome))
        if "Data" in df.columns:
            df["Data"] = pd.to_datetime(df["Data"], errors="coerce")

        novos = [
            NovoTrabalho(**{campo: linha.get(coluna) for coluna, campo in COLUNAS_PLANILHA.items()})
            for _, linha in df.iterrows()
        ]
        cadastro = self.trabalhos.cadastrar(novos)
        return ResultadoImportacao(novos=cadastro.novos, ignorados=cadastro.ignorados,
                                   datas_invalidas=cadastro.datas_invalidas,
                                   linhas_deslocadas=puladas)
