"""Regras de negócio da classificação mista (sugestão automática + revisão humana)."""
from __future__ import annotations

import pandas as pd
from sqlalchemy import Engine

from ppgmus.classificacao.regras import ASSUNTOS, NAO_CLASSIFICADO, OUTRO, TIPOS
from ppgmus.dominio.texto import normalizar_lista
from ppgmus.modelos.tabelas import FACETA_ASSUNTO, FACETA_TIPO, SEM_SUGESTAO, STATUS_CONFIRMADO
from ppgmus.repositorios.trabalhos import (ClassificacaoRepositorio, SugestaoRepositorio,
                                           TrabalhoRepositorio)


class ClassificacaoServico:
    def __init__(self, engine: Engine):
        self.engine = engine

    @staticmethod
    def categorias_tipo() -> list[str]:
        return list(TIPOS) + [OUTRO]

    @staticmethod
    def categorias_assunto() -> list[str]:
        return list(ASSUNTOS) + [OUTRO]

    def confirmar_revisao(self, trabalho_id: int, tipos: list[str], assuntos: list[str]) -> None:
        """Grava a classificação revisada por uma pessoa e marca o trabalho como confirmado.
        Na revisão não há limite de categorias, e deixar uma faceta vazia é permitido."""
        tipos = [c for c in normalizar_lista(tipos) if c != NAO_CLASSIFICADO]
        assuntos = [c for c in normalizar_lista(assuntos) if c != NAO_CLASSIFICADO]
        with self.engine.begin() as conn:
            ClassificacaoRepositorio(conn).substituir(int(trabalho_id), tipos, assuntos)
            TrabalhoRepositorio(conn).atualizar_status(int(trabalho_id), STATUS_CONFIRMADO)

    def estatisticas_revisao(self) -> pd.DataFrame:
        """Compara, por faceta, a sugestão automática original com a classificação confirmada.

        Devolve uma linha por faceta (e uma para o trabalho inteiro) com: revisados, mantidos
        (a pessoa confirmou exatamente a sugestão), ajustados (mudou algo) e % mantidos.
        Só entram trabalhos confirmados cuja sugestão original foi guardada.
        """
        with self.engine.connect() as conn:
            trabalhos = TrabalhoRepositorio(conn).listar()
            atuais = ClassificacaoRepositorio(conn).listar()
            sugeridas = SugestaoRepositorio(conn).listar()
        confirmados = set(trabalhos.loc[trabalhos["status"] == STATUS_CONFIRMADO, "id"])

        def conjuntos(df, ignorar_marcador):
            saida: dict[tuple[int, str], set[str]] = {}
            for linha in df.itertuples():
                if linha.trabalho_id not in confirmados:
                    continue
                conjunto = saida.setdefault((linha.trabalho_id, linha.faceta), set())
                if not (ignorar_marcador and linha.categoria == SEM_SUGESTAO):
                    conjunto.add(linha.categoria)
            return saida

        sug = conjuntos(sugeridas, True)
        confirmado = conjuntos(atuais, False)
        resultado: dict[str, dict[int, bool]] = {"Tipo de pesquisa": {}, "Assunto": {}}
        rotulos = {FACETA_TIPO: "Tipo de pesquisa", FACETA_ASSUNTO: "Assunto"}
        for (tid, faceta), sugerido in sug.items():
            resultado[rotulos[faceta]][tid] = sugerido == confirmado.get((tid, faceta), set())
        # trabalho inteiro: só conta se as duas facetas tinham sugestão guardada
        ambos = set(resultado["Tipo de pesquisa"]) & set(resultado["Assunto"])
        resultado["Trabalho inteiro (as duas facetas)"] = {
            tid: resultado["Tipo de pesquisa"][tid] and resultado["Assunto"][tid] for tid in ambos}

        linhas = []
        for nome, por_trabalho in resultado.items():
            revisados = len(por_trabalho)
            mantidos = sum(por_trabalho.values())
            linhas.append({"Faceta": nome, "Revisados": revisados, "Mantidos": mantidos,
                           "Ajustados": revisados - mantidos,
                           "% mantidos": round(100 * mantidos / revisados, 1) if revisados else None})
        return pd.DataFrame(linhas)
