"""
models.py — FinançaSimples
Define classes de modelo simples (opcional).
"""

class Categoria:
    def __init__(self, id, nome, tipo):
        self.id = id
        self.nome = nome
        self.tipo = tipo


class Conta:
    def __init__(self, id, nome, saldo_inicial):
        self.id = id
        self.nome = nome
        self.saldo_inicial = saldo_inicial


class Transacao:
    def __init__(self, id, id_conta, id_categoria, tipo, valor, data, descricao):
        self.id = id
        self.id_conta = id_conta
        self.id_categoria = id_categoria
        self.tipo = tipo
        self.valor = valor
        self.data = data
        self.descricao = descricao
