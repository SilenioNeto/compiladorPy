from arvore_sintatica.arvore_sintatica import *

class GeradorIR:
    # Gerador de Codigo Intermediario (Representacao Intermediaria - IR).
    # Traduz a AST em instrucoes simplificadas de 3 enderecos (TAC).
    # t1 = a + b
    # t2 = t1 * c
    def __init__(self):
        self.instrucoes = []
        self.temp_count = 0 # Contador para temporarios t1, t2, t3...
        self.label_count = 0 # Contador para labels L1, L2, L3...

    def novo_temp(self):
        # Gera uma variavel temporaria unica
        self.temp_count += 1
        return f"t{self.temp_count}"

    def novo_label(self):
        # Gera um rotulo de salto (label) unico
        self.label_count += 1
        return f"L{self.label_count}"

    def adicionar(self, instrucao):
        # print(f"[DEBUG IR] Gerada instrucao TAC: {instrucao}")
        self.instrucoes.append(instrucao)

    def gerar(self, no):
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
            raise Exception("Gerador IR: Nó não suportado")

    def visitar_Programa(self, no):
        for decl in no.declaracoes:
            self.gerar(decl)
        return self.instrucoes

    def visitar_DeclaracaoVariavel(self, no):
        # Apenas alocação semântica, não precisamos gerar código intermediário explícito para tipagem aqui,
        # a menos que precisemos inicializar.
        pass

    def visitar_Atribuicao(self, no):
        resultado = self.gerar(no.expressao)
        self.adicionar(f"{no.id} = {resultado}")

    def visitar_If(self, no):
        condicao = self.gerar(no.condicao)
        label_true = self.novo_label()
        label_false = self.novo_label()
        label_end = self.novo_label()

        self.adicionar(f"if {condicao} goto {label_true}")
        self.adicionar(f"goto {label_false}")
        self.adicionar(f"{label_true}:")
        
        for comando in no.bloco_if:
            self.gerar(comando)
        
        self.adicionar(f"goto {label_end}")
        self.adicionar(f"{label_false}:")
        
        if no.bloco_else:
            for comando in no.bloco_else:
                self.gerar(comando)
        
        self.adicionar(f"{label_end}:")

    def visitar_While(self, no):
        label_start = self.novo_label()
        label_body = self.novo_label()
        label_end = self.novo_label()

        self.adicionar(f"{label_start}:")
        condicao = self.gerar(no.condicao)
        
        self.adicionar(f"if {condicao} goto {label_body}")
        self.adicionar(f"goto {label_end}")
        self.adicionar(f"{label_body}:")
        
        for comando in no.bloco:
            self.gerar(comando)
            
        self.adicionar(f"goto {label_start}")
        self.adicionar(f"{label_end}:")

    def visitar_Print(self, no):
        res = self.gerar(no.expressao)
        self.adicionar(f"print {res}")

    def visitar_Read(self, no):
        self.adicionar(f"read {no.id}")

    def visitar_BinOp(self, no):
        esq = self.gerar(no.esquerda)
        dir = self.gerar(no.direita)
        temp = self.novo_temp()
        self.adicionar(f"{temp} = {esq} {no.operador} {dir}")
        return temp

    def visitar_Numero(self, no):
        return str(no.valor)

    def visitar_Booleano(self, no):
        return 'true' if no.valor else 'false'

    def visitar_Texto(self, no):
        return no.valor

    def visitar_Identificador(self, no):
        return no.nome
