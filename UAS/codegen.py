"""
=====================================================
CODE GENERATOR - COMPILER MINI BAHASA JAWA
=====================================================
Tugas: mengubah AST (yang sudah dioptimasi) menjadi
kode target. Di sini target-nya adalah kode Python,
yang kemudian bisa langsung dieksekusi (exec) ATAU
ditulis ke file .py.
=====================================================
"""

from ast_builder import (
    Program, Assign, Print, Input, If, While, BinOp, Num, Str, Var
)


class CodeGenerator:
    def __init__(self):
        self.indent_level = 0

    def generate(self, program: Program) -> str:
        lines = []
        for stmt in program.statements:
            lines.extend(self.gen_stmt(stmt))
        return "\n".join(lines)

    def _indent(self):
        return "    " * self.indent_level

    def gen_stmt(self, node):
        method = getattr(self, f"gen_{type(node).__name__}")
        return method(node)

    def gen_Assign(self, node: Assign):
        return [f"{self._indent()}{node.name} = {self.gen_expr(node.expr)}"]

    def gen_Print(self, node: Print):
        return [f"{self._indent()}print({self.gen_expr(node.expr)})"]

    def gen_Input(self, node: Input):
        # INPUT diasumsikan angka
        return [f"{self._indent()}{node.name} = float(input())"]

    def gen_If(self, node: If):
        lines = [f"{self._indent()}if {self.gen_expr(node.cond)}:"]
        self.indent_level += 1
        if node.then_body:
            for s in node.then_body:
                lines.extend(self.gen_stmt(s))
        else:
            lines.append(f"{self._indent()}pass")
        self.indent_level -= 1

        if node.else_body is not None:
            lines.append(f"{self._indent()}else:")
            self.indent_level += 1
            if node.else_body:
                for s in node.else_body:
                    lines.extend(self.gen_stmt(s))
            else:
                lines.append(f"{self._indent()}pass")
            self.indent_level -= 1

        return lines

    def gen_While(self, node: While):
        lines = [f"{self._indent()}while {self.gen_expr(node.cond)}:"]
        self.indent_level += 1
        if node.body:
            for s in node.body:
                lines.extend(self.gen_stmt(s))
        else:
            lines.append(f"{self._indent()}pass")
        self.indent_level -= 1
        return lines

    def gen_expr(self, node):
        if isinstance(node, Num):
            return repr(node.value)
        if isinstance(node, Str):
            return repr(node.value)
        if isinstance(node, Var):
            return node.name
        if isinstance(node, BinOp):
            left = self.gen_expr(node.left)
            right = self.gen_expr(node.right)
            return f"({left} {node.op} {right})"
        raise Exception(f"Tidak dikenal saat code-gen: {node}")


if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    from ast_builder import ASTBuilder
    from optimizer import optimize_program

    contoh = '''
    MULAI
        x DADI 5;
        y DADI 10;
        BUKAK(x + y);
        YEN (x < y) {
            BUKAK(x);
        } LIYANE {
            BUKAK(y);
        }
    RAMPUNG
    '''
    tokens = Lexer(contoh).tokenize()
    tree = Parser(tokens).parse_program()
    ast = ASTBuilder().build(tree)
    ast = optimize_program(ast)

    code = CodeGenerator().generate(ast)
    print("=== KODE PYTHON HASIL CODE GENERATOR ===")
    print(code)
    print("\n=== HASIL EKSEKUSI ===")
    exec(code)