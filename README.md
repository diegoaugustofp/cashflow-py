# cashflow-py
Gestão de despesa e receita pessoal.

Ajuda a acompanhar a evoluação da despesas pessoas, ajudando na educação financeira.

Projeto desenvolvido em python 3.10

```mermaid
erDiagram
    CATEGORIA ||--o{ DESPESAS : classifica
    CATEGORIA {
        int id PK
        string nome
        double orçamento_mensal
        string tipo "Dívida, Investimento, Reseva, Divida, 'Vazio'"
        date validade
    }
    FORMA_PAGAMENTO ||--o{ DESPESAS : classifica
    FORMA-PAGAMENTO {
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
        date dataReferencia
        date dataMovimento
        string descricao
        int categoria_id FK
        int forma_pagamento_id FK 
        float valor
        string observacao
        string status "Pago ou Previsto"
        int natureza_id FK        
    }
    
    TIPO_RECEITA ||--o{ RECEITAS : classifica
    FORMA-PAGAMENTO {
        int id PK
        string nome
        string tipo "Salário, Renda Exta, 13° Salário, etc"
    }
    RECEITAS {
        int id PK
        date dataReferencia
        date dataMovimento
        string descricao
        int tipo_receitas_id FK 
        float valor
        string observacao
        string status "Recebido ou Previsto"    
    }
```
