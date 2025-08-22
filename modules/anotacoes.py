from modules.database import conectar

def listar_anotacoes(categoria_id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, conteudo FROM anotacoes WHERE categoria_id = ? ORDER BY conteudo", (categoria_id,))
    anotacoes = cursor.fetchall()
    conn.close()
    return anotacoes

def adicionar_anotacao(categoria_id, conteudo):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO anotacoes (categoria_id, conteudo) VALUES (?, ?)", (categoria_id, conteudo))
    conn.commit()
    conn.close()

def editar_anotacao(id, novo_conteudo):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("UPDATE anotacoes SET conteudo = ? WHERE id = ?", (novo_conteudo, id))
    conn.commit()
    conn.close()

def excluir_anotacao(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM anotacoes WHERE id = ?", (id,))
    conn.commit()
    conn.close()