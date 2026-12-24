"""Substitui o banco SQLite em uso por um arquivo enviado pelo usuário."""
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


def _colunas(conexao) -> dict:
    tabelas = [t for (t,) in conexao.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    return {t: {c[1] for c in conexao.execute(f'PRAGMA table_info("{t}")')} for t in tabelas}


def restaurar_banco(conteudo: bytes, banco: Path) -> dict:
    """Valida o arquivo e copia o conteúdo para o banco. Levanta ValueError se for inválido."""
    with tempfile.TemporaryDirectory() as pasta:
        enviado = Path(pasta) / "enviado.db"
        enviado.write_bytes(conteudo)
        try:
            with closing(sqlite3.connect(enviado)) as origem, closing(sqlite3.connect(banco)) as destino:
                if origem.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Arquivo corrompido.")
                novas = _colunas(origem)
                for tabela, colunas in _colunas(destino).items():
                    if not colunas <= novas.get(tabela, set()):
                        raise ValueError(f"Arquivo incompatível: tabela '{tabela}' ausente ou incompleta.")
                origem.backup(destino)
                return {
                    t: destino.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("despesas", "receitas", "categorias")
                }
        except sqlite3.DatabaseError as erro:
            raise ValueError(f"Não é um banco SQLite válido: {erro}") from erro
