import sys
from analisador_lexico.lexico import lexer, testar_lexer
from analisador_sintatico.sintatico import testar_parser
from analise_semantica.semantico import AnalisadorSemantico
from representacao_intermediaria.gerador_ir import GeradorIR
from gerador.gerador_codigo import GeradorMIPS
from utils.erros import CompiladorErro

# Funcao utilitaria pra debugar se der ruim
# def debugar_tokens(tokens):
#     print("--- DEBUG TOKENS ---")
#     for t in tokens:
#         print(f"Tipo: {t.type} | Valor: {t.value} | Linha: {t.lineno}")
#     print("--------------------")

def compilar(caminho_arquivo):
    try:
        # Abre o arquivo com o codigo fonte da linguagem SiLeng
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            codigo = f.read()
    except FileNotFoundError:
        print(f"Erro: Arquivo '{caminho_arquivo}' não encontrado.")
        return

    print("=== INICIANDO COMPILAÇÃO ===")
    
    try:
        # 1. Análise Léxica (Apenas para demonstração dos tokens gerados)
        # O lexer vai ler caracter por caractere (usando regex) e quebra em tokens
        print("\n--- 1. Análise Léxica ---")
        tokens = testar_lexer(codigo)
        # debug: debugar_tokens(tokens)
        for t in tokens:
            print(t)

        # 2. Análise Sintática (AST)
        # O parser consome os tokens e monta a arvore sintatica abstrata (AST)
        print("\n--- 2. Análise Sintática (AST) ---")
        ast = testar_parser(codigo)
        if not ast:
            print("Erro sintático: Não foi possível construir a árvore sintática.")
            return
        # print("DEBUG: AST gerada:")
        print(ast)

        # 3. Análise Semântica
        # Verifica se as variaveis foram declaradas, tipos batem, etc.
        print("\n--- 3. Análise Semântica ---")
        semantico = AnalisadorSemantico()
        semantico.analisar(ast)
        
        # Mostra o resultado da tabela de simbolos gerada durante a checagem
        print("Tabela de Símbolos gerada:")
        for k, v in semantico.tabela_simbolos.items():
            print(f"  {k}: {v}")
        print("Análise semântica concluída sem erros.")

        # 4. Geração de Código Intermediário (TAC)
        # Traduz a AST em instrucoes de tres enderecos (TAC)
        print("\n--- 4. Geração de Código Intermediário (TAC) ---")
        gerador_ir = GeradorIR()
        tac = gerador_ir.gerar(ast)
        for i, inst in enumerate(tac):
            print(f"{i}: {inst}")

        # 5. Geração de Código Final (MIPS)
        # Mapeia as instrucoes TAC para Assembly MIPS de verdade
        print("\n--- 5. Geração de Código Assembly (MIPS) ---")
        gerador_mips = GeradorMIPS(tac, semantico.tabela_simbolos)
        codigo_mips = gerador_mips.gerar()
        
        # Salva o arquivo final com extensao .s na mesma pasta
        saida_mips = caminho_arquivo.replace('.lang', '.s')
        # TODO: verificar se o arquivo ja existe e se quer sobrescrever
        with open(saida_mips, 'w', encoding='utf-8') as f:
            f.write(codigo_mips)
            
        print(codigo_mips)
        print(f"\nCompilação finalizada, código salvo em '{saida_mips}'.")

    except CompiladorErro as e:
        print(f"\nErro de Compilação: {e}")
    except Exception as e:
        # Captura erros inesperados de implementacao (bugs do compilador)
        print(f"\nErro Interno do Compilador: {e}")

if __name__ == '__main__':
    # Modificacao simples pra aceitar o argumento via linha de comando
    if len(sys.argv) < 2:
        print("Uso: python principal.py <arquivo.lang>")
    else:
        compilar(sys.argv[1])
