"""Regras de negócio do cadastro e da consulta de trabalhos."""
from __future__ import annotations

from datetime import date

import pandas as pd
from sqlalchemy import Engine

from ppgmus.classificacao.regras import NAO_CLASSIFICADO, sugerir
from ppgmus.dominio.texto import gerar_chave, limpar_palavras_chave, normalizar_lista, normalizar_valor
from ppgmus.modelos.esquemas import NovoTrabalho, ResultadoCadastro
from ppgmus.modelos.tabelas import (FACETA_ASSUNTO, FACETA_TIPO, SEM_SUGESTAO, STATUS_CONFIRMADO,
                                    STATUS_PENDENTE, STATUS_SUGERIDO)
from ppgmus.nucleo.configuracao import Configuracao
from ppgmus.repositorios.trabalhos import ClassificacaoRepositorio, SugestaoRepositorio, TrabalhoRepositorio

CAMPOS_TEXTO = ("titulo", "autor", "orientador", "palavras_chave", "resumo", "abstract", "uri", "citacao")


class TrabalhoServico:
    def __init__(self, engine: Engine, configuracao: Configuracao):
        self.engine = engine
        self.configuracao = configuracao

    # ------------------------------------------------------------------ escrita
    def cadastrar(self, novos: list[NovoTrabalho]) -> ResultadoCadastro:
        """Cadastra trabalhos novos e ignora os que já existem (mesmo título e autor).

        Faceta (tipo ou assunto) sem categorias recebe a sugestão automática, com até 3
        categorias. O trabalho só entra como `confirmado` quando uma pessoa informa as duas
        facetas; com sugestão vira `sugerido`, e sem nenhuma, `pendente`.
        """
        resultado = ResultadoCadastro()
        with self.engine.begin() as conn:
            trabalhos = TrabalhoRepositorio(conn)
            classificacoes = ClassificacaoRepositorio(conn)
            sugestoes = SugestaoRepositorio(conn)
            existentes = trabalhos.chaves_existentes()
            linhas_trabalhos: list[dict] = []
            classes_por_chave: dict[str, tuple[list[str], list[str]]] = {}
            sugeridas_por_chave: dict[str, dict[str, list[str]]] = {}

            for novo in novos:
                campos = {c: normalizar_valor(getattr(novo, c)) for c in CAMPOS_TEXTO}
                if not campos["titulo"]:
                    resultado.ignorados += 1
                    continue
                chave = gerar_chave(campos["titulo"], campos["autor"] or "")
                if chave in existentes:
                    resultado.ignorados += 1
                    continue

                campos["palavras_chave"] = limpar_palavras_chave(campos["palavras_chave"])
                data = normalizar_valor(novo.data)
                if isinstance(data, date) and data.year < self.configuracao.ano_minimo_valido:
                    data = None
                    resultado.datas_invalidas += 1

                tipos = self._sem_nao_classificado(novo.tipos)
                assuntos = self._sem_nao_classificado(novo.assuntos)
                if tipos and assuntos:
                    status = STATUS_CONFIRMADO
                else:
                    sug_tipos, sug_assuntos = sugerir(campos["titulo"], campos["resumo"],
                                                      campos["palavras_chave"])
                    # guarda a sugestão original só das facetas que a pessoa não informou
                    sugeridas_por_chave[chave] = {}
                    if not tipos:
                        sugeridas_por_chave[chave][FACETA_TIPO] = sug_tipos
                    if not assuntos:
                        sugeridas_por_chave[chave][FACETA_ASSUNTO] = sug_assuntos
                    tipos, assuntos = tipos or sug_tipos, assuntos or sug_assuntos
                    status = STATUS_SUGERIDO if (tipos or assuntos) else STATUS_PENDENTE

                linhas_trabalhos.append({**campos, "chave": chave, "data": data, "status": status})
                classes_por_chave[chave] = (tipos, assuntos)
                existentes.add(chave)
                resultado.novos += 1

            # Gravação em lote: uma viagem para os trabalhos e outra para as classificações.
            trabalhos.inserir_varios(linhas_trabalhos)
            ids = trabalhos.ids_por_chave()
            linhas_class = []
            for chave, (tipos, assuntos) in classes_por_chave.items():
                linhas_class += [{"trabalho_id": ids[chave], "faceta": FACETA_TIPO, "categoria": c} for c in tipos]
                linhas_class += [{"trabalho_id": ids[chave], "faceta": FACETA_ASSUNTO, "categoria": c}
                                 for c in assuntos]
            classificacoes.inserir_varias(linhas_class)
            linhas_sug = [
                {"trabalho_id": ids[chave], "faceta": faceta, "categoria": categoria}
                for chave, por_faceta in sugeridas_por_chave.items()
                for faceta, categorias in por_faceta.items()
                for categoria in (categorias or [SEM_SUGESTAO])
            ]
            sugestoes.inserir_varias(linhas_sug)
        return resultado

    @staticmethod
    def _sem_nao_classificado(categorias) -> list[str]:
        return [c for c in normalizar_lista(categorias) if c != NAO_CLASSIFICADO]

    # ------------------------------------------------------------------ leitura
    def listar(self) -> pd.DataFrame:
        """Um trabalho por linha. As colunas `tipos` e `assuntos` contêm LISTAS (vazias
        quando o trabalho ainda não tem classificação) e `ano` vem da data."""
        with self.engine.connect() as conn:
            df = TrabalhoRepositorio(conn).listar()
            cl = ClassificacaoRepositorio(conn).listar()
        for faceta, coluna in ((FACETA_TIPO, "tipos"), (FACETA_ASSUNTO, "assuntos")):
            por_trabalho = cl[cl["faceta"] == faceta].groupby("trabalho_id")["categoria"].apply(list)
            df[coluna] = df["id"].map(por_trabalho).map(lambda v: v if isinstance(v, list) else [])
        df["data"] = pd.to_datetime(df["data"], errors="coerce")
        df["ano"] = df["data"].dt.year
        return df
