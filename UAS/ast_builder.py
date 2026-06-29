"""
=====================================================
AST (ABSTRACT SYNTAX TREE) - COMPILER MINI BAHASA JAWA
=====================================================
AST dibuat dari Parse Tree dengan membuang node-node
yang tidak perlu (kata kunci, tanda kurung, titik koma,
dsb), sehingga struktur lebih ringkas & mudah dieksekusi.
=====================================================
"""

from lexer import Lexer
from parser import Parser, ParseNode


# ---------- Node-node AST ----------

class ASTNode:
    pass


class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

    def __repr__(self):
        return f"Program({self.statements})"


class Assign(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

    def __repr__(self):
        return f"Assign({self.name} = {self.expr})"


class Print(ASTNode):
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"Print({self.expr})"


class Input(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Input({self.name})"


class If(ASTNode):
    def __init__(self, cond, then_body, else_body=None):
        self.cond = cond
        self.then_body = then_body
        self.else_body = else_body

    def __repr__(self):
        return f"If({self.cond}, then={self.then_body}, else={self.else_body})"


class While(ASTNode):
    def __init__(self, cond, body):
        self.cond = cond
        self.body = body

    def __repr__(self):
        return f"While({self.cond}, {self.body})"


class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"({self.left} {self.op} {self.right})"


class Num(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Num({self.value})"


class Str(ASTNode):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Str({self.value!r})"


class Var(ASTNode):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Var({self.name})"


# ---------- Pembangun AST dari Parse Tree ----------

OP_MAP = {
    "OP_PLUS": "+", "OP_MINUS": "-", "OP_MUL": "*", "OP_DIV": "/",
    "OP_EQ": "==", "OP_NEQ": "!=", "OP_LT": "<", "OP_GT": ">",
    "OP_LTE": "<=", "OP_GTE": ">=",
}


class ASTBuilder:
    def build(self, node: ParseNode):
        method = getattr(self, f"build_{node.name}", None)
        if method is None:
            raise Exception(f"Tidak ada builder untuk node: {node.name}")
        return method(node)

    def build_program(self, node):
        stmts = self.build(node.children[1])  # statement_list
        return Program(stmts)

    def build_statement_list(self, node):
        return [self.build(c) for c in node.children]

    def build_assign_stmt(self, node):
        name = node.children[0].value
        expr = self.build(node.children[2])
        return Assign(name, expr)

    def build_print_stmt(self, node):
        expr = self.build(node.children[2])
        return Print(expr)

    def build_input_stmt(self, node):
        name = node.children[2].value
        return Input(name)

    def build_if_stmt(self, node):
        cond = self.build(node.children[2])
        then_body = self.build(node.children[5])
        else_body = None
        if len(node.children) > 7:  # ada LIYANE
            else_body = self.build(node.children[9])
        return If(cond, then_body, else_body)

    def build_while_stmt(self, node):
        cond = self.build(node.children[2])
        body = self.build(node.children[5])
        return While(cond, body)

    def build_condition(self, node):
        left = self.build(node.children[0])
        op = OP_MAP[node.children[1].name]
        right = self.build(node.children[2])
        return BinOp(left, op, right)

    def build_expr(self, node):
        return self._build_binop_chain(node)

    def build_term(self, node):
        return self._build_binop_chain(node)

    def _build_binop_chain(self, node):
        result = self.build(node.children[0])
        i = 1
        while i < len(node.children):
            op = OP_MAP[node.children[i].name]
            right = self.build(node.children[i + 1])
            result = BinOp(result, op, right)
            i += 2
        return result

    def build_factor(self, node):
        child = node.children[0]
        if child.name == "NUMBER":
            return Num(child.value)
        if child.name == "IDENTIFIER":
            return Var(child.value)
        if child.name == "STRING":
            return Str(child.value)
        # else: it's a nested expr (from parentheses)
        return self.build(child)


# ---------- Fungsi pohon AST (dipakai dari main.py) ----------

def print_ast_tree(node, prefix="", is_last=True):
    """Cetak AST sebagai pohon faktor dengan karakter ├── └── │."""
    connector = "└── " if is_last else "├── "
    child_prefix = prefix + ("    " if is_last else "│   ")

    if isinstance(node, list):
        for i, n in enumerate(node):
            print_ast_tree(n, prefix, i == len(node) - 1)
        return

    if isinstance(node, Program):
        print(prefix + connector + "Program")
        stmts = node.statements
        for i, s in enumerate(stmts):
            print_ast_tree(s, child_prefix, i == len(stmts) - 1)

    elif isinstance(node, Assign):
        print(prefix + connector + f"Assign [{node.name}]")
        print_ast_tree(node.expr, child_prefix, True)

    elif isinstance(node, Print):
        print(prefix + connector + "Print")
        print_ast_tree(node.expr, child_prefix, True)

    elif isinstance(node, Input):
        print(prefix + connector + f"Input [{node.name}]")

    elif isinstance(node, If):
        print(prefix + connector + "If")
        has_else = node.else_body is not None
        print(child_prefix + "├── Cond")
        print_ast_tree(node.cond, child_prefix + "│   ", True)
        then_conn = "├── " if has_else else "└── "
        then_ext  = "│   " if has_else else "    "
        print(child_prefix + then_conn + "Then")
        for i, s in enumerate(node.then_body):
            print_ast_tree(s, child_prefix + then_ext, i == len(node.then_body) - 1)
        if has_else:
            print(child_prefix + "└── Else")
            for i, s in enumerate(node.else_body):
                print_ast_tree(s, child_prefix + "    ", i == len(node.else_body) - 1)

    elif isinstance(node, While):
        print(prefix + connector + "While")
        print(child_prefix + "├── Cond")
        print_ast_tree(node.cond, child_prefix + "│   ", True)
        print(child_prefix + "└── Body")
        for i, s in enumerate(node.body):
            print_ast_tree(s, child_prefix + "    ", i == len(node.body) - 1)

    elif isinstance(node, BinOp):
        print(prefix + connector + f"BinOp [{node.op}]")
        print_ast_tree(node.left,  child_prefix, False)
        print_ast_tree(node.right, child_prefix, True)

    elif isinstance(node, Num):
        print(prefix + connector + f"Num({node.value})")

    elif isinstance(node, Str):
        print(prefix + connector + f"Str({node.value!r})")

    elif isinstance(node, Var):
        print(prefix + connector + f"Var({node.name})")


# Alias untuk kompatibilitas (jika dipanggil dari file lain)
def print_ast(node, depth=0):
    print_ast_tree(node, "", True)


if __name__ == "__main__":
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
    parse_tree = Parser(tokens).parse_program()
    ast = ASTBuilder().build(parse_tree)
    print_ast_tree(ast)
