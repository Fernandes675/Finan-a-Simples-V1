"""
gui.py — FinançaSimples v1.6 (Dark Neon Colors)
----------------------------------------
Interface Tkinter moderna e funcional.
Foco em melhorias estéticas, mantendo a estrutura.
Atualização: Paleta de cores diversificada no gráfico de pizza.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    from tkcalendar import DateEntry
except ImportError:
    DateEntry = None

# =========================
# TEMA GLOBAL (REFINADO)
# =========================
BG_MAIN = "#0D0D0D"       # Preto um pouco mais suave
BG_CARD = "#1A1A1A"       # Cinza escuro para cards e entradas
FG_TEXT = "#E0E0E0"       # Branco suave (menos "gritante")
FG_SUBTLE = "#888888"     # Cinza para rótulos/textos secundários
ACCENT = "#00FF00"       # Verde Neon principal
ACCENT_HOVER = "#33FF33"   # Verde Neon mais claro para hover/seleção
ACCENT_DARK = "#00B300"    # Verde mais escuro para bordas

# --- Fontes ---
FONT_BOLD_L = ("Segoe UI", 12, "bold")
FONT_BOLD_M = ("Segoe UI", 10, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_KPI = ("Segoe UI", 18, "bold")


class AppGUI:
    def __init__(self, root, db):
        self.root = root
        self.db = db

        self.root.title("FinançaSimples - Dark Neon")
        self.root.geometry("1200x720")
        self.root.configure(bg=BG_MAIN)

        # ======= Estilo =======
        style = ttk.Style()
        style.theme_use("clam")
        
        # --- Configurações Gerais ---
        style.configure(".",
                        background=BG_MAIN,
                        foreground=FG_TEXT,
                        font=FONT_NORMAL,
                        fieldbackground=BG_CARD)

        style.configure("TLabel", foreground=FG_SUBTLE)
        style.configure("Title.TLabel", font=FONT_BOLD_L, foreground=ACCENT)
        style.configure("KPI.TLabel", font=FONT_KPI, foreground=FG_TEXT)
        style.configure("CardTitle.TLabel", font=FONT_BOLD_M, foreground=ACCENT)
        
        # --- Entradas e Combos ---
        style.configure("TEntry",
                        fieldbackground=BG_CARD,
                        foreground=FG_TEXT,
                        insertcolor=FG_TEXT,
                        font=FONT_NORMAL)
        style.configure("TCombobox",
                        fieldbackground=BG_CARD,
                        foreground=FG_TEXT,
                        insertcolor=FG_TEXT,
                        arrowsize=18,
                        font=FONT_NORMAL)
        # Remove a borda feia do combobox
        style.map('TCombobox', fieldbackground=[('readonly', BG_CARD)])
        style.map('TCombobox', selectbackground=[('readonly', BG_CARD)])
        style.map('TCombobox', selectforeground=[('readonly', FG_TEXT)])

        # --- Botão Principal ---
        style.configure("Accent.TButton",
                        background=ACCENT,
                        foreground=BG_MAIN,
                        font=FONT_BOLD_M,
                        padding=(10, 6))
        style.map("Accent.TButton",
                  background=[("active", ACCENT_HOVER), ("disabled", BG_CARD)],
                  foreground=[("active", BG_MAIN), ("disabled", FG_SUBTLE)])

        # --- Botão Secundário (Excluir) ---
        style.configure("Secondary.TButton",
                        background=BG_CARD,
                        foreground=FG_TEXT,
                        font=FONT_NORMAL,
                        padding=(10, 6))
        style.map("Secondary.TButton",
                  background=[("active", "#333333")],
                  foreground=[("active", FG_TEXT)])

        # --- Abas (TNotebook) ---
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=BG_CARD,
                        foreground=FG_SUBTLE,
                        padding=(10, 5),
                        font=FONT_BOLD_M,
                        borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", BG_MAIN)],
                  foreground=[("selected", ACCENT)])

        # --- Treeview ---
        style.configure("Treeview",
                        background=BG_CARD,
                        foreground=FG_TEXT,
                        fieldbackground=BG_CARD,
                        rowheight=28,
                        font=FONT_NORMAL)
        style.configure("Treeview.Heading",
                        font=FONT_BOLD_M,
                        padding=(10, 5),
                        background=BG_CARD,
                        foreground=ACCENT_DARK)
        # Cor de seleção
        style.map("Treeview",
                  background=[("selected", ACCENT_DARK)],
                  foreground=[("selected", BG_MAIN)])
        # Remove bordas
        style.configure("Treeview", borderwidth=0)
        style.configure("Treeview.Heading", borderwidth=0)

        # --- Frame Principal (Fundo das abas) ---
        style.configure("TFrame", background=BG_MAIN)
        style.configure("Card.TFrame", background=BG_CARD) # Estilo para os cards de KPI


        # ======= Abas =======
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tab_dashboard = ttk.Frame(self.tabs, padding=10)
        self.tab_transacoes = ttk.Frame(self.tabs, padding=10)
        self.tab_contas = ttk.Frame(self.tabs, padding=10)
        self.tab_categorias = ttk.Frame(self.tabs, padding=10)
        self.tab_relatorios = ttk.Frame(self.tabs, padding=10)

        self.tabs.add(self.tab_dashboard, text=" Dashboard ")
        self.tabs.add(self.tab_transacoes, text=" Transações ")
        self.tabs.add(self.tab_contas, text=" Contas ")
        self.tabs.add(self.tab_categorias, text=" Categorias ")
        self.tabs.add(self.tab_relatorios, text=" Relatórios ")

        # Construção das abas
        self._build_dashboard_tab()
        self._build_transacoes_tab()
        self._build_contas_tab()
        self._build_categorias_tab()
        self._build_relatorios_tab()

        # Carrega dados
        self.load_contas()
        self.load_categorias()
        self.refresh_dashboard()

    # =========================
    # DASHBOARD
    # =========================
    def _build_dashboard_tab(self):
        frame = self.tab_dashboard

        # Frame para os KPIs
        cards = ttk.Frame(frame)
        cards.pack(fill=tk.X, padx=10, pady=10)
        cards.columnconfigure((0, 1, 2), weight=1) # Faz as colunas expandirem

        self.kpi_receita = self._create_card(cards, "Receitas", "R$ 0,00", 0)
        self.kpi_despesa = self._create_card(cards, "Despesas", "R$ 0,00", 1)
        self.kpi_saldo = self._create_card(cards, "Saldo", "R$ 0,00", 2)

        # Frame para os gráficos
        graphs = ttk.Frame(frame)
        graphs.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._build_charts(graphs)

    def _create_card(self, parent, label, value, col):
        # Card agora usa o estilo "Card.TFrame"
        card = ttk.Frame(parent, padding=20, style="Card.TFrame")
        card.grid(row=0, column=col, sticky="nsew", padx=10, pady=5)
        
        ttk.Label(card, text=label, style="CardTitle.TLabel").pack(anchor=tk.W)
        
        val_label = ttk.Label(card, text=value, style="KPI.TLabel")
        val_label.pack(anchor=tk.W, pady=(10, 0))
        
        return val_label

    def _build_charts(self, parent):
        # Frame para o Gráfico de Fluxo
        frame_fluxo = ttk.Frame(parent, style="Card.TFrame", padding=10)
        frame_fluxo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.fig_fluxo = Figure(figsize=(5, 3), dpi=100)
        self.fig_fluxo.patch.set_facecolor(BG_CARD) 
        self.ax_fluxo = self.fig_fluxo.add_subplot(111)
        self.canvas_fluxo = FigureCanvasTkAgg(self.fig_fluxo, master=frame_fluxo)
        self.canvas_fluxo.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Frame para o Gráfico de Pizza
        frame_pizza = ttk.Frame(parent, style="Card.TFrame", padding=10)
        frame_pizza.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.fig_pizza = Figure(figsize=(4, 3), dpi=100)
        self.fig_pizza.patch.set_facecolor(BG_CARD)
        self.ax_pizza = self.fig_pizza.add_subplot(111)
        self.canvas_pizza = FigureCanvasTkAgg(self.fig_pizza, master=frame_pizza)
        self.canvas_pizza.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _update_charts(self):
        fluxo = self.db.get_dados_fluxo_caixa()
        despesas = self.db.get_despesas_por_categoria()

        # --- Gráfico de Linha (Fluxo) ---
        self.ax_fluxo.clear()
        self.ax_fluxo.set_facecolor(BG_CARD)
        self.ax_fluxo.tick_params(colors=FG_TEXT, axis='both', which='major')
        self.ax_fluxo.set_title("Fluxo de Caixa", color=ACCENT, pad=15, fontproperties={'family': 'Segoe UI', 'weight': 'bold', 'size': 12})

        self.ax_fluxo.spines['bottom'].set_color(FG_SUBTLE)
        self.ax_fluxo.spines['left'].set_color(FG_SUBTLE)
        self.ax_fluxo.spines['top'].set_color(BG_CARD)
        self.ax_fluxo.spines['right'].set_color(BG_CARD)

        if fluxo:
            datas = [r["data"] for r in fluxo]
            valores = [r["saldo_dia"] for r in fluxo]
            self.ax_fluxo.plot(datas, valores, color=ACCENT, marker="o", linewidth=2, label="Saldo Diário")
            self.ax_fluxo.legend(facecolor=BG_MAIN, edgecolor=ACCENT_DARK, labelcolor=FG_TEXT, loc="upper left")
            self.ax_fluxo.set_ylabel("Saldo (R$)", color=FG_SUBTLE)
            self.fig_fluxo.autofmt_xdate(rotation=30)
        else:
            self.ax_fluxo.text(0.5, 0.5, "Sem dados", color=FG_SUBTLE, ha="center", va="center")

        try:
            self.fig_fluxo.tight_layout(pad=2.0)
        except ValueError:
            pass
        self.canvas_fluxo.draw()

        # --- Gráfico de Pizza (Despesas) ---
        self.ax_pizza.clear()
        self.ax_pizza.set_facecolor(BG_CARD) # Fundo do gráfico
        self.ax_pizza.set_title("Despesas por Categoria", color=ACCENT, pad=15, fontproperties={'family': 'Segoe UI', 'weight': 'bold', 'size': 12})

        if despesas:
            labels = [r["nome"] for r in despesas]
            valores = [r["total"] for r in despesas]
            
            # === AJUSTE DE CORES AQUI ===
            # Paleta Dark Neon com cores variadas para distinção
            colors = [
                "#00FF00",  # Verde Neon Principal
                "#00FFFF",  # Ciano Neon
                "#FF00FF",  # Magenta Neon
                "#FFFF00",  # Amarelo Neon
                "#00BFFF",  # Azul Claro Neon
                "#FF4500",  # Laranja Neon
                "#8A2BE2",  # Azul Violeta Neon
                "#00FF7F",  # Verde Primavera Neon
            ]
            # === FIM DO AJUSTE ===

            wedges, _, autotexts = self.ax_pizza.pie(
                valores, autopct="%1.1f%%", colors=colors,
                textprops={"color": BG_MAIN, "weight": "bold"}, # Texto dentro da pizza
                wedgeprops={"edgecolor": BG_CARD, "linewidth": 1}
            )
            # Torna o autopct (porcentagem) mais legível
            for autotext in autotexts:
                autotext.set_color(BG_MAIN)
                
            self.ax_pizza.legend(
                wedges, labels, title="Categorias",
                loc="center left", bbox_to_anchor=(1, 0, 0.5, 1),
                facecolor=BG_MAIN, edgecolor=ACCENT_DARK,
                labelcolor=FG_TEXT, title_fontsize=10, fontsize=9
            )
        else:
            self.ax_pizza.text(0.5, 0.5, "Sem despesas", color=FG_SUBTLE, ha="center", va="center")

        try:
            self.fig_pizza.tight_layout(pad=1.5)
        except ValueError:
            pass
        self.canvas_pizza.draw()

    # =========================
    # TRANSACOES
    # =========================
    def _build_transacoes_tab(self):
        f = self.tab_transacoes
        ttk.Label(f, text="Registrar Nova Transação", style="Title.TLabel").pack(anchor="w", padx=10, pady=10)

        # Frame do formulário dentro de um "Card"
        form_frame = ttk.Frame(f, style="Card.TFrame", padding=20)
        form_frame.pack(fill="x", padx=10, pady=5)

        # Grid responsivo
        form_frame.columnconfigure((1, 3), weight=1)

        ttk.Label(form_frame, text="Conta:").grid(row=0, column=0, padx=(0, 5), pady=10, sticky="w")
        self.trans_conta = tk.StringVar()
        self.cb_contas = ttk.Combobox(form_frame, textvariable=self.trans_conta, width=25, state="readonly")
        self.cb_contas.grid(row=0, column=1, padx=5, pady=10, sticky="ew")

        ttk.Label(form_frame, text="Categoria:").grid(row=0, column=2, padx=(15, 5), pady=10, sticky="w")
        self.trans_categoria = tk.StringVar()
        self.cb_categorias = ttk.Combobox(form_frame, textvariable=self.trans_categoria, width=25, state="readonly")
        self.cb_categorias.grid(row=0, column=3, padx=5, pady=10, sticky="ew")

        ttk.Label(form_frame, text="Tipo:").grid(row=1, column=0, padx=(0, 5), pady=10, sticky="w")
        self.trans_tipo = tk.StringVar()
        self.cb_tipo = ttk.Combobox(form_frame, textvariable=self.trans_tipo, values=["receita", "despesa"], width=15, state="readonly")
        self.cb_tipo.grid(row=1, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(form_frame, text="Valor:").grid(row=1, column=2, padx=(15, 5), pady=10, sticky="w")
        self.trans_valor = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.trans_valor, width=20).grid(row=1, column=3, padx=5, pady=10, sticky="w")

        ttk.Label(form_frame, text="Data:").grid(row=2, column=0, padx=(0, 5), pady=10, sticky="w")
        if DateEntry:
            self.trans_data = DateEntry(form_frame, width=18, 
                                        fieldbackground=BG_CARD, 
                                        foreground=FG_TEXT,
                                        headersbackground=ACCENT,
                                        headersforeground=BG_MAIN,
                                        selectbackground=ACCENT,
                                        selectforeground=BG_MAIN,
                                        date_pattern="yyyy-mm-dd",
                                        font=FONT_NORMAL)
        else:
            self.trans_data = ttk.Entry(form_frame, width=20)
        self.trans_data.grid(row=2, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(form_frame, text="Descrição:").grid(row=2, column=2, padx=(15, 5), pady=10, sticky="w")
        self.trans_desc = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.trans_desc, width=30).grid(row=2, column=3, padx=5, pady=10, sticky="ew")

        # Botão centralizado
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        ttk.Button(btn_frame, text="Adicionar Transação", style="Accent.TButton", command=self.add_transacao).pack()


        # Frame da Tabela
        table_frame = ttk.Frame(f, style="Card.TFrame", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("id", "conta", "categoria", "tipo", "valor", "data", "descricao")
        self.tree_transacoes = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree_transacoes.heading(c, text=c.capitalize())
            self.tree_transacoes.column(c, width=140, anchor="w")
        self.tree_transacoes.pack(fill=tk.BOTH, expand=True)

        self.load_transacoes()

    def add_transacao(self):
        conta_nome = self.trans_conta.get()
        categoria_nome = self.trans_categoria.get()
        tipo = self.trans_tipo.get()
        valor = self.trans_valor.get()
        data = self.trans_data.get()
        desc = self.trans_desc.get()

        if not (conta_nome and categoria_nome and tipo and valor):
            messagebox.showwarning("Aviso", "Preencha todos os campos obrigatórios!")
            return

        try:
            val = float(valor)
        except ValueError:
            messagebox.showerror("Erro", "Valor inválido!")
            return

        id_conta = self.contas_map.get(conta_nome)
        id_categoria = self.categorias_map.get(categoria_nome)
        self.db.insert_transacao(id_conta, id_categoria, tipo, val, data, desc)
        self.load_transacoes()
        self.refresh_dashboard()
        messagebox.showinfo("Sucesso", "Transação adicionada com sucesso!")

    def load_transacoes(self):
        for i in self.tree_transacoes.get_children():
            self.tree_transacoes.delete(i)
        for r in self.db.get_transacoes():
            self.tree_transacoes.insert("", "end", values=(r["id"], r["conta"], r["categoria"], r["tipo"], f"R$ {r['valor']:.2f}", r["data"], r["descricao"]))

    # =========================
    # CONTAS
    # =========================
    def _build_contas_tab(self):
        f = self.tab_contas
        ttk.Label(f, text="Gerenciar Contas", style="Title.TLabel").pack(anchor="w", padx=10, pady=10)

        # Frame do formulário
        form = ttk.Frame(f, style="Card.TFrame", padding=20)
        form.pack(fill="x", padx=10, pady=5)

        ttk.Label(form, text="Nome da Conta:").grid(row=0, column=0, padx=(0, 5), pady=10, sticky="w")
        self.conta_nome = tk.StringVar()
        ttk.Entry(form, textvariable=self.conta_nome, width=30).grid(row=0, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(form, text="Saldo Inicial:").grid(row=0, column=2, padx=(15, 5), pady=10, sticky="w")
        self.conta_saldo = tk.StringVar()
        ttk.Entry(form, textvariable=self.conta_saldo, width=15).grid(row=0, column=3, padx=5, pady=10, sticky="w")

        # Botões
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=1, column=0, columnspan=4, pady=10, sticky="w")
        ttk.Button(btn_frame, text="Adicionar Conta", style="Accent.TButton", command=self.add_conta).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="Excluir Selecionada", style="Secondary.TButton", command=self.delete_conta).pack(side=tk.LEFT)


        # Frame da Tabela
        table_frame = ttk.Frame(f, style="Card.TFrame", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("id", "nome", "saldo_inicial")
        self.tree_contas = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        self.tree_contas.heading("id", text="ID")
        self.tree_contas.heading("nome", text="Nome")
        self.tree_contas.heading("saldo_inicial", text="Saldo Inicial")
        self.tree_contas.column("id", width=50, anchor="w")
        self.tree_contas.column("nome", width=200, anchor="w")
        self.tree_contas.column("saldo_inicial", width=150, anchor="e")
        self.tree_contas.pack(fill=tk.BOTH, expand=True)

        self.load_contas()

    def add_conta(self):
        nome = self.conta_nome.get().strip()
        saldo = self.conta_saldo.get() or "0"

        if not nome:
            messagebox.showwarning("Aviso", "Informe o nome da conta.")
            return

        try:
            saldo = float(saldo)
        except ValueError:
            messagebox.showerror("Erro", "Saldo inválido!")
            return

        self.db.add_conta(nome, saldo)
        self.load_contas()
        self.refresh_dashboard()
        self.conta_nome.set("")
        self.conta_saldo.set("")
        messagebox.showinfo("Sucesso", "Conta adicionada com sucesso!")

    def delete_conta(self):
        sel = self.tree_contas.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma conta para excluir.")
            return
        id_conta = self.tree_contas.item(sel[0], "values")[0]
        self.db.delete_conta(id_conta)
        self.load_contas()
        self.refresh_dashboard()
        messagebox.showinfo("Sucesso", "Conta excluída com sucesso!")

    def load_contas(self):
        if hasattr(self, "tree_contas"):
            for i in self.tree_contas.get_children():
                self.tree_contas.delete(i)
        contas = self.db.get_contas()
        self.contas_map = {r["nome"]: r["id"] for r in contas}
        if hasattr(self, "cb_contas"):
            self.cb_contas["values"] = list(self.contas_map.keys())
        if hasattr(self, "tree_contas"):
            for r in contas:
                self.tree_contas.insert("", "end", values=(r["id"], r["nome"], f"R$ {r['saldo_inicial']:.2f}"))

    # =========================
    # CATEGORIAS
    # =========================
    def _build_categorias_tab(self):
        f = self.tab_categorias
        ttk.Label(f, text="Gerenciar Categorias", style="Title.TLabel").pack(anchor="w", padx=10, pady=10)

        # Frame do formulário
        form = ttk.Frame(f, style="Card.TFrame", padding=20)
        form.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(form, text="Nome:").grid(row=0, column=0, padx=(0, 5), pady=10, sticky="w")
        self.cat_nome = tk.StringVar()
        ttk.Entry(form, textvariable=self.cat_nome, width=30).grid(row=0, column=1, padx=5, pady=10, sticky="w")
        
        ttk.Label(form, text="Tipo:").grid(row=0, column=2, padx=(15, 5), pady=10, sticky="w")
        self.cat_tipo = tk.StringVar()
        ttk.Combobox(form, textvariable=self.cat_tipo, values=["receita", "despesa"], width=15, state="readonly").grid(row=0, column=3, padx=5, pady=10, sticky="w")

        # Botões
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=1, column=0, columnspan=4, pady=10, sticky="w")
        ttk.Button(btn_frame, text="Adicionar Categoria", style="Accent.TButton", command=self.add_categoria).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="Excluir Selecionada", style="Secondary.TButton", command=self.delete_categoria).pack(side=tk.LEFT)

        # Frame da Tabela
        table_frame = ttk.Frame(f, style="Card.TFrame", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("id", "nome", "tipo")
        self.tree_categorias = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        self.tree_categorias.heading("id", text="ID")
        self.tree_categorias.heading("nome", text="Nome")
        self.tree_categorias.heading("tipo", text="Tipo")
        self.tree_categorias.column("id", width=50, anchor="w")
        self.tree_categorias.column("nome", width=200, anchor="w")
        self.tree_categorias.column("tipo", width=100, anchor="w")
        self.tree_categorias.pack(fill=tk.BOTH, expand=True)

        self.load_categorias()

    def add_categoria(self):
        nome = self.cat_nome.get().strip()
        tipo = self.cat_tipo.get()
        if not nome or not tipo:
            messagebox.showwarning("Aviso", "Preencha todos os campos.")
            return
        self.db.add_categoria(nome, tipo)
        self.load_categorias()
        self.refresh_dashboard()
        self.cat_nome.set("")
        self.cat_tipo.set("")
        messagebox.showinfo("Sucesso", "Categoria adicionada com sucesso!")

    def delete_categoria(self):
        sel = self.tree_categorias.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma categoria.")
            return
        id_categoria = self.tree_categorias.item(sel[0], "values")[0]
        self.db.delete_categoria(id_categoria)
        self.load_categorias()
        self.refresh_dashboard()
        messagebox.showinfo("Sucesso", "Categoria excluída com sucesso!")

    def load_categorias(self):
        if hasattr(self, "tree_categorias"):
            for i in self.tree_categorias.get_children():
                self.tree_categorias.delete(i)
        categorias = self.db.get_categorias()
        self.categorias_map = {r["nome"]: r["id"] for r in categorias}
        if hasattr(self, "cb_categorias"):
            self.cb_categorias["values"] = list(self.categorias_map.keys())
        if hasattr(self, "cb_rel_cat"):
            self.cb_rel_cat["values"] = list(self.categorias_map.keys())
        if hasattr(self, "tree_categorias"):
            for r in categorias:
                self.tree_categorias.insert("", "end", values=(r["id"], r["nome"], r["tipo"]))

    # =========================
    # RELATÓRIOS
    # =========================
    def _build_relatorios_tab(self):
        f = self.tab_relatorios
        ttk.Label(f, text="Relatórios Financeiros", style="Title.TLabel").pack(anchor="w", padx=10, pady=10)

        # Frame de filtros
        filter_frame = ttk.Frame(f, style="Card.TFrame", padding=20)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(filter_frame, text="Calcular Saldo Total Atual", style="Accent.TButton", command=self.show_saldo_total).pack(anchor="w")

        ttk.Label(filter_frame, text="Filtrar Transações por Categoria:", font=FONT_BOLD_M).pack(anchor="w", pady=(20, 5))
        self.cb_rel_cat = ttk.Combobox(filter_frame, width=30, state="readonly")
        self.cb_rel_cat.pack(anchor="w", pady=5)
        ttk.Button(filter_frame, text="Ver Transações", style="Secondary.TButton", command=self.show_transacoes_categoria).pack(anchor="w", pady=5)

        # Frame da Tabela
        table_frame = ttk.Frame(f, style="Card.TFrame", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        cols = ("id", "conta", "categoria", "tipo", "valor", "data", "descricao")
        self.tree_relatorios = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree_relatorios.heading(c, text=c.capitalize())
            self.tree_relatorios.column(c, width=150, anchor="w")
        self.tree_relatorios.pack(fill=tk.BOTH, expand=True)

    def show_saldo_total(self):
        saldo = self.db.get_saldo_total()
        messagebox.showinfo("Saldo Total", f"Saldo atual: R$ {saldo:.2f}")

    def show_transacoes_categoria(self):
        cat_nome = self.cb_rel_cat.get()
        if not cat_nome:
            messagebox.showwarning("Aviso", "Selecione uma categoria.")
            return
        id_categoria = self.categorias_map.get(cat_nome)
        trans = self.db.get_transacoes_por_categoria(id_categoria)
        
        tree = self.tree_relatorios
        for i in tree.get_children():
            tree.delete(i)
        for r in trans:
            tree.insert("", "end", values=(r["id"], r["conta"], r["categoria"], r["tipo"], f"R$ {r['valor']:.2f}", r["data"], r["descricao"]))

    # =========================
    # DASHBOARD REFRESH
    # =========================
    def refresh_dashboard(self):
        saldos = self.db.get_saldo_total()
        receitas = self.db.get_total_por_tipo("receita")
        despesas = self.db.get_total_por_tipo("despesa")
        
        self.kpi_receita.config(text=f"R$ {receitas:.2f}")
        self.kpi_despesa.config(text=f"R$ {despesas:.2f}")
        self.kpi_saldo.config(text=f"R$ {saldos:.2f}")
        
        self._update_charts()