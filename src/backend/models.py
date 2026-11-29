from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship
from .database import Base


class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    orcamento_mensal = Column(Numeric(10, 2), default=0.00)
    tipo = Column(String(50), nullable=True)  # Dívida, Investimento, Reserva, Vazio
    validade = Column(Date, nullable=True)

    despesas = relationship("Despesa", back_populates="categoria")


class FormaPagamento(Base):
    __tablename__ = "formas_pagamento"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    tipo = Column(String(50), nullable=False)  # Pix, Crédito, Boleto, etc.

    despesas = relationship("Despesa", back_populates="forma_pagamento")


class Natureza(Base):
    __tablename__ = "naturezas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)

    despesas = relationship("Despesa", back_populates="natureza")


class Despesa(Base):
    __tablename__ = "despesas"

    id = Column(Integer, primary_key=True, index=True)
    data_referencia = Column(Date, nullable=False, index=True)
    data_movimento = Column(Date, nullable=False)
    descricao = Column(String(255), nullable=False)
    valor = Column(Numeric(10, 2), nullable=False)
    observacao = Column(String(500), nullable=True)
    status = Column(String(20), nullable=False, default="Previsto")  # Pago ou Previsto

    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=False)
    forma_pagamento_id = Column(Integer, ForeignKey("formas_pagamento.id"), nullable=False)
    natureza_id = Column(Integer, ForeignKey("naturezas.id"), nullable=False)

    categoria = relationship("Categoria", back_populates="despesas")
    forma_pagamento = relationship("FormaPagamento", back_populates="despesas")
    natureza = relationship("Natureza", back_populates="despesas")


class TipoReceita(Base):
    __tablename__ = "tipos_receita"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    tipo = Column(String(50), nullable=False)  # Salário, Renda Extra, 13º Salário, etc.

    receitas = relationship("Receita", back_populates="tipo_receita")


class Receita(Base):
    __tablename__ = "receitas"

    id = Column(Integer, primary_key=True, index=True)
    data_referencia = Column(Date, nullable=False, index=True)
    data_movimento = Column(Date, nullable=False)
    descricao = Column(String(255), nullable=False)
    valor = Column(Numeric(10, 2), nullable=False)
    observacao = Column(String(500), nullable=True)
    status = Column(String(20), nullable=False, default="Previsto")  # Recebido ou Previsto

    tipo_receita_id = Column(Integer, ForeignKey("tipos_receita.id"), nullable=False)

    tipo_receita = relationship("TipoReceita", back_populates="receitas")
