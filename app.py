from flask import Flask, render_template, request, redirect, url_for, send_file
from models.db_models import db, Categoria, Subcategoria, Nota
import json
from fpdf import FPDF
import io

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///anotacoes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def carregar_anotacoes():
    try:
        with open("anotacoes.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def salvar_anotacoes(anotacoes):
    with open("anotacoes.json", "w") as f:
        json.dump(anotacoes, f, indent=4)

@app.route("/")
def index():
    categorias = Categoria.query.all()
    anotacoes = {}

    for categoria in categorias:
        subcats = {}
        for sub in categoria.subcategorias:
            notas = [nota.conteudo for nota in sub.notas]
            subcats[sub.nome] = notas
        anotacoes[categoria.nome] = subcats

    return render_template("index.html", anotacoes=anotacoes)

@app.route("/adicionar", methods=["POST"])
def adicionar():
    categoria_nome = request.form["categoria"]
    subcategoria_nome = request.form["subcategoria"]
    nota_conteudo = request.form["nota"]

    # Verifica se a categoria já existe
    categoria = Categoria.query.filter_by(nome=categoria_nome).first()
    if not categoria:
        categoria = Categoria(nome=categoria_nome)
        db.session.add(categoria)

    # Verifica se a subcategoria já existe
    subcategoria = Subcategoria.query.filter_by(nome=subcategoria_nome, categoria=categoria).first()
    if not subcategoria:
        subcategoria = Subcategoria(nome=subcategoria_nome, categoria=categoria)
        db.session.add(subcategoria)

    # Cria a nota
    nota = Nota(conteudo=nota_conteudo, subcategoria=subcategoria)
    db.session.add(nota)
    db.session.commit()

    return redirect(url_for("index"))

@app.route("/editar/<categoria>/<subcategoria>/<int:index>", methods=["GET", "POST"])
def editar(categoria, subcategoria, index):
    anotacoes = carregar_anotacoes()
    nota_atual = anotacoes[categoria][subcategoria][index]

    if request.method == "POST":
        nova_nota = request.form["nova_nota"]
        anotacoes[categoria][subcategoria][index] = nova_nota
        salvar_anotacoes(anotacoes)
        return redirect(url_for("index"))

    return render_template("editar.html", categoria=categoria, subcategoria=subcategoria, index=index, nota=nota_atual)

@app.route("/excluir/<categoria>/<subcategoria>/<int:index>")
def excluir(categoria, subcategoria, index):
    anotacoes = carregar_anotacoes()
    del anotacoes[categoria][subcategoria][index]
    if not anotacoes[categoria][subcategoria]:
        del anotacoes[categoria][subcategoria]
    if not anotacoes[categoria]:
        del anotacoes[categoria]
    salvar_anotacoes(anotacoes)
    return redirect(url_for("index"))

@app.route("/buscar")
def buscar():
    termo = request.args.get("q", "").lower()
    resultados = {}
    anotacoes = carregar_anotacoes()

    for cat, subs in anotacoes.items():
        for sub, notas in subs.items():
            filtradas = [n for n in notas if termo in n.lower()]
            if filtradas:
                resultados.setdefault(cat, {})[sub] = filtradas

    return render_template("index.html", anotacoes=resultados, busca=True, termo=termo)

@app.route("/exportar")
def exportar():
    anotacoes = carregar_anotacoes()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for cat, subs in anotacoes.items():
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt=f"Categoria: {cat}", ln=True)
        for sub, notas in subs.items():
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(200, 10, txt=f"  Subcategoria: {sub}", ln=True)
            pdf.set_font("Arial", size=11)
            for nota in notas:
                pdf.multi_cell(0, 10, txt=f"    - {nota}")

    buffer = io.BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="anotacoes.pdf", mimetype="application/pdf")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    print("Servidor iniciado em http://127.0.0.1:5000")
    app.run(debug=True)
