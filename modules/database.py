import sqlite3
import os

DB_PATH = os.path.join("db", "banco.db")

def conectar():
    os.makedirs("db", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    return conn

def inicializar():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS anotacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria_id INTEGER,
            conteudo TEXT NOT NULL,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        )
    """)
    conn.commit()
    conn.close()