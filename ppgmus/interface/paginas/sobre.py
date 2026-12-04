"""Página de apresentação do projeto e do esquema de classificação."""
from __future__ import annotations

import streamlit as st

from ppgmus.classificacao.regras import ASSUNTOS, TIPOS
from ppgmus.interface.componentes.cartoes import cabecalho, titulo_secao


def renderizar() -> None:
    cabecalho("Sobre o projeto", "Como os dados foram obtidos, tratados e classificados.",
              selo="Trabalho de conclusão de curso")

    titulo_secao("O que este painel mostra")
    st.write("Este painel é um mapeamento sistemático das dissertações do Programa de Pós-Graduação em "
             "Música da UFRN (PPGMUS). Ele responde que tipos de trabalho o programa produz, tanto "
             "pelo tipo de pesquisa (estudo de caso, pesquisa-ação, revisão bibliográfica, pesquisa de "
             "campo e outros) quanto pelo assunto. Os gráficos e os textos explicativos são "
             "calculados na hora a partir do banco de dados e mudam quando um trabalho é acrescentado.")

    titulo_secao("Como ler os gráficos")
    st.write("Cada dissertação pode ter mais de um tipo de pesquisa e mais de um assunto, sem "
             "categoria principal. Um trabalho com duas categorias conta nas duas. Por isso as barras "
             "de tipo e de assunto somam mais do que o número de trabalhos, e os percentuais indicam "
             "quantos trabalhos, entre todos, têm cada categoria.")

    titulo_secao("Como os dados são classificados",
                 "Classificação mista: o sistema sugere até 3 tipos e até 3 assuntos e uma pessoa revisa.")
    st.write("O sistema pontua cada categoria a partir de palavras do título e das palavras-chave "
             "(peso 4) e do resumo (peso 1). Só são sugeridas as categorias que passam de uma "
             "pontuação mínima e têm pelo menos metade da pontuação da primeira colocada. A sugestão "
             "erra com frequência e só poupa trabalho: a classificação conta como confirmada depois "
             "que uma pessoa revisa.")
    col_t, col_a = st.columns(2)
    with col_t:
        with st.expander(f"Tipos de pesquisa ({len(TIPOS)})"):
            for nome in TIPOS:
                st.markdown(f"- {nome}")
    with col_a:
        with st.expander(f"Assuntos ({len(ASSUNTOS)})"):
            for nome in ASSUNTOS:
                st.markdown(f"- {nome}")
    st.caption("Esquema de classificação provisório, a validar com o orientador.")

    titulo_secao("Origem dos dados")
    st.write("Os dados são os metadados das dissertações do programa (título, autoria, orientação, data, "
             "palavras-chave, resumo e link do repositório da UFRN), tratados em um notebook Python "
             "que registra cada correção feita.")
