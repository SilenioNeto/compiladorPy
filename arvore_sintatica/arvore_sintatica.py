class AST:
    pass

class Programa(AST):
    def __init__(self, declaracoes):
        self.declaracoes = declaracoes

    def __repr__(self):
        return f"Programa({self.declaracoes})"

class DeclaracaoVariavel(AST):
    def __init__(self, tipo, id):
        self.tipo = tipo
        self.id = id

    def __repr__(self):
        return f"Declaracao({self.tipo}, {self.id})"

class Atribuicao(AST):
    def __init__(self, id, expressao):
        self.id = id
        self.expressao = expressao

    def __repr__(self):
        return f"Atribuicao({self.id}, {self.expressao})"

class If(AST):
    def __init__(self, condicao, bloco_if, bloco_else=None):
        self.condicao = condicao
        self.bloco_if = bloco_if
        self.bloco_else = bloco_else

    def __repr__(self):
        return f"If({self.condicao}, {self.bloco_if}, {self.bloco_else})"

class While(AST):
    def __init__(self, condicao, bloco):
        self.condicao = condicao
        self.bloco = bloco

    def __repr__(self):
        return f"While({self.condicao}, {self.bloco})"

class Print(AST):
    def __init__(self, expressao):
        self.expressao = expressao

    def __repr__(self):
        return f"Print({self.expressao})"

class Read(AST):
    def __init__(self, id):
        self.id = id

    def __repr__(self):
        return f"Read({self.id})"

class BinOp(AST):
    def __init__(self, esquerda, operador, direita):
        self.esquerda = esquerda
        self.operador = operador
        self.direita = direita

    def __repr__(self):
        return f"BinOp({self.esquerda} {self.operador} {self.direita})"

class Numero(AST):
    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return f"Num({self.valor})"

class Booleano(AST):
    def __init__(self, valor):
        self.valor = valor  # True ou False

    def __repr__(self):
        return f"Bool({self.valor})"

class Identificador(AST):
    def __init__(self, nome):
        self.nome = nome

    def __repr__(self):
        return f"Id({self.nome})"

class Texto(AST):
    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return f"Texto({self.valor})"
