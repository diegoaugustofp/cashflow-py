# cashflow-py

Sistema de gestão de despesas e receitas pessoais desenvolvido em **Python 3.10**. O projeto tem como objetivo auxiliar no acompanhamento da evolução financeira, promovendo a organização e a educação financeira por meio do controle de orçamentos e previsões.

---

## Funcionalidades

- **Controle de Despesas e Receitas:** Registro detalhado com data de referência, data de movimento e status (`Pago/Recebido` ou `Previsto`).
- **Categorização Inteligente:** Classificação de gastos por categoria, natureza e forma de pagamento (Pix, Crédito, Boleto, etc.).
- **Gestão de Orçamento:** Definição de teto de gastos mensais e validade por categoria (incluindo metas para investimentos, reservas e quitação de dívidas).
- **Previsibilidade Financeira:** Separação entre lançamentos efetivados e previstos para projeção de fluxo de caixa.

---

## Tecnologias Utilizadas

- **Linguagem:** Python 3.14
- **Banco de Dados:** *SQLite*
- **Bibliotecas Principais:** *Pandas, SQLAlchemy, FastAPI, Streamlit e Pytest*
- [Arquitetura do Sistema](docs/arquitetura.md).


---

## Estrutura do projeto
```
cashflow-py/
├── docs/
│   ├── arquitetura.md          # Suas decisões técnicas (ADR) e diagramas
│   └── diagrama-er.mmd         # Arquivo opcional com o Mermaid isolado
├── src/
│   ├── backend/                # Toda a lógica da API (FastAPI)
│   │   ├── __init__.py
│   │   ├── main.py             # Ponto de entrada da API FastAPI
│   │   ├── database.py         # Conexão e sessão com o SQLite
│   │   ├── models.py           # Tabelas do banco (SQLAlchemy / SQLModel)
│   │   ├── schemas.py          # Validação de dados de entrada/saída (Pydantic)
│   │   ├── crud.py             # Funções de leitura e escrita no banco
│   │   └── routers/            # Rotas separadas por domínio
│   │       ├── __init__.py
│   │       ├── despesas.py
│   │       ├── receitas.py
│   │       └── categorias.py
│   └── frontend/               # Interface visual (Streamlit)
│       ├── app.py              # Página principal / Dashboard
│       ├── api_client.py       # Funções que chamam os endpoints do FastAPI
│       └── pages/              # Subpáginas automáticas do Streamlit
│           ├── 1_Despesas.py
│           ├── 2_Receitas.py
│           └── 3_Configuracoes.py
├── tests/                      # Testes automatizados (Pytest)
│   └── test_despesas.py
├── data/                       # Pasta ignorada no Git para salvar o arquivo .db
│   └── .gitkeep
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
``` 


## Modelagem do Banco de Dados

Abaixo está o Diagrama Entidade-Relacionamento (DER) que estrutura a base de dados da aplicação:

```mermaid
erDiagram
    CATEGORIA ||--o{ DESPESAS : classifica
    CATEGORIA {
        int id PK
        string nome
        decimal orcamento_mensal
        string tipo "Dívida, Investimento, Reserva, Vazio"
        date validade
    }
    FORMA_PAGAMENTO ||--o{ DESPESAS : classifica
    FORMA_PAGAMENTO {
        int id PK
        string nome
        string tipo "Pix, Crédito, Boleto, etc"
    }
    NATUREZA ||--o{ DESPESAS : classifica
    NATUREZA {
        int id PK
        string nome
    }
    DESPESAS {
        int id PK
        date data_referencia
        date data_movimento
        string descricao
        int categoria_id FK
        int forma_pagamento_id FK 
        decimal valor
        string observacao
        string status "Pago ou Previsto"
        int natureza_id FK        
    }
    
    TIPO_RECEITA ||--o{ RECEITAS : classifica
    TIPO_RECEITA {
        int id PK
        string nome
        string tipo "Salário, Renda Extra, 13° Salário, etc"
    }
    RECEITAS {
        int id PK
        date data_referencia
        date data_movimento
        string descricao
        int tipo_receita_id FK 
        decimal valor
        string observacao
        string status "Recebido ou Previsto"    
    }
```

---

## Como Executar o Projeto

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/diegoaugustofp/cashflow-py
   cd cashflow-py
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/macOS:
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Inicialize o banco de dados**
   ```bash
   uvicorn src.backend.main:app --reload
   ```

5. **Execute a aplicação:**

   Para executar o backend
      ```bash
      uvicorn src.backend.main:app --reload
      ```
   
   Para executar o frontend
      ```bash
      streamlit run src/frontend/app.py
      ```

6. **Execução dos testes**
   ```bash
   pytest -v
   ```
   

---

## Próximos Passos (Roadmap)

- [X] Implementação do bando de dados
- [X] Implementação do back end
- [X] Implementação do front end
- [ ] Implementação de relatórios gráficos de evolução mensal
- [ ] Exportação de dados para CSV/Excel
- [ ] Alertas de limite de orçamento por categoria

---

## Licença

Este projeto está sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
