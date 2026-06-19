class CompiladorErro(Exception):
    def __init__(self, mensagem, linha=None):
        self.mensagem = mensagem
        self.linha = linha
        super().__init__(self.__str__())

    def __str__(self):
        if self.linha:
            return f"[{self.__class__.__name__}] Linha {self.linha}: {self.mensagem}"
        return f"[{self.__class__.__name__}]: {self.mensagem}"

class ErroLexico(CompiladorErro):
    pass

class ErroSintatico(CompiladorErro):
    pass

class ErroSemantico(CompiladorErro):
    pass
