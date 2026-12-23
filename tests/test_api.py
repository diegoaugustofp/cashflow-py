import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.backend.database import Base, get_db
from src.backend.main import app

# 1. Configura um banco SQLite em memória isolado apenas para os testes
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine_test = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


# 2. Fixture do Pytest: cria as tabelas antes de cada teste e apaga depois
@pytest.fixture(autouse=True)
def preparar_banco():
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)


# 3. Substitui a dependência get_db do FastAPI pelo banco de teste
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

# Cliente HTTP de teste do FastAPI (não precisa subir o uvicorn)
client = TestClient(app)


# ==========================================
# TESTES AUTOMATIZADOS
# ==========================================
def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "online", "projeto": "cashflow-py"}


def test_criar_e_listar_categoria():
    payload = {
        "nome": "Educação",
        "orcamento_mensal": 800.00,
        "tipo": "Vazio",
    }
    resp_post = client.post("/categorias/", json=payload)
    assert resp_post.status_code == 200
    dados = resp_post.json()
    assert dados["nome"] == "Educação"
    assert dados["orcamento_mensal"] == "800.00"
    assert "id" in dados

    resp_get = client.get("/categorias/")
    assert resp_get.status_code == 200
    assert len(resp_get.json()) == 1


def test_ciclo_completo_despesa_crud():
    # Primeiro cria as dependências obrigatórias (Categoria, Forma de Pagamento, Natureza)
    cat = client.post("/categorias/", json={"nome": "Alimentação", "orcamento_mensal": 1000}).json()
    forma = client.post("/formas-pagamento/", json={"nome": "Pix", "tipo": "Pix"}).json()
    nat = client.post("/naturezas/", json={"nome": "Variável"}).json()

    # 1. CREATE (Criar Despesa)
    nova_despesa = {
        "data_referencia": "2026-11-01",
        "data_movimento": "2026-11-15",
        "descricao": "Supermercado",
        "valor": 350.50,
        "status": "Previsto",
        "categoria_id": cat["id"],
        "forma_pagamento_id": forma["id"],
        "natureza_id": nat["id"],
    }
    resp_create = client.post("/despesas/", json=nova_despesa)
    assert resp_create.status_code == 200
    despesa_criada = resp_create.json()
    despesa_id = despesa_criada["id"]
    assert despesa_criada["descricao"] == "Supermercado"
    assert despesa_criada["status"] == "Previsto"

    # 2. READ com Filtro de Mês e Ano
    resp_list = client.get("/despesas/?mes=11&ano=2026")
    assert resp_list.status_code == 200
    assert len(resp_list.json()) == 1

    # Filtro em mês vazio deve retornar lista vazia
    resp_vazio = client.get("/despesas/?mes=1&ano=2026")
    assert resp_vazio.json() == []

    # 3. UPDATE (Marcar como Pago)
    resp_update = client.put(f"/despesas/{despesa_id}", json={"status": "Pago"})
    assert resp_update.status_code == 200
    assert resp_update.json()["status"] == "Pago"

    # 4. DELETE (Excluir Despesa)
    resp_delete = client.delete(f"/despesas/{despesa_id}")
    assert resp_delete.status_code == 200

    # Verifica se realmente sumiu (deve retornar 404)
    resp_not_found = client.get(f"/despesas/{despesa_id}")
    assert resp_not_found.status_code == 404


def test_validacao_valor_negativo_bloqueado():
    cat = client.post("/categorias/", json={"nome": "Lazer", "orcamento_mensal": 500}).json()
    forma = client.post("/formas-pagamento/", json={"nome": "Crédito", "tipo": "Crédito"}).json()
    nat = client.post("/naturezas/", json={"nome": "Variável"}).json()

    despesa_invalida = {
        "data_referencia": "2026-11-01",
        "data_movimento": "2026-11-15",
        "descricao": "Teste Negativo",
        "valor": -50.00,  # Deve falhar pela regra gt=0 do Pydantic
        "categoria_id": cat["id"],
        "forma_pagamento_id": forma["id"],
        "natureza_id": nat["id"],
    }
    resp = client.post("/despesas/", json=despesa_invalida)
    assert resp.status_code == 422  # 422 Unprocessable Entity (Erro de validação)


def test_editar_categoria_e_nome_duplicado():
    a = client.post("/categorias/", json={"nome": "Lazer", "orcamento_mensal": 500}).json()
    client.post("/categorias/", json={"nome": "Saúde", "orcamento_mensal": 300})

    resp = client.put(f"/categorias/{a['id']}", json={"nome": "Viagens", "orcamento_mensal": 750})
    assert resp.status_code == 200
    assert resp.json()["orcamento_mensal"] == "750.00"

    assert client.put(f"/categorias/{a['id']}", json={"nome": "Saúde"}).status_code == 409
    assert client.post("/categorias/", json={"nome": "Saúde"}).status_code == 409
    assert client.put("/categorias/999", json={"nome": "X"}).status_code == 404


def test_excluir_categoria_com_despesa_bloqueado():
    cat = client.post("/categorias/", json={"nome": "Alimentação"}).json()
    forma = client.post("/formas-pagamento/", json={"nome": "Pix", "tipo": "Pix"}).json()
    nat = client.post("/naturezas/", json={"nome": "Fixa"}).json()
    client.post("/despesas/", json={
        "data_referencia": "2026-12-01", "data_movimento": "2026-12-01",
        "descricao": "Mercado", "valor": 10, "categoria_id": cat["id"],
        "forma_pagamento_id": forma["id"], "natureza_id": nat["id"],
    })
    assert client.delete(f"/categorias/{cat['id']}").status_code == 409
