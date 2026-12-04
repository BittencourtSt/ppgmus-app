"""Camada de serviços: as regras de negócio. Usa os repositórios e não conhece a interface."""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import Engine

from ppgmus.nucleo.banco import criar_engine
from ppgmus.nucleo.configuracao import Configuracao, carregar_configuracao
from ppgmus.servicos.classificacao import ClassificacaoServico
from ppgmus.servicos.importacao import ImportacaoServico
from ppgmus.servicos.trabalhos import TrabalhoServico


@dataclass
class Servicos:
    """Conjunto de serviços prontos para uso pela interface."""
    configuracao: Configuracao
    trabalhos: TrabalhoServico
    importacao: ImportacaoServico
    classificacao: ClassificacaoServico


def construir_servicos(configuracao: Configuracao | None = None, engine: Engine | None = None) -> Servicos:
    """Monta os serviços. Os testes passam uma configuração e um engine próprios."""
    configuracao = configuracao or carregar_configuracao()
    engine = engine or criar_engine(configuracao.database_url)
    trabalhos = TrabalhoServico(engine, configuracao)
    return Servicos(
        configuracao=configuracao,
        trabalhos=trabalhos,
        importacao=ImportacaoServico(trabalhos),
        classificacao=ClassificacaoServico(engine),
    )
