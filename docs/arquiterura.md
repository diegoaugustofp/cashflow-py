# Arquitetura do Sistema — cashflow-py

Este documento registra as decisões arquiteturais, a estrutura de componentes e o fluxo de dados do projeto.

---

## 1. Visão Geral da Arquitetura

O sistema adota uma **arquitetura cliente-servidor desacoplada**, dividida em duas camadas principais:

1. **Backend (API REST):** Responsável pela persistência de dados, regras de negócio, cálculos financeiros e validação de esquemas.
2. **Frontend (Interface Web):** Responsável exclusivamente pela visualização de dados, gráficos interativos e captura de inputs do usuário, comunicando-se com o backend via protocolo HTTP/JSON.

```mermaid
flowchart LR
    Usuario((Usuário)) <-->|Interage| Frontend[Frontend: Streamlit]
    Frontend <-->|HTTP / JSON| Backend[Backend: FastAPI]
    Backend <-->|ORM| DB[(Banco de Dados: SQLite)]
```

---

## 2. Decisões Técnicas (Stack)

### Banco de Dados: SQLite
* **Contexto:** Necessidade de armazenar dados relacionais (despesas, receitas, categorias e orçamentos) de forma persistente.
* **Decisão:** Utilizar **SQLite** aliado a um ORM (**SQLAlchemy** ou **SQLModel**).
* **Justificativa:** Por ser uma aplicação de uso pessoal/portfólio, o SQLite elimina a necessidade de configurar servidores externos ou containers para rodar o projeto localmente, mantendo a integridade relacional e facilitando a portabilidade.

### Backend: FastAPI
* **Contexto:** Necessidade de isolar as regras de negócio da interface visual e garantir a integridade dos dados financeiros.
* **Decisão:** Construir uma API RESTful utilizando **FastAPI**.
* **Justificativa:** Alta performance, validação automática de tipos e regras via **Pydantic**, e geração nativa de documentação interativa (Swagger UI), permitindo testar os endpoints independentemente da interface.

### Frontend: Streamlit
* **Contexto:** Necessidade de uma interface amigável para lançamento rápido de movimentações e análise visual de evolução de gastos.
* **Decisão:** Desenvolver a camada de apresentação em **Streamlit**.
* **Justificativa:** Permite construir dashboards interativos e formulários inteiramente em Python, acelerando o desenvolvimento da interface sem exigir conhecimento em frameworks frontend JavaScript.

---

## 3. Fluxo de Execução Local

Como a aplicação é dividida em dois serviços, a execução ocorre em dois processos paralelos:
1. O servidor **Uvicorn** sobe a API FastAPI (ex: `http://localhost:8000`).
2. O servidor **Streamlit** sobe a interface web (ex: `http://localhost:8501`), que realiza chamadas para a URL da API.

## 4. Conventional Commits


Tabela Rápida de Referência 


|Prefixo	|Quando usar	                                            |Exemplo no seu projeto|
|-----------|-----------------------------------------------------------|--------------------------------------------------------|
|feat:	    |Nova funcionalidade ou arquivo de código principal	        |feat: cria modelos de despesas e receitas no sqlalchemy|
|fix:	    |Correção de algum bug ou erro no código	                |fix: corrige relacionamento entre receitas e tipo_receita|
|docs:	    |Alterações apenas em documentação (README, arquitetura.md)	|docs: atualiza diagrama er e decisoes de arquitetura|
|chore:	    |Manutenção, .gitignore, pastas, renomeação	                |chore: configura gitignore e estrutura inicial|
|build:	    |Dependências (requirements.txt) ou ferramentas de build	|build: adiciona fastapi, sqlalchemy e streamlit|
|refactor:	|Melhoria no código sem mudar o comportamento	            |refactor: padroniza nomes das colunas para snake_case|
|test:	    |Criação ou ajuste de testes automatizados (pytest)	        |test: adiciona testes unitarios para criacao de despesas|
