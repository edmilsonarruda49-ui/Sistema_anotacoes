from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'segredo-super-seguro'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///anotacoes.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# MODELOS
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha = db.Column(db.String(150), nullable=False)
    notas = db.relationship('Nota', backref='autor', lazy=True)

class Nota(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ROTAS
@app.route('/')
@login_required
def index():
    notas = Nota.query.filter_by(usuario_id=current_user.id).all()
    return render_template('index.html', notas=notas)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = Usuario.query.filter_by(email=request.form['email']).first()
        if usuario and check_password_hash(usuario.senha, request.form['senha']):
            login_user(usuario)
            return redirect(url_for('index'))
        flash('Login inválido')
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        senha_hash = generate_password_hash(request.form['senha'], method='sha256')
        novo_usuario = Usuario(nome=request.form['nome'], email=request.form['email'], senha=senha_hash)
        db.session.add(novo_usuario)
        db.session.commit()
        flash('Registro realizado com sucesso!')
        return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/nova', methods=['POST'])
@login_required
def nova():
    nota = Nota(titulo=request.form['titulo'], conteudo=request.form['conteudo'], autor=current_user)
    db.session.add(nota)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    nota = Nota.query.get_or_404(id)
    if nota.autor != current_user:
        return redirect(url_for('index'))
    if request.method == 'POST':
        nota.titulo = request.form['titulo']
        nota.conteudo = request.form['conteudo']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('editar.html', nota=nota)

@app.route('/excluir/<int:id>')
@login_required
def excluir(id):
    nota = Nota.query.get_or_404(id)
    if nota.autor == current_user:
        db.session.delete(nota)
        db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
