"""
=====================================================
SEMANTIC ANALYSIS - COMPILER MINI BAHASA JAWA
=====================================================
Tugas: mengecek kebenaran "makna" program meski sintaks
sudah benar. Pengecekan yang dilakukan:

1. Variabel harus di-DADI (assign) sebelum dipakai (BUKAK,
   dipakai dalam ekspresi, atau dalam kondisi).
2. Operasi pada STRING hanya boleh '+' (concatenation),
   tidak boleh -, *, /, atau dibandingkan secara numerik
   dengan operator selain == / !=.
3. Mendeteksi pembagian dengan nol (0) jika berupa konstanta.
=====================================================
"""

from ast_builder import (
    Program, Assign, Print, Input, If, While, BinOp, Num, Str, Var
)


class SemanticError(Exception):
    pass


class SemanticAnalyzer:
    def __init__(self):
        # Tabel simbol sederhana: nama variabel -> tipe ("number"/"string"/"unknown")
        self.symbol_table = {}

    def analyze(self, program: Program):
        for stmt in program.statements:
            self.visit(stmt)
        return self.symbol_table

    def visit(self, node):
        method = getattr(self, f"visit_{type(node).__name__}")
        return method(node)

    def visit_Assign(self, node: Assign):
        expr_type = self.visit(node.expr)
        self.symbol_table[node.name] = expr_type

    def visit_Print(self, node: Print):
        self.visit(node.expr)

    def visit_Input(self, node: Input):
        # INPUT selalu dianggap number (sesuai implementasi interpreter)
        self.symbol_table[node.name] = "number"

    def visit_If(self, node: If):
        self.visit(node.cond)
        for s in node.then_body:
            self.visit(s)
        if node.else_body:
            for s in node.else_body:
                self.visit(s)

    def visit_While(self, node: While):
        self.visit(node.cond)
        for s in node.body:
            self.visit(s)

    def visit_BinOp(self, node: BinOp):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)

        # Operasi string hanya '+'
        if left_type == "string" or right_type == "string":
            if node.op != "+" and node.op not in ("==", "!="):
                raise SemanticError(
                    f"Operator '{node.op}' tidak valid untuk tipe STRING"
                )
            return "string" if node.op == "+" else "number"

        # Cek pembagian dengan nol (konstanta)
        if node.op == "/" and isinstance(node.right, Num) and node.right.value == 0:
            raise SemanticError("Pembagian dengan nol (0) terdeteksi")

        return "number"

    def visit_Num(self, node: Num):
        return "number"

    def visit_Str(self, node: Str):
        return "string"

    def visit_Var(self, node: Var):
        if node.name not in self.symbol_table:
            raise SemanticError(f"Variabel '{node.name}' belum dideklarasikan/diisi nilai")
        return self.symbol_table[node.name]


if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    from ast_builder import ASTBuilder

    contoh = '''
    MULAI
        x DADI 5;
        y DADI 10;
        BUKAK(x + y);
    RAMPUNG
    '''
    tokens = Lexer(contoh).tokenize()
    tree = Parser(tokens).parse_program()
    ast = ASTBuilder().build(tree)
    table = SemanticAnalyzer().analyze(ast)
    print("Tabel simbol hasil analisis semantik:")
    for k, v in table.items():
        print(f"  {k}: {v}")