"""Cadastro de um trabalho novo, direto no banco."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from ppgmus.interface.componentes.autenticacao import exigir_senha
from ppgmus.interface.componentes.cartoes import cabecalho, titulo_secao
from ppgmus.interface.dependencias import limpar_cache_dados, obter_servicos
from ppgmus.modelos.esquemas import NovoTrabalho


def renderizar() -> None:
    cabecalho("Adicionar trabalho", "Cadastre uma dissertação nova diretamente no banco de dados.",
              selo="Administração")
    servicos = obter_servicos()
    if not exigir_senha(servicos.configuracao):
        return

    with st.form("novo_trabalho", clear_on_submit=True):
        titulo_secao("Identificação")
        titulo = st.text_input("Título *")
        col1, col2 = st.columns(2)
        autor = col1.text_input("Autor(a) *")
        orientador = col2.text_input("Orientador(a)")
        data = col1.date_input("Data de defesa", value=None, min_value=pd.Timestamp("1990-01-01"),
                               format="DD/MM/YYYY")
        uri = col2.text_input("Link do repositório (URI)")

        titulo_secao("Conteúdo")
        palavras = st.text_input("Palavras-chave (separadas por ponto e vírgula)")
        resumo = st.text_area("Resumo", height=150)
        abstract = st.text_area("Abstract (opcional)", height=100)

        titulo_secao("Classificação",
                     "Escolha quantas categorias quiser. Deixe um campo vazio para o sistema sugerir "
                     "(até 3 categorias). A classificação só fica “confirmada” se você preencher os dois.")
        tipos = st.multiselect("Tipo(s) de pesquisa", servicos.classificacao.categorias_tipo())
        assuntos = st.multiselect("Assunto(s)", servicos.classificacao.categorias_assunto())
        enviado = st.form_submit_button("Salvar no banco", type="primary", icon=":material/save:")

    if not enviado:
        return
    if not titulo.strip() or not autor.strip():
        st.error("Título e autor(a) são obrigatórios.")
        return
    resultado = servicos.trabalhos.cadastrar([NovoTrabalho(
        titulo=titulo, autor=autor, orientador=orientador, data=data, palavras_chave=palavras,
        resumo=resumo, abstract=abstract, uri=uri, tipos=tipos, assuntos=assuntos)])
    if resultado.novos:
        limpar_cache_dados()
        st.success("Trabalho adicionado. O painel já reflete a mudança.")
    else:
        st.warning("Já existe um trabalho com esse título e autor(a) no banco.")
