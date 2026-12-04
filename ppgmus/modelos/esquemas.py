"""Objetos de transferência de dados entre as camadas (sem lógica, só dados)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class NovoTrabalho:
    """Um trabalho a cadastrar. `tipos` e `assuntos` são opcionais: faceta vazia recebe
    sugestão automática."""
    titulo: str
    autor: str | None = None
    orientador: str | None = None
    data: date | None = None
    palavras_chave: str | None = None
    resumo: str | None = None
    abstract: str | None = None
    uri: str | None = None
    citacao: str | None = None
    tipos: list[str] = field(default_factory=list)
    assuntos: list[str] = field(default_factory=list)


@dataclass
class ResultadoCadastro:
    novos: int = 0
    ignorados: int = 0          # já existiam (mesmo título e autor) ou sem título
    datas_invalidas: int = 0    # datas anteriores ao ano mínimo, deixadas em branco


@dataclass
class ResultadoImportacao(ResultadoCadastro):
    linhas_deslocadas: list[str] = field(default_factory=list)  # títulos das linhas puladas


@dataclass
class Filtros:
    """Filtros do painel. Valores vazios significam "sem filtro"."""
    periodo: tuple[int, int] | None = None
    orientadores: list[str] = field(default_factory=list)
    assuntos: list[str] = field(default_factory=list)
    tipos: list[str] = field(default_factory=list)
    so_confirmados: bool = False
