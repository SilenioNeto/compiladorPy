from analisador_lexico.lexico import tokens
from arvore_sintatica.arvore_sintatica import *
from utils.erros import ErroSintatico

class Parser:
    # Analisador sintatico recursivo descendente manual.
    # Cada regra da gramatica é traduzida em um metodo Python.
    # Ex: analisar_programa(), analisar_declaracao(), etc.
    def __init__(self):
        self.lexer = None
        self.token_atual = None

    def parse(self, codigo_fonte, lexer=None):
        # Inicializa o lexer com o codigo de entrada
        if lexer is None:
            from analisador_lexico.lexico import lexer as default_lexer
            lexer = default_lexer
        self.lexer = lexer
        self.lexer.input(codigo_fonte)
        self.consumir()  # Puxa o primeirissimo token pra iniciar o parsing
        
        ast = self.analisar_programa()
        
        # Se terminar de parsear e ainda tiver token, deu erro
        if self.token_atual is not None:
            self.erro(f"Erro de sintaxe próximo a '{self.token_atual.value}'")
            
        return ast

    def consumir(self, tipo_esperado=None):
        # Metodo auxiliar para avancar para o proximo token da fila.
        # Se passarmos o tipo_esperado, ele faz um "casamento" (match). Se nao bater, lanca erro.
        # print(f"[DEBUG PARSER] Consumindo token: {self.token_atual} | Esperado: {tipo_esperado}")
        if tipo_esperado and (self.token_atual is None or self.token_atual.type != tipo_esperado):
            if self.token_atual:
                self.erro(f"Erro de sintaxe próximo a '{self.token_atual.value}'")
            else:
                self.erro("Erro de sintaxe no final do arquivo")
        self.token_atual = self.lexer.token()

    def erro(self, mensagem=None):
        # Lanca excecao customizada para erro sintatico com linha
        if self.token_atual:
            msg = mensagem if mensagem else f"Erro de sintaxe próximo a '{self.token_atual.value}'"
            raise ErroSintatico(msg, linha=self.token_atual.lineno)
        else:
            msg = mensagem if mensagem else "Erro de sintaxe no final do arquivo"
            raise ErroSintatico(msg)

    def analisar_programa(self):
        # programa -> declaracoes_lista
        decls = self.analisar_declaracoes_lista()
        return Programa(decls)

    def analisar_declaracoes_lista(self):
        # declaracoes_lista -> declaracao declaracoes_lista | declaracao
        decls = []
        if self.token_atual is None:
            self.erro()
            
        # Continua analisando enquanto encontrar tokens válidos para início de declaração/comando
        while self.token_atual is not None and self.token_atual.type in ('TIPO_INT', 'TIPO_BOOL', 'ID', 'IF', 'WHILE', 'PRINT', 'READ'):
            decls.append(self.analisar_declaracao())
        return decls

    def analisar_declaracao(self):
        # declaracao -> tipo ID ; | comando
        if self.token_atual.type in ('TIPO_INT', 'TIPO_BOOL'):
            tipo = self.token_atual.value
            self.consumir()
            var_id = self.token_atual.value
            self.consumir('ID')
            self.consumir('PONTO_VIRGULA')
            return DeclaracaoVariavel(tipo, var_id)
        else:
            return self.analisar_comando()

    def analisar_comando(self):
        # comando -> atribuicao | condicional | laco | impressao | leitura
        tipo = self.token_atual.type
        if tipo == 'ID':
            return self.analisar_atribuicao()
        elif tipo == 'IF':
            return self.analisar_condicional()
        elif tipo == 'WHILE':
            return self.analisar_laco()
        elif tipo == 'PRINT':
            return self.analisar_impressao()
        elif tipo == 'READ':
            return self.analisar_leitura()
        else:
            self.erro()

    def analisar_atribuicao(self):
        # atribuicao -> ID = expressao ;
        var_id = self.token_atual.value
        self.consumir('ID')
        self.consumir('ATRIBUICAO')
        expr = self.analisar_expressao()
        self.consumir('PONTO_VIRGULA')
        return Atribuicao(var_id, expr)

    def analisar_bloco(self):
        # bloco -> { declaracoes_lista }
        self.consumir('ABRE_CHAVE')
        decls = self.analisar_declaracoes_lista()
        self.consumir('FECHA_CHAVE')
        return decls

    def analisar_condicional(self):
        # condicional -> if ( expressao ) bloco [else bloco]
        self.consumir('IF')
        self.consumir('ABRE_PAREN')
        cond = self.analisar_expressao()
        self.consumir('FECHA_PAREN')
        bloco_if = self.analisar_bloco()
        bloco_else = None
        if self.token_atual is not None and self.token_atual.type == 'ELSE':
            self.consumir('ELSE')
            bloco_else = self.analisar_bloco()
        return If(cond, bloco_if, bloco_else)

    def analisar_laco(self):
        # laco -> while ( expressao ) bloco
        self.consumir('WHILE')
        self.consumir('ABRE_PAREN')
        cond = self.analisar_expressao()
        self.consumir('FECHA_PAREN')
        bloco = self.analisar_bloco()
        return While(cond, bloco)

    def analisar_impressao(self):
        # impressao -> print ( expressao ) ;
        self.consumir('PRINT')
        self.consumir('ABRE_PAREN')
        expr = self.analisar_expressao()
        self.consumir('FECHA_PAREN')
        self.consumir('PONTO_VIRGULA')
        return Print(expr)

    def analisar_leitura(self):
        # leitura -> read ( ID ) ;
        self.consumir('READ')
        self.consumir('ABRE_PAREN')
        var_id = self.token_atual.value
        self.consumir('ID')
        self.consumir('FECHA_PAREN')
        self.consumir('PONTO_VIRGULA')
        return Read(var_id)

    def analisar_expressao(self):
        # expressao com menor precedência (relacional)
        return self.expressao_relacional()

    def expressao_relacional(self):
        # expressao -> expressao (== | != | < | >) expressao
        no = self.expressao_aditiva()
        while self.token_atual is not None and self.token_atual.type in ('IGUAL_IGUAL', 'DIFERENTE', 'MENOR', 'MAIOR'):
            op = self.token_atual.value
            self.consumir()
            dir = self.expressao_aditiva()
            no = BinOp(no, op, dir)
        return no

    def expressao_aditiva(self):
        # expressao -> expressao (+ | -) expressao
        no = self.expressao_multiplicativa()
        while self.token_atual is not None and self.token_atual.type in ('MAIS', 'MENOS'):
            op = self.token_atual.value
            self.consumir()
            dir = self.expressao_multiplicativa()
            no = BinOp(no, op, dir)
        return no

    def expressao_multiplicativa(self):
        # expressao -> expressao (* | /) expressao
        no = self.expressao_primaria()
        while self.token_atual is not None and self.token_atual.type in ('VEZES', 'DIVISAO'):
            op = self.token_atual.value
            self.consumir()
            dir = self.expressao_primaria()
            no = BinOp(no, op, dir)
        return no

    def expressao_primaria(self):
        # fatores, identificadores ou subexpressões agrupadas
        if self.token_atual is None:
            self.erro("Expressão incompleta")
            
        tipo = self.token_atual.type
        if tipo == 'NUMERO':
            val = self.token_atual.value
            self.consumir('NUMERO')
            return Numero(val)
        elif tipo == 'TRUE':
            self.consumir('TRUE')
            return Booleano(True)
        elif tipo == 'FALSE':
            self.consumir('FALSE')
            return Booleano(False)
        elif tipo == 'ID':
            val = self.token_atual.value
            self.consumir('ID')
            return Identificador(val)
        elif tipo == 'STRING':
            val = self.token_atual.value
            self.consumir('STRING')
            return Texto(val)
        elif tipo == 'ABRE_PAREN':
            self.consumir('ABRE_PAREN')
            no = self.analisar_expressao()
            self.consumir('FECHA_PAREN')
            return no
        else:
            self.erro()

class ParserWrapper:
    def parse(self, codigo_fonte, lexer=None):
        p = Parser()
        return p.parse(codigo_fonte, lexer=lexer)

# Instância global para compatibilidade com outros módulos
parser = ParserWrapper()

def testar_parser(codigo_fonte):
    # Executa a análise sintática e retorna a AST
    from analisador_lexico.lexico import lexer
    return parser.parse(codigo_fonte, lexer=lexer)
