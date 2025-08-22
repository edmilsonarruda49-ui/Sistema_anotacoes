from modules.database import conectar

def listar_categorias():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM categorias ORDER BY nome")
    categorias = cursor.fetchall()
    conn.close()
    return categorias

def adicionar_categoria(nome):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO categorias (nome) VALUES (?)", (nome,))
    conn.commit()
    conn.close()

def renomear_categoria(id, novo_nome):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("UPDATE categorias SET nome = ? WHERE id = ?", (novo_nome, id))
    conn.commit()
    conn.close()

def excluir_categoria(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM anotacoes WHERE categoria_id = ?", (id,))
    cursor.execute("DELETE FROM categorias WHERE id = ?", (id,))
    conn.commit()
    conn.close()