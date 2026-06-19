import re
from utils.erros import ErroLexico

# Palavras reservadas da linguagem
reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'print': 'PRINT',
    'read': 'READ',
    'true': 'TRUE',
    'false': 'FALSE',
    'int': 'TIPO_INT',
    'bool': 'TIPO_BOOL'
}

# Lista com todos os tipos de tokens
tokens = [
    'ID', 'NUMERO', 'STRING',
    'MAIS', 'MENOS', 'VEZES', 'DIVISAO',
    'IGUAL_IGUAL', 'DIFERENTE', 'MENOR', 'MAIOR', 'ATRIBUICAO',
    'ABRE_PAREN', 'FECHA_PAREN',
    'ABRE_CHAVE', 'FECHA_CHAVE',
    'PONTO_VIRGULA'
] + list(reserved.values())

class Token:
    # Representa um token do analisador lexico
    def __init__(self, tipo, valor, linha, posicao):
        self.type = tipo
        self.value = valor
        self.lineno = linha
        self.lexpos = posicao

    def __repr__(self):
        return f"LexToken({self.type},{self.value!r},{self.lineno},{self.lexpos})"

class Lexer:
    # Analisador lexico manual feito com expressao regular (regex)
    # A ideia aqui é ler o arquivo todo de uma vez e ir casando os padroes
    def __init__(self):
        self.tokens_gerados = []
        self.index = 0
        self.lineno = 1
        self.data = ""

    def input(self, data):
        self.data = data
        self.index = 0
        self.lineno = 1
        self.tokens_gerados = []
        self._analisar()

    def _analisar(self):
        # Mapeamento de cada token pra regex correspondente
        # A ordem importa, coisas mais especificas (como == ou !=) vem antes das gerais
        spec = [
            ('COMMENT_ML', r'/\*[\s\S]*?\*/'), # Comentarios multilinha /* ... */
            ('COMMENT_SL', r'//.*'),          # Comentarios simples // ...
            ('STRING',     r'"[^"]*"'),        # Cadeias de caracteres (strings)
            ('IGUAL_IGUAL', r'=='),
            ('DIFERENTE',   r'!='),
            ('MAIS',        r'\+'),
            ('MENOS',       r'-'),
            ('VEZES',       r'\*'),
            ('DIVISAO',     r'/'),
            ('MENOR',       r'<'),
            ('MAIOR',       r'>'),
            ('ATRIBUICAO',  r'='),
            ('ABRE_PAREN',  r'\('),
            ('FECHA_PAREN', r'\)'),
            ('ABRE_CHAVE',  r'\{'),
            ('FECHA_CHAVE', r'\}'),
            ('PONTO_VIRGULA', r';'),
            ('NUMERO',      r'\d+'),
            ('ID',          r'[a-zA-Z_][a-zA-Z_0-9]*'),
            ('NEWLINE',     r'\n+'),
            ('SKIP',        r'[ \t\r]+'),       # Espacos vazios/tabulacao ignorados
            ('MISMATCH',    r'.'),              # Qualquer outro caracter invalido
        ]
        
        # Junta todas as regras em uma unica regex gigante com named groups
        regex_string = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in spec)
        scanner = re.compile(regex_string)
        
        pos = 0
        tamanho = len(self.data)
        
        # Laco principal que varre a string inteira
        while pos < tamanho:
            match = scanner.match(self.data, pos)
            if not match:
                raise ErroLexico(f"Caractere ilegal '{self.data[pos]}'", linha=self.lineno)
            
            tipo = match.lastgroup
            valor = match.group(tipo)
            
            # Trata quebra de linha para atualizar o contador
            if tipo == 'NEWLINE':
                self.lineno += len(valor)
            elif tipo == 'COMMENT_ML':
                self.lineno += valor.count('\n')
            elif tipo == 'COMMENT_SL' or tipo == 'SKIP':
                # Ignora comentarios e espacamentos
                pass
            elif tipo == 'MISMATCH':
                # Se cair aqui, achou algum caracter que nao bate com nenhuma regra
                raise ErroLexico(f"Caractere ilegal '{valor}'", linha=self.lineno)
            else:
                # Trata tokens especificos
                if tipo == 'NUMERO':
                    valor_token = int(valor) # Converte pra int do python pra facilitar
                elif tipo == 'ID':
                    # Importante: verifica se o identificador nao é na verdade uma palavra reservada
                    tipo = reserved.get(valor, 'ID')
                    valor_token = valor
                else:
                    valor_token = valor
                
                # print(f"[DEBUG LEXICO] Token: {tipo} | Valor: {valor_token} | Linha: {self.lineno}")
                self.tokens_gerados.append(Token(tipo, valor_token, self.lineno, pos))
                
            pos = match.end()

    def token(self):
        # Retorna o próximo token da lista de forma sequencial (consumo)
        if self.index < len(self.tokens_gerados):
            tok = self.tokens_gerados[self.index]
            self.index += 1
            return tok
        return None

# Instancia global do lexer
lexer = Lexer()

def testar_lexer(codigo_fonte):
    # Retorna todos os tokens em uma lista
    lexer.input(codigo_fonte)
    res = []
    while True:
        tok = lexer.token()
        if not tok:
            break
        res.append(tok)
    return res
