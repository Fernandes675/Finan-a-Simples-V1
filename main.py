"""
main.py — FinançaSimples
Ponto de entrada da aplicação.
"""

import tkinter as tk
from db_manager import DBManager
from gui import AppGUI


def main():
    """Função principal da aplicação"""
    root = tk.Tk()
    db = DBManager("financas.db")

    # Inicializa a interface principal
    app = AppGUI(root, db)

    # Fecha corretamente o banco ao sair
    root.protocol("WM_DELETE_WINDOW", lambda: on_close(root, db))
    root.mainloop()


def on_close(root, db):
    """Fecha o banco e encerra o app"""
    try:
        db.close()
    except Exception as e:
        print("Erro ao fechar o banco:", e)
    root.destroy()


if __name__ == "__main__":
    main()
