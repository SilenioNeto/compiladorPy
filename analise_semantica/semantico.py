from arvore_sintatica.arvore_sintatica import *
from utils.erros import ErroSemantico

class AnalisadorSemantico:
    # Analisador semantico que valida as regras de contexto da linguagem.
    # Ex: variavel ja declarada, tipo incompativel, etc.
    # Usa o design pattern Visitor (ou algo parecido/simplificado rodando o analisar recursivo)
    def __init__(self):
        self.tabela_simbolos = {} # Guarda o tipo de cada variavel declarada

    def analisar(self, no):
        # print(f"[DEBUG SEMANTICO] Visitando no do tipo: {type(no).__name__}")
        if isinstance(no, Programa):
            return self.visitar_Programa(no)
        elif isinstance(no, DeclaracaoVariavel):
            return self.visitar_DeclaracaoVariavel(no)
        elif isinstance(no, Atribuicao):
            return self.visitar_Atribuicao(no)
        elif isinstance(no, If):
            return self.visitar_If(no)
        elif isinstance(no, While):
            return self.visitar_While(no)
        elif isinstance(no, Print):
            return self.visitar_Print(no)
        elif isinstance(no, Read):
            return self.visitar_Read(no)
        elif isinstance(no, BinOp):
            return self.visitar_BinOp(no)
        elif isinstance(no, Numero):
            return self.visitar_Numero(no)
        elif isinstance(no, Booleano):
            return self.visitar_Booleano(no)
        elif isinstance(no, Identificador):
            return self.visitar_Identificador(no)
        elif isinstance(no, Texto):
            return self.visitar_Texto(no)
        else:
            raise Exception("Nó desconhecido na análise semântica")

    def visitar_Programa(self, no):
        for decl in no.declaracoes:
            self.analisar(decl)

    def visitar_DeclaracaoVariavel(self, no):
        # Se a variavel ja existe na tabela de simbolos, da erro de re-declaracao
        if no.id in self.tabela_simbolos:
            raise ErroSemantico(f"Variável '{no.id}' já declarada.")
        # Registra a variavel com seu respectivo tipo ('int' ou 'bool')
        self.tabela_simbolos[no.id] = no.tipo

    def visitar_Atribuicao(self, no):
        # A variavel destino da atribuicao ja precisa ter sido declarada antes!
        if no.id not in self.tabela_simbolos:
            raise ErroSemantico(f"Variável '{no.id}' não declarada.")
        
        tipo_expr = self.analisar(no.expressao)
        tipo_var = self.tabela_simbolos[no.id]

        # Checagem de tipo (Type Checking)
        if tipo_var != tipo_expr:
            raise ErroSemantico(f"Atribuição inválida: variável '{no.id}' é do tipo '{tipo_var}', mas a expressão é do tipo '{tipo_expr}'.")

    def visitar_If(self, no):
        tipo_cond = self.analisar(no.condicao)
        if tipo_cond != 'bool':
            raise ErroSemantico(f"A condição do 'if' deve ser 'bool', encontrada '{tipo_cond}'.")
        
        for comando in no.bloco_if:
            self.analisar(comando)
        
        if no.bloco_else:
            for comando in no.bloco_else:
                self.analisar(comando)

    def visitar_While(self, no):
        tipo_cond = self.analisar(no.condicao)
        if tipo_cond != 'bool':
            raise ErroSemantico(f"A condição do 'while' deve ser 'bool', encontrada '{tipo_cond}'.")
        
        for comando in no.bloco:
            self.analisar(comando)

    def visitar_Print(self, no):
        self.analisar(no.expressao)

    def visitar_Read(self, no):
        if no.id not in self.tabela_simbolos:
            raise ErroSemantico(f"Variável '{no.id}' não declarada na leitura.")

    def visitar_BinOp(self, no):
        tipo_esq = self.analisar(no.esquerda)
        tipo_dir = self.analisar(no.direita)

        if no.operador in ['+', '-', '*', '/']:
            if tipo_esq != 'int' or tipo_dir != 'int':
                raise ErroSemantico(f"Operador '{no.operador}' exige tipos 'int', encontrado '{tipo_esq}' e '{tipo_dir}'.")
            return 'int'
        
        elif no.operador in ['<', '>', '==', '!=']:
            if tipo_esq != tipo_dir:
                raise ErroSemantico(f"Operador '{no.operador}' exige tipos iguais, encontrado '{tipo_esq}' e '{tipo_dir}'.")
            return 'bool'
        
        raise ErroSemantico(f"Operador desconhecido '{no.operador}'.")

    def visitar_Numero(self, no):
        return 'int'

    def visitar_Booleano(self, no):
        return 'bool'

    def visitar_Texto(self, no):
        return 'string'

    def visitar_Identificador(self, no):
        if no.nome not in self.tabela_simbolos:
            raise ErroSemantico(f"Variável '{no.nome}' não declarada.")
        return self.tabela_simbolos[no.nome]
