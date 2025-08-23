import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from modules import database, categorias, anotacoes

# Inicializa banco
database.inicializar()

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Anotações")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        self.categorias = []
        self.anotacoes = []

        self.criar_widgets()
        self.carregar_categorias()

    def criar_widgets(self):
        # Frame de categorias
        frame_cat = ttk.LabelFrame(self.root, text="Categorias")
        frame_cat.pack(side="left", fill="y", padx=10, pady=10)

        self.lista_cat = tk.Listbox(frame_cat, width=25)
        self.lista_cat.pack(padx=5, pady=5)
        self.lista_cat.bind("<<ListboxSelect>>", self.selecionar_categoria)

        btn_add_cat = ttk.Button(frame_cat, text="Adicionar", command=self.adicionar_categoria)
        btn_add_cat.pack(fill="x", padx=5, pady=2)

        btn_renomear_cat = ttk.Button(frame_cat, text="Renomear", command=self.renomear_categoria)
        btn_renomear_cat.pack(fill="x", padx=5, pady=2)

        btn_excluir_cat = ttk.Button(frame_cat, text="Excluir", command=self.excluir_categoria)
        btn_excluir_cat.pack(fill="x", padx=5, pady=2)

        # Frame de anotações
        frame_ano = ttk.LabelFrame(self.root, text="Anotações")
        frame_ano.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.lista_ano = tk.Listbox(frame_ano)
        self.lista_ano.pack(fill="both", expand=True, padx=5, pady=5)

        btn_add_ano = ttk.Button(frame_ano, text="Adicionar", command=self.adicionar_anotacao)
        btn_add_ano.pack(fill="x", padx=5, pady=2)

        btn_editar_ano = ttk.Button(frame_ano, text="Editar", command=self.editar_anotacao)
        btn_editar_ano.pack(fill="x", padx=5, pady=2)

        btn_excluir_ano = ttk.Button(frame_ano, text="Excluir", command=self.excluir_anotacao)
        btn_excluir_ano.pack(fill="x", padx=5, pady=2)

    def carregar_categorias(self):
        self.categorias = categorias.listar_categorias()
        self.lista_cat.delete(0, tk.END)
        for _, nome in self.categorias:
            self.lista_cat.insert(tk.END, nome)

    def selecionar_categoria(self, event=None):
        sel = self.lista_cat.curselection()
        if sel:
            idx = sel[0]
            cat_id = self.categorias[idx][0]
            self.carregar_anotacoes(cat_id)

    def carregar_anotacoes(self, categoria_id):
        self.anotacoes = anotacoes.listar_anotacoes(categoria_id)
        self.lista_ano.delete(0, tk.END)
        for _, conteudo in self.anotacoes:
            self.lista_ano.insert(tk.END, conteudo)

    def adicionar_categoria(self):
        nome = simpledialog.askstring("Nova Categoria", "Digite o nome:")
        if nome:
            try:
                categorias.adicionar_categoria(nome)
                self.carregar_categorias()
            except:
                messagebox.showerror("Erro", "Categoria já existe.")

    def renomear_categoria(self):
        sel = self.lista_cat.curselection()
        if sel:
            idx = sel[0]
            cat_id = self.categorias[idx][0]
            novo_nome = simpledialog.askstring("Renomear", "Novo nome:")
            if novo_nome:
                categorias.renomear_categoria(cat_id, novo_nome)
                self.carregar_categorias()

    def excluir_categoria(self):
        sel = self.lista_cat.curselection()
        if sel:
            idx = sel[0]
            cat_id = self.categorias[idx][0]
            confirm = messagebox.askyesno("Confirmar", "Excluir categoria e todas as anotações?")
            if confirm:
                categorias.excluir_categoria(cat_id)
                self.carregar_categorias()
                self.lista_ano.delete(0, tk.END)

    def adicionar_anotacao(self):
        sel = self.lista_cat.curselection()
        if sel:
            idx = sel[0]
            cat_id = self.categorias[idx][0]
            conteudo = simpledialog.askstring("Nova Anotação", "Digite o conteúdo:")
            if conteudo:
                anotacoes.adicionar_anotacao(cat_id, conteudo)
                self.carregar_anotacoes(cat_id)

    def editar_anotacao(self):
        sel_cat = self.lista_cat.curselection()
        sel_ano = self.lista_ano.curselection()
        if sel_cat and sel_ano:
            cat_id = self.categorias[sel_cat[0]][0]
            ano_id = self.anotacoes[sel_ano[0]][0]
            atual = self.anotacoes[sel_ano[0]][1]
            novo = simpledialog.askstring("Editar", "Novo conteúdo:", initialvalue=atual)
            if novo:
                anotacoes.editar_anotacao(ano_id, novo)
                self.carregar_anotacoes(cat_id)

    def excluir_anotacao(self):
        sel_cat = self.lista_cat.curselection()
        sel_ano = self.lista_ano.curselection()
        if sel_cat and sel_ano:
            cat_id = self.categorias[sel_cat[0]][0]
            ano_id = self.anotacoes[sel_ano[0]][0]
            confirm = messagebox.askyesno("Confirmar", "Excluir anotação?")
            if confirm:
                anotacoes.excluir_anotacao(ano_id)
                self.carregar_anotacoes(cat_id)

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()