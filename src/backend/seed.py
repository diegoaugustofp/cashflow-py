from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session

from .database import SessionLocal, engine
from . import models

# Garante que as tabelas existam antes de inserir os dados
models.Base.metadata.create_all(bind=engine)


def popular_banco():
    db: Session = SessionLocal()

    try:
        # 1. CATEGORIAS INICIAIS
        categorias_iniciais = [
            {"nome": "Moradia", "orcamento_mensal": Decimal("2500.00"), "tipo": "Vazio"},
            {"nome": "Alimentação", "orcamento_mensal": Decimal("1200.00"), "tipo": "Vazio"},
            {"nome": "Transporte", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Saúde", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Educação", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Lazer", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Assinaturas", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Cartão / Dívida", "orcamento_mensal": Decimal("600.00"), "tipo": "Dívida"},
            {"nome": "Vestuário", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Imprevistos", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Investimentos", "orcamento_mensal": Decimal("600.00"), "tipo": "Investimento"},
            {"nome": "Outros", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Manutenção (Casa, Carro)", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Taxa (IPTU,IPVA,Multas, etc)", "orcamento_mensal": Decimal("600.00"), "tipo": "Vazio"},
            {"nome": "Consórcio", "orcamento_mensal": Decimal("600.00"), "tipo": "Dívida"},
            {"nome": "Reserva de Emergência", "orcamento_mensal": Decimal("1000.00"), "tipo": "Reserva"},
            {"nome": "Ações e FIIs", "orcamento_mensal": Decimal("800.00"), "tipo": "Investimento"},
            {"nome": "Financiamento Lote", "orcamento_mensal": Decimal("900.00"), "tipo": "Dívida", "validade": date(2028, 12, 31)},
        ]

        # Só popula tabela vazia: não recria o que o usuário renomeou ou excluiu
        if db.query(models.Categoria).count() == 0:
            for cat_data in categorias_iniciais:
                db.add(models.Categoria(**cat_data))

        # 2. FORMAS DE PAGAMENTO INICIAIS
        formas_iniciais = [
            {"nome": "Pix", "tipo": "Pix"},
            {"nome": "Cartão de Crédito", "tipo": "Crédito"},
            {"nome": "Boleto Bancário", "tipo": "Boleto"},
            {"nome": "Débito Automático", "tipo": "Débito"},
            {"nome": "Dinheiro", "tipo": "Dinheiro"},
            {"nome": "Transferência", "tipo": "Transferência"},
        ]


        # Só popula tabela vazia: não recria o que o usuário renomeou ou excluiu
        if db.query(models.FormaPagamento).count() == 0:
            for forma_data in formas_iniciais:
                db.add(models.FormaPagamento(**forma_data))

        # 3. NATUREZAS INICIAIS
        naturezas_iniciais = [
            {"nome": "Fixa"},
            {"nome": "Variável"},
            {"nome": "Pontual"},
        ]

        # Só popula tabela vazia: não recria o que o usuário renomeou ou excluiu
        if db.query(models.Natureza).count() == 0:
            for nat_data in naturezas_iniciais:
                db.add(models.Natureza(**nat_data))

        # 4. TIPOS DE RECEITA INICIAIS
        tipos_receita_iniciais = [
            {"nome": "Salário Mensal", "tipo": "Salário"},
            {"nome": "Freelance / Projetos", "tipo": "Freelance"},
            {"nome": "Renda Extra", "tipo": "Renda Extra"},
            {"nome": "13º Salário", "tipo": "13º Salário"},
            {"nome": "Dividendos", "tipo": "Investimentos"},
            {"nome": "Reembolso", "tipo": "Reembolso"},
            {"nome": "Férias", "tipo": "Férias"},
            {"nome": "Outros", "tipo": "Outros"},
        ]


        # Só popula tabela vazia: não recria o que o usuário renomeou ou excluiu
        if db.query(models.TipoReceita).count() == 0:
            for tipo_data in tipos_receita_iniciais:
                db.add(models.TipoReceita(**tipo_data))

        # Salva todas as alterações no SQLite
        db.commit()
        print("✅ Banco de dados populado com sucesso!")

    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao popular o banco: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    popular_banco()
