# cashflow-py

Sistema de gestão de despesas e receitas pessoais desenvolvido em **Python 3.14**. O projeto tem como objetivo auxiliar no acompanhamento da evolução financeira, promovendo a organização e a educação financeira por meio do controle de orçamentos e previsões.

Não sou consultor financeiro: o que segue são as referências mais usadas e o que eu faria com elas.

---

## Funcionalidades

- **Controle de Despesas e Receitas:** Registro detalhado com data de referência, data de movimento e status (`Pago/Recebido` ou `Previsto`).
- **Categorização Inteligente:** Classificação de gastos por categoria, natureza e forma de pagamento (Pix, Crédito, Boleto, etc.).
- **Gestão de Orçamento:** Definição de teto de gastos mensais e validade por categoria (incluindo metas para investimentos, reservas e quitação de dívidas).
- **Previsibilidade Financeira:** Separação entre lançamentos efetivados e previstos para projeção de fluxo de caixa.

![Dashboard cashflow-py](docs/images/dashboard.png)
![Dashboard cashflow-py](docs/images/dashboard_1.png)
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
│   └── arquitetura.md          # Decisões arquiteturais (ADR) e fluxogramas
├── src/
│   ├── __init__.py
│   ├── backend/                # Camada de API e persistência (FastAPI + SQLAlchemy)
│   │   ├── __init__.py
│   │   ├── database.py         # Conexão e sessão com o SQLite
│   │   ├── main.py             # Ponto de entrada e rotas CRUD da API
│   │   ├── models.py           # Modelos relacionais das tabelas
│   │   ├── schemas.py          # Contratos de validação (Pydantic)
│   │   └── seed.py             # Script de carga inicial de dados
│   └── frontend/               # Interface visual e dashboards (Streamlit)
│       ├── __init__.py
│       ├── api_client.py       # Cliente HTTP (httpx) para consumo da API
│       └── app.py              # Aplicação principal, gráficos e tabelas
├── tests/                      # Testes automatizados (Pytest)
│   ├── __init__.py
│   └── test_api.py             # Testes de integração do CRUD e validações
├── data/                       # Diretório local do SQLite (ignorado no Git)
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
   python -m src.backend.seed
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
- [X] Alertas de limite de orçamento por categoria
- [ ] Implementação de relatórios gráficos de evolução mensal
- [ ] Exportação de dados para CSV/Excel

---

## Licença

Este projeto está sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
