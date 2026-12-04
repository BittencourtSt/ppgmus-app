# Mapa da Produção PPGMUS

Painel e ferramenta de curadoria das dissertações do PPGMUS-UFRN (TCC, Sistemas para Internet, IFRN).

## Rodar
```
pip install -r requirements.txt
streamlit run app.py
```
Sem configuração usa SQLite local (`ppgmus.db`). Para PostgreSQL e senha de administração, crie
`.streamlit/secrets.toml`:
```
DATABASE_URL = "postgresql://usuario:senha@host:5432/banco"
ADMIN_PASSWORD = "uma-senha"
```
Depois use **Importar planilha** com `PPGMUS_dados_corrigidos.xlsx` (gerada pelo notebook).

## Testes
```
pip install -r requirements-dev.txt
python -m pytest
```
Arquitetura: veja `docs/ARQUITETURA.md`.
