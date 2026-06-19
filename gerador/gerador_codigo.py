class GeradorMIPS:
    # Gerador de Codigo Final para Assembly MIPS.
    # Traduz as instrucoes TAC mapeando pra registradores reais e syscalls.
    def __init__(self, instrucoes_tac, tabela_simbolos):
        self.tac = instrucoes_tac
        self.tabela_simbolos = tabela_simbolos
        self.codigo_mips = []
        self.temps = set()
        self.strings = {}
        self.str_count = 0
        
        # Faz uma varredura inicial (primeiro passo) no TAC pra descobrir
        # todos os temporarios (t1, t2, etc) e strings literais que precisam ser declarados no .data.
        for inst in self.tac:
            if '=' in inst and 'if' not in inst and 'goto' not in inst:
                partes = inst.split('=')
                dest = partes[0].strip()
                if dest.startswith('t'):
                    self.temps.add(dest)
            elif inst.startswith('print "'):
                var_ou_str = inst.split('print ')[1]
                if var_ou_str not in self.strings:
                    self.str_count += 1
                    label = f"str{self.str_count}"
                    self.strings[var_ou_str] = label
                    # print(f"[DEBUG MIPS] String identificada: {var_ou_str} -> Label: {label}")

    def gerar(self):
        self.codigo_mips.append(".data")
        
        # Alocar variáveis do usuário
        for var in self.tabela_simbolos.keys():
            self.codigo_mips.append(f"    {var}: .word 0")
            
        # Alocar variáveis temporárias do TAC
        for tmp in self.temps:
            self.codigo_mips.append(f"    {tmp}: .word 0")

        # Alocar strings fixas do print
        for texto, label in self.strings.items():
            self.codigo_mips.append(f"    {label}: .asciiz {texto}")

        self.codigo_mips.append(".text")
        self.codigo_mips.append(".globl main")
        self.codigo_mips.append("main:")

        for inst in self.tac:
            self.traduzir_instrucao(inst)
            
        # Fim do programa
        self.codigo_mips.append("    li $v0, 10")
        self.codigo_mips.append("    syscall")
        
        return "\n".join(self.codigo_mips)

    def traduzir_instrucao(self, inst):
        if inst.endswith(':'):
            self.codigo_mips.append(inst)
            return

        if inst.startswith('goto '):
            label = inst.split(' ')[1]
            self.codigo_mips.append(f"    j {label}")
            return

        if inst.startswith('if '):
            # Formato: if t1 goto L1
            partes = inst.split(' ')
            cond = partes[1]
            label = partes[3]
            self.carregar_valor(cond, "$t0")
            self.codigo_mips.append(f"    bne $t0, $zero, {label}")
            return

        if inst.startswith('print '):
            var_ou_str = inst.split('print ')[1]
            if var_ou_str.startswith('"'):
                label = self.strings[var_ou_str]
                self.codigo_mips.append(f"    la $a0, {label}")
                self.codigo_mips.append("    li $v0, 4") # syscall print_string
                self.codigo_mips.append("    syscall")
            else:
                self.carregar_valor(var_ou_str, "$a0")
                self.codigo_mips.append("    li $v0, 1") # syscall print_int
                self.codigo_mips.append("    syscall")
            return

        if inst.startswith('read '):
            var = inst.split(' ')[1]
            self.codigo_mips.append("    li $v0, 5") # syscall read_int
            self.codigo_mips.append("    syscall")
            self.codigo_mips.append(f"    sw $v0, {var}")
            return

        if '=' in inst:
            # Formato: dest = arg1 op arg2 ou dest = arg1
            partes = inst.split('=')
            dest = partes[0].strip()
            expr = partes[1].strip()

            tokens_expr = expr.split(' ')
            if len(tokens_expr) == 1: # Atribuição direta: a = 5 ou a = b
                self.carregar_valor(tokens_expr[0], "$t0")
                self.codigo_mips.append(f"    sw $t0, {dest}")
            elif len(tokens_expr) == 3: # Operação binária
                arg1 = tokens_expr[0]
                op = tokens_expr[1]
                arg2 = tokens_expr[2]

                self.carregar_valor(arg1, "$t0")
                self.carregar_valor(arg2, "$t1")

                if op == '+':
                    self.codigo_mips.append("    add $t2, $t0, $t1")
                elif op == '-':
                    self.codigo_mips.append("    sub $t2, $t0, $t1")
                elif op == '*':
                    self.codigo_mips.append("    mul $t2, $t0, $t1")
                elif op == '/':
                    self.codigo_mips.append("    div $t0, $t1")
                    self.codigo_mips.append("    mflo $t2")
                elif op == '==':
                    self.codigo_mips.append("    seq $t2, $t0, $t1")
                elif op == '!=':
                    self.codigo_mips.append("    sne $t2, $t0, $t1")
                elif op == '<':
                    self.codigo_mips.append("    slt $t2, $t0, $t1")
                elif op == '>':
                    self.codigo_mips.append("    sgt $t2, $t0, $t1")

                self.codigo_mips.append(f"    sw $t2, {dest}")


    def carregar_valor(self, val, reg):
        if val.isdigit():
            self.codigo_mips.append(f"    li {reg}, {val}")
        elif val == 'true':
            self.codigo_mips.append(f"    li {reg}, 1")
        elif val == 'false':
            self.codigo_mips.append(f"    li {reg}, 0")
        else:
            self.codigo_mips.append(f"    lw {reg}, {val}")
