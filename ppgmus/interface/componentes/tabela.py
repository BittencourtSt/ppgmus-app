"""Tabela de trabalhos com botão de download."""
from __future__ import annotations

import pandas as pd
import streamlit as st


def tabela_trabalhos(df: pd.DataFrame) -> None:
    tabela = df[["titulo", "autor", "orientador", "ano", "tipos", "assuntos", "status"]].copy()
    tabela["tipos"] = tabela["tipos"].map("; ".join)
    tabela["assuntos"] = tabela["assuntos"].map("; ".join)
    tabela = tabela.rename(columns={"titulo": "título", "tipos": "tipos de pesquisa"})
    st.dataframe(tabela, hide_index=True, width="stretch", height=480,
                 column_config={"ano": st.column_config.NumberColumn("ano", format="%d")})
    st.download_button("Baixar tabela (CSV)", tabela.to_csv(index=False).encode("utf-8-sig"),
                       "trabalhos_ppgmus.csv", "text/csv", icon=":material/download:")
