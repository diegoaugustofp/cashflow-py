from typing import Optional
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import extract
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db

# Garante que os modelos Pydantic estejam compilados no Python 3.14
schemas.CategoriaResponse.model_rebuild()
schemas.FormaPagamentoResponse.model_rebuild()
schemas.NaturezaResponse.model_rebuild()
schemas.TipoReceitaResponse.model_rebuild()
schemas.DespesaResponse.model_rebuild()
schemas.ReceitaResponse.model_rebuild()
schemas.DespesaUpdate.model_rebuild()
schemas.ReceitaUpdate.model_rebuild()

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="cashflow-py API",
    description="API REST para gestão de despesas, receitas e orçamento pessoal.",
    version="0.2.0",
)


@app.get("/", tags=["Status"])
def health_check():
    return {"status": "online", "projeto": "cashflow-py"}


# ==========================================
# ROTAS AUXILIARES (Categorias, Formas, Natureza, Tipos)
# ==========================================
def _salvar_categoria(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Já existe uma categoria com esse nome")


@app.post("/categorias/", response_model=schemas.CategoriaResponse, tags=["Configurações"])
def criar_categoria(categoria: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    db_categoria = models.Categoria(**categoria.model_dump())
    db.add(db_categoria)
    _salvar_categoria(db)
    db.refresh(db_categoria)
    return db_categoria


@app.get("/categorias/", response_model=list[schemas.CategoriaResponse], tags=["Configurações"])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(models.Categoria).all()


@app.put("/categorias/{categoria_id}", response_model=schemas.CategoriaResponse, tags=["Configurações"])
def atualizar_categoria(categoria_id: int, categoria: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    db_categoria = db.query(models.Categoria).filter(models.Categoria.id == categoria_id).first()
    if not db_categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    for campo, valor in categoria.model_dump().items():
        setattr(db_categoria, campo, valor)
    _salvar_categoria(db)
    db.refresh(db_categoria)
    return db_categoria


@app.delete("/categorias/{categoria_id}", tags=["Configurações"])
def deletar_categoria(categoria_id: int, db: Session = Depends(get_db)):
    db_categoria = db.query(models.Categoria).filter(models.Categoria.id == categoria_id).first()
    if not db_categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    if db_categoria.despesas:
        raise HTTPException(status_code=409, detail="Categoria com despesas lançadas não pode ser excluída")
    db.delete(db_categoria)
    db.commit()
    return {"mensagem": "Categoria removida com sucesso"}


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
# DESPESAS (CRUD Completo + Filtro por Mês/Ano)
# ==========================================
@app.post("/despesas/", response_model=schemas.DespesaResponse, tags=["Despesas"])
def criar_despesa(despesa: schemas.DespesaCreate, db: Session = Depends(get_db)):
    db_despesa = models.Despesa(**despesa.model_dump())
    db.add(db_despesa)
    db.commit()
    db.refresh(db_despesa)
    return db_despesa


@app.get("/despesas/", response_model=list[schemas.DespesaResponse], tags=["Despesas"])
def listar_despesas(
    mes: Optional[int] = Query(default=None, ge=1, le=12, description="Filtrar pelo mês de referência (1-12)"),
    ano: Optional[int] = Query(default=None, ge=2000, le=2100, description="Filtrar pelo ano de referência"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Despesa)
    if mes:
        query = query.filter(extract("month", models.Despesa.data_referencia) == mes)
    if ano:
        query = query.filter(extract("year", models.Despesa.data_referencia) == ano)
    return query.all()


@app.get("/despesas/{despesa_id}", response_model=schemas.DespesaResponse, tags=["Despesas"])
def buscar_despesa(despesa_id: int, db: Session = Depends(get_db)):
    db_despesa = db.query(models.Despesa).filter(models.Despesa.id == despesa_id).first()
    if not db_despesa:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    return db_despesa


@app.put("/despesas/{despesa_id}", response_model=schemas.DespesaResponse, tags=["Despesas"])
def atualizar_despesa(despesa_id: int, despesa_atualizada: schemas.DespesaUpdate, db: Session = Depends(get_db)):
    db_despesa = db.query(models.Despesa).filter(models.Despesa.id == despesa_id).first()
    if not db_despesa:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")

    # exclude_unset=True atualiza apenas os campos que foram realmente enviados na requisição
    dados_atualizacao = despesa_atualizada.model_dump(exclude_unset=True)
    for campo, valor in dados_atualizacao.items():
        setattr(db_despesa, campo, valor)

    db.commit()
    db.refresh(db_despesa)
    return db_despesa


@app.delete("/despesas/{despesa_id}", tags=["Despesas"])
def deletar_despesa(despesa_id: int, db: Session = Depends(get_db)):
    db_despesa = db.query(models.Despesa).filter(models.Despesa.id == despesa_id).first()
    if not db_despesa:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    db.delete(db_despesa)
    db.commit()
    return {"mensagem": "Despesa removida com sucesso"}


# ==========================================
# RECEITAS (CRUD Completo + Filtro por Mês/Ano)
# ==========================================
@app.post("/receitas/", response_model=schemas.ReceitaResponse, tags=["Receitas"])
def criar_receita(receita: schemas.ReceitaCreate, db: Session = Depends(get_db)):
    db_receita = models.Receita(**receita.model_dump())
    db.add(db_receita)
    db.commit()
    db.refresh(db_receita)
    return db_receita


@app.get("/receitas/", response_model=list[schemas.ReceitaResponse], tags=["Receitas"])
def listar_receitas(
    mes: Optional[int] = Query(default=None, ge=1, le=12, description="Filtrar pelo mês de referência (1-12)"),
    ano: Optional[int] = Query(default=None, ge=2000, le=2100, description="Filtrar pelo ano de referência"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Receita)
    if mes:
        query = query.filter(extract("month", models.Receita.data_referencia) == mes)
    if ano:
        query = query.filter(extract("year", models.Receita.data_referencia) == ano)
    return query.all()


@app.get("/receitas/{receita_id}", response_model=schemas.ReceitaResponse, tags=["Receitas"])
def buscar_receita(receita_id: int, db: Session = Depends(get_db)):
    db_receita = db.query(models.Receita).filter(models.Receita.id == receita_id).first()
    if not db_receita:
        raise HTTPException(status_code=404, detail="Receita não encontrada")
    return db_receita


@app.put("/receitas/{receita_id}", response_model=schemas.ReceitaResponse, tags=["Receitas"])
def atualizar_receita(receita_id: int, receita_atualizada: schemas.ReceitaUpdate, db: Session = Depends(get_db)):
    db_receita = db.query(models.Receita).filter(models.Receita.id == receita_id).first()
    if not db_receita:
        raise HTTPException(status_code=404, detail="Receita não encontrada")

    dados_atualizacao = receita_atualizada.model_dump(exclude_unset=True)
    for campo, valor in dados_atualizacao.items():
        setattr(db_receita, campo, valor)

    db.commit()
    db.refresh(db_receita)
    return db_receita


@app.delete("/receitas/{receita_id}", tags=["Receitas"])
def deletar_receita(receita_id: int, db: Session = Depends(get_db)):
    db_receita = db.query(models.Receita).filter(models.Receita.id == receita_id).first()
    if not db_receita:
        raise HTTPException(status_code=404, detail="Receita não encontrada")
    db.delete(db_receita)
    db.commit()
    return {"mensagem": "Receita removida com sucesso"}

    db.commit()
    db.refresh(db_receita)
    return db_receita


@app.get("/receitas/", response_model=list[schemas.ReceitaResponse], tags=["Receitas"])
def listar_receitas(db: Session = Depends(get_db)):
    return db.query(models.Receita).all()
