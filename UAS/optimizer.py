"""
=====================================================
CODE OPTIMIZATION - COMPILER MINI BAHASA JAWA
=====================================================
Optimasi yang dilakukan agar eksekusi lebih cepat:

1. CONSTANT FOLDING
   Operasi antar konstanta dihitung langsung saat
   compile-time. Contoh: 5 + 3  ->  8

2. DEAD CODE ELIMINATION (sederhana)
   Statement IF dengan kondisi konstan yang selalu
   bernilai TRUE/FALSE akan disederhanakan: cabang
   yang tidak mungkin dieksekusi dibuang.
=====================================================
"""

from ast_builder import (
    Program, Assign, Print, Input, If, While, BinOp, Num, Str, Var
)


class Optimizer:
    def optimize(self, program: Program) -> Program:
        new_stmts = self._optimize_block(program.statements)
        return Program(new_stmts)

    def _optimize_block(self, statements):
        result = []
        for stmt in statements:
            result.append(self.visit(stmt))
        return result

    def visit(self, node):
        method = getattr(self, f"visit_{type(node).__name__}")
        return method(node)

    def visit_Assign(self, node: Assign):
        return Assign(node.name, self.visit(node.expr))

    def visit_Print(self, node: Print):
        return Print(self.visit(node.expr))

    def visit_Input(self, node: Input):
        return node

    def visit_If(self, node: If):
        cond = self.visit(node.cond)
        then_body = self._optimize_block(node.then_body)
        else_body = self._optimize_block(node.else_body) if node.else_body else None

        # Dead code elimination: jika kondisi adalah konstanta hasil constant folding
        const_result = self._eval_const_bool(cond)
        if const_result is True:
            return ("__inline__", then_body)  # akan diratakan oleh caller
        if const_result is False:
            return ("__inline__", else_body or [])

        return If(cond, then_body, else_body)

    def visit_While(self, node: While):
        cond = self.visit(node.cond)
        body = self._optimize_block(node.body)
        return While(cond, body)

    def visit_BinOp(self, node: BinOp):
        left = self.visit(node.left)
        right = self.visit(node.right)

        # Constant folding hanya untuk angka
        if isinstance(left, Num) and isinstance(right, Num):
            try:
                value = self._apply_op(node.op, left.value, right.value)
            except ZeroDivisionError:
                return BinOp(left, node.op, right)  # biarkan, error ditangani saat eksekusi
            if isinstance(value, bool):
                return Num(1 if value else 0)
            return Num(value)

        return BinOp(left, node.op, right)

    def visit_Num(self, node: Num):
        return node

    def visit_Str(self, node: Str):
        return node

    def visit_Var(self, node: Var):
        return node

    # ---------- Helper ----------

    def _apply_op(self, op, a, b):
        if op == "+": return a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/": return a / b
        if op == "==": return a == b
        if op == "!=": return a != b
        if op == "<": return a < b
        if op == ">": return a > b
        if op == "<=": return a <= b
        if op == ">=": return a >= b
        raise Exception(f"Operator tidak dikenal: {op}")

    def _eval_const_bool(self, cond):
        """Mengembalikan True/False jika cond adalah BinOp konstan, else None."""
        if isinstance(cond, BinOp) and isinstance(cond.left, Num) and isinstance(cond.right, Num):
            return bool(self._apply_op(cond.op, cond.left.value, cond.right.value))
        if isinstance(cond, Num):
            return bool(cond.value)
        return None


def flatten_inline(statements):
    """Meratakan hasil ('__inline__', [...]) dari dead code elimination."""
    result = []
    for s in statements:
        if isinstance(s, tuple) and s[0] == "__inline__":
            result.extend(flatten_inline(s[1]))
        else:
            result.append(s)
    return result


def optimize_program(program: Program) -> Program:
    optimized = Optimizer().optimize(program)
    optimized.statements = flatten_inline(optimized.statements)
    # Rekursif untuk if/while di dalam block (jaga2 nested)
    for stmt in optimized.statements:
        if isinstance(stmt, If):
            stmt.then_body = flatten_inline(stmt.then_body)
            if stmt.else_body:
                stmt.else_body = flatten_inline(stmt.else_body)
        elif isinstance(stmt, While):
            stmt.body = flatten_inline(stmt.body)
    return optimized


if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    from ast_builder import ASTBuilder, print_ast

    contoh = '''
    MULAI
        x DADI 2 + 3 * 4;
        BUKAK(x);
    RAMPUNG
    '''
    tokens = Lexer(contoh).tokenize()
    tree = Parser(tokens).parse_program()
    ast = ASTBuilder().build(tree)

    print("=== SEBELUM OPTIMASI ===")
    print_ast(ast)

    optimized = optimize_program(ast)
    print("\n=== SESUDAH OPTIMASI (constant folding) ===")
    print_ast(optimized)