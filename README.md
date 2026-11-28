# cashflow-py
Gestão de despesa e receita pessoal.

Ajuda a acompanhar a evoluação da despesas pessoas, ajudando na educação financeira.

Projeto desenvolvido em python 3.10

```mermaid
erDiagram
    CATEGORIA ||--o{ TRANSACAO : classifica
    CATEGORIA {
        int id PK
        string nome
        string tipo "RECEITA ou DESPESA"
    }
    TRANSACAO {
        int id PK
        string descricao
        float valor
        date data
        int categoria_id FK
    }
```
