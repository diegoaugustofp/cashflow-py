
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db


# Força o Pydantic a resolver todos os tipos no Python 3.14 antes de criar as rotas
schemas.CategoriaResponse.model_rebuild()
schemas.FormaPagamentoResponse.model_rebuild()
schemas.NaturezaResponse.model_rebuild()
schemas.TipoReceitaResponse.model_rebuild()
schemas.DespesaResponse.model_rebuild()
schemas.ReceitaResponse.model_rebuild()


# Cria todas as tabelas no SQLite caso ainda não existam
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="cashflow-py API",
    description="API REST para gestão de despesas, receitas e orçamento pessoal.",
    version="0.1.0",
)


@app.get("/", tags=["Status"])
def health_check():
    return {"status": "online", "projeto": "cashflow-py"}


# ==========================================
# ROTAS AUXILIARES (Categorias, Formas, Natureza, Tipos)
# ==========================================
@app.post("/categorias/", response_model=schemas.CategoriaResponse, tags=["Configurações"])
def criar_categoria(categoria: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    db_categoria = models.Categoria(**categoria.model_dump())
    db.add(db_categoria)
    db.commit()
    db.refresh(db_categoria)
    return db_categoria


@app.get("/categorias/", response_model=list[schemas.CategoriaResponse], tags=["Configurações"])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(models.Categoria).all()


@app.post("/formas-pagamento/", response_model=schemas.FormaPagamentoResponse, tags=["Configurações"])
def criar_forma_pagamento(forma: schemas.FormaPagamentoCreate, db: Session = Depends(get_db)):
    db_forma = models.FormaPagamento(**forma.model_dump())
    db.add(db_forma)
    db.commit()
    db.refresh(db_forma)
    return db_forma


@app.get("/formas-pagamento/", response_model=list[schemas.FormaPagamentoResponse], tags=["Configurações"])
def listar_formas_pagamento(db: Session = Depends(get_db)):
    return db.query(models.FormaPagamento).all()


@app.post("/naturezas/", response_model=schemas.NaturezaResponse, tags=["Configurações"])
def criar_natureza(natureza: schemas.NaturezaCreate, db: Session = Depends(get_db)):
    db_natureza = models.Natureza(**natureza.model_dump())
    db.add(db_natureza)
    db.commit()
    db.refresh(db_natureza)
    return db_natureza


@app.get("/naturezas/", response_model=list[schemas.NaturezaResponse], tags=["Configurações"])
def listar_naturezas(db: Session = Depends(get_db)):
    return db.query(models.Natureza).all()


@app.post("/tipos-receita/", response_model=schemas.TipoReceitaResponse, tags=["Configurações"])
def criar_tipo_receita(tipo: schemas.TipoReceitaCreate, db: Session = Depends(get_db)):
    db_tipo = models.TipoReceita(**tipo.model_dump())
    db.add(db_tipo)
    db.commit()
    db.refresh(db_tipo)
    return db_tipo


@app.get("/tipos-receita/", response_model=list[schemas.TipoReceitaResponse], tags=["Configurações"])
def listar_tipos_receita(db: Session = Depends(get_db)):
    return db.query(models.TipoReceita).all()


# ==========================================
# MOVIMENTAÇÕES (Despesas e Receitas)
# ==========================================
@app.post("/despesas/", response_model=schemas.DespesaResponse, tags=["Despesas"])
def criar_despesa(despesa: schemas.DespesaCreate, db: Session = Depends(get_db)):
    db_despesa = models.Despesa(**despesa.model_dump())
    db.add(db_despesa)
    db.commit()
    db.refresh(db_despesa)
    return db_despesa


@app.get("/despesas/", response_model=list[schemas.DespesaResponse], tags=["Despesas"])
def listar_despesas(db: Session = Depends(get_db)):
    return db.query(models.Despesa).all()


@app.post("/receitas/", response_model=schemas.ReceitaResponse, tags=["Receitas"])
def criar_receita(receita: schemas.ReceitaCreate, db: Session = Depends(get_db)):
    db_receita = models.Receita(**receita.model_dump())
    db.add(db_receita)
    db.commit()
    db.refresh(db_receita)
    return db_receita


@app.get("/receitas/", response_model=list[schemas.ReceitaResponse], tags=["Receitas"])
def listar_receitas(db: Session = Depends(get_db)):
    return db.query(models.Receita).all()
