from datetime import date
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

# ==========================================
# CATEGORIA
# ==========================================
class CategoriaBase (BaseModel):
    nome: str = Field(...,min_length=1,max_length=100)
    orcamento_mensal: Decimal = Field(default=Decimal("0.00"),ge=0)
    tipo: Optional[str] = Field(default=None, max_length=50)
    validade: Optional[date] = None

class CategoriaCreate(CategoriaBase):
    pass


class CategoriaResponse(CategoriaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# FORMA DE PAGAMENTO
# ==========================================
class FormaPagamentoBase(BaseModel):
    nome: str = Field(..., max_length=100)
    tipo: str = Field(..., max_length=50)


class FormaPagamentoCreate(FormaPagamentoBase):
    pass


class FormaPagamentoResponse(FormaPagamentoBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# NATUREZA
# ==========================================
class NaturezaBase(BaseModel):
    nome: str = Field(..., max_length=100)


class NaturezaCreate(NaturezaBase):
    pass


class NaturezaResponse(NaturezaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# TIPO DE RECEITA
# ==========================================
class TipoReceitaBase(BaseModel):
    nome: str = Field(..., max_length=100)
    tipo: str = Field(..., max_length=50)


class TipoReceitaCreate(TipoReceitaBase):
    pass


class TipoReceitaResponse(TipoReceitaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# DESPESAS
# ==========================================
class DespesaBase(BaseModel):
    data_referencia: date
    data_movimento: date
    descricao: str = Field(..., max_length=255)
    valor: Decimal = Field(..., gt=0, description="Valor deve ser maior que zero")
    observacao: Optional[str] = Field(default=None, max_length=500)
    status: Literal["Pago", "Previsto"] = "Previsto"
    categoria_id: int
    forma_pagamento_id: int
    natureza_id: int


class DespesaCreate(DespesaBase):
    pass


class DespesaResponse(DespesaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# RECEITAS
# ==========================================
class ReceitaBase(BaseModel):
    data_referencia: date
    data_movimento: date
    descricao: str = Field(..., max_length=255)
    valor: Decimal = Field(..., gt=0, description="Valor deve ser maior que zero")
    observacao: Optional[str] = Field(default=None, max_length=500)
    status: Literal["Recebido", "Previsto"] = "Previsto"
    tipo_receita_id: int


class ReceitaCreate(ReceitaBase):
    pass


class ReceitaResponse(ReceitaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE ATUALIZAÇÃO (PUT / PATCH)
# ==========================================
class DespesaUpdate(BaseModel):
    data_referencia: Optional[date] = None
    data_movimento: Optional[date] = None
    descricao: Optional[str] = Field(default=None, max_length=255)
    valor: Optional[Decimal] = Field(default=None, gt=0)
    observacao: Optional[str] = Field(default=None, max_length=500)
    status: Optional[Literal["Pago", "Previsto"]] = None
    categoria_id: Optional[int] = None
    forma_pagamento_id: Optional[int] = None
    natureza_id: Optional[int] = None

class ReceitaUpdate(BaseModel):
    data_referencia: Optional[date] = None
    data_movimento: Optional[date] = None
    descricao: Optional[str] = Field(default=None, max_length=255)
    valor: Optional[Decimal] = Field(default=None, gt=0)
    observacao: Optional[str] = Field(default=None, max_length=500)
    status: Optional[Literal["Recebido", "Previsto"]] = None
    tipo_receita_id: Optional[int] = None