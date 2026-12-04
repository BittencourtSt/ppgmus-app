"""Funções puras de limpeza de texto e de nomes. Não dependem de banco nem de interface."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import Counter
from datetime import date

import pandas as pd

# "-" sozinho é o marcador de "campo sem texto" usado na planilha corrigida pelo notebook.
MARCADOR_AUSENTE = "-"


def sem_acentos(texto) -> str:
    """Minúsculas e sem acentos (None vira texto vazio)."""
    if texto is None:
        return ""
    t = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def normalizar_valor(valor):
    """Prepara um valor vindo de planilha ou formulário para gravar no banco.

    Vazio, NaN e o marcador "-" viram None; textos são aparados; datas do pandas viram
    `date`.
    """
    if valor is None or (not isinstance(valor, str) and pd.isna(valor)):
        return None
    if isinstance(valor, pd.Timestamp):
        return valor.date()
    if isinstance(valor, str):
        valor = valor.strip()
        return None if valor in ("", MARCADOR_AUSENTE) else valor
    return valor


def gerar_chave(titulo: str, autor: str) -> str:
    """Chave de unicidade: mesmo título e mesmo autor (sem acento, caixa ou espaços extras)
    são o mesmo trabalho."""
    base = re.sub(r"\s+", " ", f"{sem_acentos(titulo)}|{sem_acentos(autor)}").strip()
    return hashlib.sha1(base.encode("utf-8")).hexdigest()


def formatar_nome(nome) -> str | None:
    """'Sobrenome, Nome' -> 'Nome Sobrenome', sem espaços, tabs ou quebras de linha sobrando."""
    if not isinstance(nome, str) or not nome.strip():
        return None
    s = re.sub(r"\s+", " ", nome).strip()
    if "," in s:
        sobrenome, resto = s.split(",", 1)
        s = f"{resto.strip()} {sobrenome.strip()}"
    return s


def unificar_variantes(serie: pd.Series) -> pd.Series:
    """Junta nomes que só diferem por acento ou caixa (ex.: Nobrega e Nóbrega), usando a
    grafia mais frequente e, em empate, a que tem mais acentos."""
    grupos: dict[str, Counter] = {}
    for nome in serie.dropna():
        grupos.setdefault(sem_acentos(nome), Counter())[nome] += 1

    def melhor(contador: Counter) -> str:
        return max(contador.items(),
                   key=lambda kv: (kv[1], sum(ord(c) > 127 for c in kv[0])))[0]

    mapa = {chave: melhor(c) for chave, c in grupos.items()}
    return serie.map(lambda n: mapa.get(sem_acentos(n)) if isinstance(n, str) else n)


def limpar_palavras_chave(valor) -> str | None:
    """Separa por ponto e vírgula, tab, quebra de linha ou espaços duplos."""
    if not isinstance(valor, str) or not valor.strip():
        return None
    partes = [p.strip() for p in re.split(r"\s{2,}|;|\t|\n", valor) if p.strip()]
    return "; ".join(partes)


def normalizar_lista(valores) -> list[str]:
    """Lista de categorias sem vazios nem repetidos, mantendo a ordem."""
    if not valores:
        return []
    vistas: set[str] = set()
    saida: list[str] = []
    for item in valores:
        item = str(item).strip()
        if item and item not in vistas:
            vistas.add(item)
            saida.append(item)
    return saida


def e_data(valor) -> bool:
    return isinstance(valor, (date, pd.Timestamp))
