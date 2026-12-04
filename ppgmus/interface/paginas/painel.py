"""Painel: gráficos e textos explicativos, filtrados pela barra lateral."""
from __future__ import annotations

import streamlit as st

from ppgmus.analise import textos
from ppgmus.analise.contagens import contar_categorias, ranking_orientadores, resumo_geral
from ppgmus.analise.filtros import aplicar
from ppgmus.interface.componentes import graficos
from ppgmus.interface.componentes.cartoes import (cabecalho, cartao_numero, estado_vazio, nota_leitura,
                                                  titulo_secao)
from ppgmus.interface.componentes.filtros import barra_filtros
from ppgmus.interface.componentes.tabela import tabela_trabalhos
from ppgmus.interface.dependencias import carregar_estatisticas_revisao, carregar_trabalhos


def _cartoes_resumo(dados) -> None:
    r = resumo_geral(dados)
    periodo = f"{r['ano_min']} a {r['ano_max']}" if r["ano_min"] else "sem datas"
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        cartao_numero("Dissertações", r["total"], "nos filtros selecionados")
    with c2:
        cartao_numero("Orientadores", r["orientadores"], "com ao menos um trabalho")
    with c3:
        cartao_numero("Período", periodo, "ano de defesa")
    with c4:
        cartao_numero("Classificação confirmada", f"{r['pct_confirmados']:.0f}%".replace(".", ","),
                      f"{r['confirmados']} de {r['total']} revisados", destaque=True)
    if r["a_revisar"]:
        st.caption("Parte das classificações ainda é sugestão automática. A revisão é feita na "
                   "página “Revisar classificação”.")


def _aba_producao(dados) -> None:
    titulo_secao("Produção por ano", "Número de dissertações defendidas em cada ano.")
    st.altair_chart(graficos.grafico_anos(dados), width="stretch")
    nota_leitura(textos.texto_producao(dados))


def _aba_tipos_assuntos(dados) -> None:
    esquerda, direita = st.columns(2, gap="large")
    with esquerda:
        titulo_secao("Tipo de pesquisa", "Método ou abordagem: estudo de caso, pesquisa-ação, pesquisa de campo e outros.")
        contagem = contar_categorias(dados, "tipos")
        if not contagem.empty:
            st.altair_chart(graficos.grafico_categorias(contagem, "Tipo de pesquisa"), width="stretch")
        nota_leitura(textos.texto_categoria(dados, "tipos", "tipo de pesquisa"))
    with direita:
        titulo_secao("Assunto", "Tema central da dissertação.")
        contagem = contar_categorias(dados, "assuntos")
        if not contagem.empty:
            st.altair_chart(graficos.grafico_categorias(contagem, "Assunto"), width="stretch")
        nota_leitura(textos.texto_categoria(dados, "assuntos", "assunto"))

    titulo_secao("Assunto × tipo de pesquisa", "Que assuntos aparecem em que tipos de pesquisa.")
    cruzamento = graficos.grafico_cruzamento(dados)
    if cruzamento is not None:
        st.altair_chart(cruzamento, width="stretch")
    nota_leitura(textos.texto_cruzamento(dados))

    titulo_secao("Assuntos que aparecem juntos", "Pares de assuntos presentes no mesmo trabalho.")
    juntos = graficos.grafico_assuntos_juntos(dados)
    if juntos is not None:
        st.altair_chart(juntos, width="stretch")
    nota_leitura(textos.texto_assuntos_juntos(dados))


def _aba_orientacoes(dados) -> None:
    titulo_secao("Orientações", "Os dez orientadores com mais dissertações.")
    ranking = ranking_orientadores(dados, 10)
    if not ranking.empty:
        st.altair_chart(graficos.grafico_orientadores(ranking), width="stretch")
    nota_leitura(textos.texto_orientadores(dados))


def _aba_revisao() -> None:
    titulo_secao("Revisão das sugestões automáticas",
                 "Quanto da classificação sugerida pelo código foi mantido pela pessoa que revisou.")
    est = carregar_estatisticas_revisao()
    inteiro = est.iloc[-1]
    if not int(inteiro["Revisados"]) and not int(est["Revisados"].max()):
        st.info("Ainda não há trabalhos revisados. Confirme classificações na página “Revisar classificação”.")
        return
    c1, c2, c3 = st.columns(3)
    with c1:
        cartao_numero("Trabalhos revisados", int(est["Revisados"].max()), "com sugestão original guardada")
    with c2:
        cartao_numero("Sugestão mantida", int(inteiro["Mantidos"]),
                      "trabalhos com as duas facetas iguais à sugestão")
    with c3:
        pct = inteiro["% mantidos"]
        cartao_numero("Acerto no trabalho inteiro", "—" if pct != pct or pct is None
                      else f"{pct:.0f}%".replace(".", ","), "as duas facetas mantidas", destaque=True)
    st.write("")
    st.dataframe(est, hide_index=True, width="stretch")
    nota_leitura("“Mantidos” são os casos em que a pessoa confirmou exatamente a sugestão automática; "
                 "“ajustados” são os que ela alterou (acrescentou, retirou ou trocou categorias).")


def renderizar() -> None:
    cabecalho("Mapa da produção do PPGMUS",
              "Que tipos de trabalho saem do Programa de Pós-Graduação em Música da UFRN, "
              "por tipo de pesquisa e por assunto.",
              selo="Mapeamento sistemático · UFRN")
    df = carregar_trabalhos()
    if df.empty:
        estado_vazio("O banco ainda está vazio",
                     "Use “Importar planilha” no menu para carregar os dados das dissertações.")
        return

    dados = aplicar(df, barra_filtros(df))
    if dados.empty:
        st.warning("Nenhum trabalho para os filtros selecionados. Afrouxe algum filtro na barra lateral.")
        return

    _cartoes_resumo(dados)
    st.write("")
    aba_prod, aba_tipos, aba_orient, aba_rev, aba_trab = st.tabs(
        ["Produção", "Tipos e assuntos", "Orientações", "Revisão", "Trabalhos"])
    with aba_prod:
        _aba_producao(dados)
    with aba_tipos:
        _aba_tipos_assuntos(dados)
    with aba_orient:
        _aba_orientacoes(dados)
    with aba_rev:
        _aba_revisao()
    with aba_trab:
        titulo_secao("Trabalhos", "Lista completa para os filtros selecionados.")
        tabela_trabalhos(dados)
