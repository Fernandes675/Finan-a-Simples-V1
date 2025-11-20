"""
db_manager.py — FinançaSimples v1.4
-----------------------------------
Gerencia o banco SQLite e executa consultas seguras.
Cria as tabelas automaticamente e expõe métodos de alto nível
para consultas e relatórios.
"""

import sqlite3


class DBManager:
    def __init__(self, db_path: str = "financas.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    # =============================
    # Criação de tabelas
    # =============================
    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa'))
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS contas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                saldo_inicial REAL NOT NULL DEFAULT 0
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_conta INTEGER NOT NULL,
                id_categoria INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa')),
                valor REAL NOT NULL,
                data TEXT NOT NULL,
                descricao TEXT,
                FOREIGN KEY(id_conta) REFERENCES contas(id) ON DELETE CASCADE,
                FOREIGN KEY(id_categoria) REFERENCES categorias(id) ON DELETE CASCADE
            )
        """)
        self.conn.commit()

    # =============================
    # Métodos genéricos
    # =============================
    def execute(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        self.conn.commit()
        return cur

    def fetchall(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def fetchone(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    # =============================
    # CRUD: Categorias
    # =============================
    def add_categoria(self, nome, tipo):
        self.execute("INSERT OR IGNORE INTO categorias (nome, tipo) VALUES (?, ?)", (nome, tipo))

    def delete_categoria(self, id_categoria):
        self.execute("DELETE FROM categorias WHERE id = ?", (id_categoria,))

    def get_categorias(self):
        return self.fetchall("SELECT * FROM categorias ORDER BY nome")

    # =============================
    # CRUD: Contas
    # =============================
    def add_conta(self, nome, saldo_inicial):
        self.execute("INSERT OR IGNORE INTO contas (nome, saldo_inicial) VALUES (?, ?)", (nome, saldo_inicial))

    def delete_conta(self, id_conta):
        self.execute("DELETE FROM contas WHERE id = ?", (id_conta,))

    def get_contas(self):
        return self.fetchall("SELECT * FROM contas ORDER BY nome")

    # =============================
    # CRUD: Transações
    # =============================
    def insert_transacao(self, id_conta, id_categoria, tipo, valor, data, descricao):
        self.execute("""
            INSERT INTO transacoes (id_conta, id_categoria, tipo, valor, data, descricao)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (id_conta, id_categoria, tipo, valor, data, descricao))

    def get_transacoes(self):
        return self.fetchall("""
            SELECT t.id, c.nome AS conta, cat.nome AS categoria, t.tipo, t.valor, t.data, t.descricao
            FROM transacoes t
            JOIN contas c ON t.id_conta = c.id
            JOIN categorias cat ON t.id_categoria = cat.id
            ORDER BY t.data DESC
        """)

    # =============================
    # Relatórios e Dashboard
    # =============================
    def get_total_por_tipo(self, tipo: str) -> float:
        r = self.fetchone("SELECT SUM(valor) as total FROM transacoes WHERE tipo = ?", (tipo,))
        return r["total"] if r and r["total"] else 0.0

    def get_saldo_total(self) -> float:
        receitas = self.get_total_por_tipo("receita")
        despesas = self.get_total_por_tipo("despesa")
        return receitas - despesas

    def get_dados_fluxo_caixa(self):
        return self.fetchall("""
            SELECT data, 
                SUM(CASE WHEN tipo='receita' THEN valor ELSE -valor END) AS saldo_dia
            FROM transacoes
            GROUP BY data
            ORDER BY data
        """)

    def get_despesas_por_categoria(self):
        return self.fetchall("""
            SELECT cat.nome, SUM(t.valor) as total
            FROM transacoes t
            JOIN categorias cat ON cat.id = t.id_categoria
            WHERE t.tipo = 'despesa'
            GROUP BY cat.nome
            ORDER BY total DESC
        """)

    def get_transacoes_por_categoria(self, id_categoria):
        return self.fetchall("""
            SELECT t.id, c.nome AS conta, cat.nome AS categoria, t.tipo, t.valor, t.data, t.descricao
            FROM transacoes t
            JOIN contas c ON t.id_conta = c.id
            JOIN categorias cat ON t.id_categoria = cat.id
            WHERE t.id_categoria = ?
            ORDER BY t.data DESC
        """, (id_categoria,))

    def close(self):
        if self.conn:
            self.conn.close()
