# Arquitetura

Aplicação Streamlit em camadas, em um único processo. Não há API HTTP: o "back" é a camada de
serviços e repositórios, e o "front" é a camada de interface. Cada camada só conhece a de baixo.

```
interface  ->  servicos  ->  repositorios  ->  banco (SQLite ou PostgreSQL)
                  |
                  +-> dominio, classificacao, analise (funções puras, sem Streamlit nem banco)
```

| Pasta | Responsabilidade |
|---|---|
| `app.py` | Ponto de entrada: configura a página e a navegação |
| `ppgmus/nucleo` | Configuração (variáveis e segredos) e criação do banco |
| `ppgmus/modelos` | Tabelas (SQLAlchemy Core) e objetos de transferência (dataclasses) |
| `ppgmus/dominio` | Limpeza e normalização de texto |
| `ppgmus/classificacao` | Esquema de categorias e sugestão automática |
| `ppgmus/repositorios` | Consultas e gravações (sem regra de negócio) |
| `ppgmus/servicos` | Regras de negócio e transações |
| `ppgmus/analise` | Contagens, filtros e textos explicativos |
| `ppgmus/interface` | Páginas, componentes, estilos e cache |
| `tests` | Testes por camada e de tela |

## Decisões
- Serviços recebem o `engine` e abrem a transação; repositórios recebem a `Connection`.
- Configuração vem de variáveis de ambiente ou `st.secrets` (`DATABASE_URL`, `ADMIN_PASSWORD`).
- Cache de leitura com `st.cache_data`; toda gravação chama `limpar_cache_dados()`.
