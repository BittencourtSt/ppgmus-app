"""Tabelas do banco de dados (SQLAlchemy Core).

`trabalhos` guarda os dados de cada dissertação. `classificacoes` guarda, em linhas
separadas, os TIPOS DE PESQUISA e os ASSUNTOS de cada trabalho: um trabalho pode ter
vários de cada, sem categoria principal.

    trabalho_id | faceta  | categoria
    12          | assunto | Educação musical e pedagogia
    12          | assunto | Inclusão e acessibilidade
    12          | tipo    | Estudo de caso
"""
from sqlalchemy import (Column, Date, ForeignKey, Integer, MetaData, String, Table, Text,
                        UniqueConstraint)

metadata = MetaData()

FACETA_TIPO = "tipo"
FACETA_ASSUNTO = "assunto"

STATUS_PENDENTE = "pendente"      # sem sugestão automática
STATUS_SUGERIDO = "sugerido"      # sugerido pelo código, ainda não revisado
STATUS_CONFIRMADO = "confirmado"  # revisado por uma pessoa

trabalhos = Table(
    "trabalhos",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("chave", String(64), unique=True, nullable=False),  # evita duplicatas
    Column("titulo", Text, nullable=False),
    Column("autor", Text),
    Column("orientador", Text),
    Column("data", Date),
    Column("palavras_chave", Text),
    Column("resumo", Text),
    Column("abstract", Text),
    Column("uri", Text),
    Column("citacao", Text),
    Column("status", String(20), nullable=False, default=STATUS_PENDENTE),
)

classificacoes = Table(
    "classificacoes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("trabalho_id", Integer, ForeignKey("trabalhos.id", ondelete="CASCADE"),
           nullable=False, index=True),
    Column("faceta", String(10), nullable=False),      # "tipo" ou "assunto"
    Column("categoria", String(120), nullable=False),
    UniqueConstraint("trabalho_id", "faceta", "categoria"),
)

# Sugestão automática ORIGINAL de cada trabalho, guardada para medir quanto a revisão humana
# precisou mudar. `classificacoes` é sobrescrita na revisão; esta tabela nunca é alterada.
# Faceta que passou pela sugestão sem receber nenhuma categoria guarda SEM_SUGESTAO.
SEM_SUGESTAO = "(sem sugestão)"

sugestoes = Table(
    "sugestoes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("trabalho_id", Integer, ForeignKey("trabalhos.id", ondelete="CASCADE"),
           nullable=False, index=True),
    Column("faceta", String(10), nullable=False),
    Column("categoria", String(120), nullable=False),
    UniqueConstraint("trabalho_id", "faceta", "categoria"),
)
