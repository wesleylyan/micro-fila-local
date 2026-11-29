import sqlite3
from pathlib import Path
from typing import Dict, List, Optional


class FilaSQLite:
    def __init__(self, caminho_db: str = "fila_teste.db"):
        self.caminho_db = caminho_db
        Path(self.caminho_db).parent.mkdir(parents=True, exist_ok=True)
        self._inicializar()

    def _conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.caminho_db)
        conn.row_factory = sqlite3.Row
        return conn

    def _inicializar(self) -> None:
        with self._conectar() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS itens_fila (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alvo TEXT UNIQUE NOT NULL,
                    lote_id INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    tentativas INTEGER NOT NULL DEFAULT 0,
                    erro TEXT
                )
            """)
            # Se um processo anterior caiu no meio, devolve 'running' para 'pending'
            conn.execute("""
                UPDATE itens_fila
                SET status = 'pending'
                WHERE status = 'running'
            """)

    def enfileirar_lotes(self, lotes: List[Dict]) -> int:
        inseridos = 0
        with self._conectar() as conn:
            for lote in lotes:
                lote_id = lote["lote_id"]
                for alvo in lote["itens"]:
                    cur = conn.execute(
                        """
                        INSERT OR IGNORE INTO itens_fila (alvo, lote_id, status)
                        VALUES (?, ?, 'pending')
                        """,
                        (alvo, lote_id),
                    )
                    inseridos += cur.rowcount
        return inseridos

    def proximo_pendente(self) -> Optional[Dict]:
        with self._conectar() as conn:
            row = conn.execute(
                """
                SELECT * FROM itens_fila
                WHERE status = 'pending'
                ORDER BY lote_id ASC, id ASC
                LIMIT 1
                """
            ).fetchone()
            return dict(row) if row else None

    def marcar_executando(self, item_id: int) -> None:
        with self._conectar() as conn:
            conn.execute(
                """
                UPDATE itens_fila
                SET status = 'running', tentativas = tentativas + 1, erro = NULL
                WHERE id = ?
                """,
                (item_id,),
            )

    def marcar_concluido(self, item_id: int) -> None:
        with self._conectar() as conn:
            conn.execute(
                "UPDATE itens_fila SET status = 'done', erro = NULL WHERE id = ?",
                (item_id,),
            )

    def marcar_falha(self, item_id: int, erro: str) -> None:
        with self._conectar() as conn:
            conn.execute(
                "UPDATE itens_fila SET status = 'failed', erro = ? WHERE id = ?",
                (erro[:500], item_id),
            )

    def reabrir_falhas(self) -> int:
        with self._conectar() as conn:
            cur = conn.execute(
                """
                UPDATE itens_fila
                SET status = 'pending', erro = NULL
                WHERE status = 'failed'
                """
            )
            return cur.rowcount

    def resumo(self) -> Dict[str, int]:
        with self._conectar() as conn:
            rows = conn.execute(
                "SELECT status, COUNT(*) AS total FROM itens_fila GROUP BY status"
            ).fetchall()
        totais = {"pending": 0, "running": 0, "done": 0, "failed": 0}
        for r in rows:
            totais[r["status"]] = r["total"]
        totais["total"] = sum(totais.values())
        return totais