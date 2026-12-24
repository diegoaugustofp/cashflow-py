import sqlite3
from contextlib import closing

import pytest
from sqlalchemy import create_engine

from src.backend.database import Base
from src.backend import models  # noqa: F401  (registra as tabelas)
from src.frontend.restaurar import restaurar_banco


def criar_banco(caminho, categoria):
    engine = create_engine(f"sqlite:///{caminho}")
    Base.metadata.create_all(engine)
    engine.dispose()
    with closing(sqlite3.connect(caminho)) as c:
        c.execute("INSERT INTO categorias (nome) VALUES (?)", (categoria,))
        c.commit()


def nomes(caminho):
    with closing(sqlite3.connect(caminho)) as c:
        return [n for (n,) in c.execute("SELECT nome FROM categorias")]


def test_restaurar_substitui_o_conteudo(tmp_path):
    criar_banco(tmp_path / "site.db", "Teste")
    criar_banco(tmp_path / "local.db", "Moradia")

    totais = restaurar_banco((tmp_path / "local.db").read_bytes(), tmp_path / "site.db")

    assert totais["categorias"] == 1
    assert nomes(tmp_path / "site.db") == ["Moradia"]


def test_arquivo_invalido_nao_altera_o_banco(tmp_path):
    criar_banco(tmp_path / "site.db", "Teste")
    with closing(sqlite3.connect(tmp_path / "outro.db")) as c:
        c.execute("CREATE TABLE qualquer (id INTEGER)")
        c.commit()

    for conteudo in (b"isto nao e um banco" * 100, b"", (tmp_path / "outro.db").read_bytes()):
        with pytest.raises(ValueError):
            restaurar_banco(conteudo, tmp_path / "site.db")

    assert nomes(tmp_path / "site.db") == ["Teste"]
