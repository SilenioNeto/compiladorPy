# Compilador SiLeng (Python)

Este projeto implementa um compilador didático completo para a linguagem **SiLeng**, utilizando implementações manuais de um analisador léxico baseado em expressões regulares nativas e um analisador sintático recursivo descendente. O projeto cobre todas as fases de um compilador clássico, desde a leitura do código-fonte até a geração de código final em Assembly MIPS.

## Estrutura e Etapas

O compilador segue o pipeline clássico, implementado nos seguintes módulos:

1. **Análise Léxica (`analisador_lexico/lexico.py`)**
   - Transforma o código-fonte em *tokens*.
   - Utiliza expressões regulares (módulo `re`) para identificar palavras reservadas (`if`, `while`, `int`, etc.), identificadores, operadores numéricos e ignorar comentários/espaços.

2. **Análise Sintática (`analisador_sintatico/sintatico.py` e `arvore_sintatica/arvore_sintatica.py`)**
   - Agrupa tokens em estruturas gramaticais construindo a **Árvore de Sintaxe Abstrata (AST)**.
   - Implementa um analisador sintático recursivo descendente manual com prioridade de precedência de operadores.

3. **Análise Semântica (`analise_semantica/semantico.py`)**
   - Visita a AST validando as lógicas do programa.
   - Constrói a **Tabela de Símbolos**, impede o uso de variáveis não declaradas e garante que os tipos em operações aritméticas ou atribuições sejam compatíveis (Type Checking).

4. **Geração de Código Intermediário / IR (`representacao_intermediaria/gerador_ir.py`)**
   - Traduz a AST em **Código de Três Endereços (TAC)**, uma linguagem independente de máquina onde cada instrução computa uma operação básica em uma variável temporária ou realiza saltos (`goto` / `if goto`).

5. **Geração de Código Final MIPS (`gerador/gerador_codigo.py`)**
   - Mapeia o TAC gerado para instruções da arquitetura **Assembly MIPS** (`.data`, `.text`, registradores, syscalls para I/O).

## Escopo da Linguagem (SiLeng)

- **Tipos de Dados:** `int` e `bool`.
- **Controle de Fluxo:** `if` / `else` e `while`.
- **Operações:** `+`, `-`, `*`, `/`, `>`, `<`, `==`, `!=`.
- **E/S:** Comandos `print(var)` e `read(var)`.

## Como Executar

### 1. Requisitos
Certifique-se de ter o Python 3 instalado. Nenhuma outra dependência de terceiros é necessária.

### 2. Executando o Compilador
Para compilar um código-fonte, utilize o script `main.py` fornecendo o caminho para o arquivo `.lang`:

```bash
python main.py teste/programa.lang
```

O compilador imprimirá cada uma das fases de tradução no terminal (Tokens, AST, Tabela de Símbolos, TAC e o Assembly) e gerará um arquivo de saída (ex: `teste/programa.s`) com o código MIPS pronto para ser executado em simuladores como o **SPIM** ou **MARS**.

### 3. Executando a Bateria de Testes
Para facilitar a validação rápida de todos os cenários (casos de sucesso e casos com erros propositais esperados), você pode executar o script automatizado:

```bash
python rodar_testes.py
```

O script testará automaticamente os arquivos sob a pasta `teste/`:
- `programa.lang`: Fluxo padrão de sucesso.
- `programa_leitura.lang`: Fluxo padrão de leitura (sucesso).
- `erro_sintatico.lang`: Testa a detecção de erros de sintaxe (ex: falta de ponto e vírgula).
- `erro_semantico.lang`: Testa a detecção de erros semânticos (ex: incompatibilidade de tipos).
- `valido_complexo.lang`: Executa um loop while para calcular uma soma acumulada (sucesso).
- `invalido_complexo.lang`: Falha de sintaxe proposital no cabeçalho do while (sem parênteses).
