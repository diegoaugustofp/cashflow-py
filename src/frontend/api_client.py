import httpx

API_BASE_URL = "http://127.0.0.1:8000"

# Reutiliza a mesma conexão TCP entre as chamadas (muito mais rápido)
client = httpx.Client(base_url=API_BASE_URL, timeout=5.0)


class ApiClient:
    """Cliente HTTP otimizado para comunicação com a API FastAPI."""

    @staticmethod
    def verificar_status() -> bool:
        try:
            resp = client.get("/")
            return resp.status_code == 200
        except httpx.RequestError:
            return False

    # --- CONFIGURAÇÕES ---
    @staticmethod
    def listar_categorias() -> list[dict]:
        return client.get("/categorias/").json()

    @staticmethod
    def listar_formas_pagamento() -> list[dict]:
        return client.get("/formas-pagamento/").json()

    @staticmethod
    def listar_naturezas() -> list[dict]:
        return client.get("/naturezas/").json()

    @staticmethod
    def listar_tipos_receita() -> list[dict]:
        return client.get("/tipos-receita/").json()

    # --- CATEGORIAS ---
    @staticmethod
    def criar_categoria(dados: dict) -> httpx.Response:
        return client.post("/categorias/", json=dados)

    @staticmethod
    def atualizar_categoria(categoria_id: int, dados: dict) -> httpx.Response:
        return client.put(f"/categorias/{categoria_id}", json=dados)

    @staticmethod
    def deletar_categoria(categoria_id: int) -> httpx.Response:
        return client.delete(f"/categorias/{categoria_id}")

    # --- DESPESAS ---
    @staticmethod
    def listar_despesas(mes: int = None, ano: int = None) -> list[dict]:
        params = {}
        if mes:
            params["mes"] = mes
        if ano:
            params["ano"] = ano
        return client.get("/despesas/", params=params).json()

    @staticmethod
    def criar_despesa(dados: dict) -> httpx.Response:
        return client.post("/despesas/", json=dados)

    @staticmethod
    def atualizar_despesa(despesa_id: int, dados: dict) -> httpx.Response:
        return client.put(f"/despesas/{despesa_id}", json=dados)

    @staticmethod
    def deletar_despesa(despesa_id: int) -> httpx.Response:
        return client.delete(f"/despesas/{despesa_id}")

    # --- RECEITAS ---
    @staticmethod
    def listar_receitas(mes: int = None, ano: int = None) -> list[dict]:
        params = {}
        if mes:
            params["mes"] = mes
        if ano:
            params["ano"] = ano
        return client.get("/receitas/", params=params).json()

    @staticmethod
    def criar_receita(dados: dict) -> httpx.Response:
        return client.post("/receitas/", json=dados)

    @staticmethod
    def atualizar_receita(receita_id: int, dados: dict) -> httpx.Response:
        return client.put(f"/receitas/{receita_id}", json=dados)

    @staticmethod
    def deletar_receita(receita_id: int) -> httpx.Response:
        return client.delete(f"/receitas/{receita_id}")
