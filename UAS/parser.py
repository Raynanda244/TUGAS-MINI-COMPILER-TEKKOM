"""
=====================================================
PARSER - COMPILER MINI BAHASA JAWA
=====================================================
Tugas parser: mengecek urutan token sesuai grammar,
lalu menghasilkan PARSE TREE (Concrete Syntax Tree).

Grammar (lihat desain_bahasa.py):
program -> MULAI statement_list RAMPUNG
=====================================================
"""

from lexer import Lexer, Token


class ParserError(Exception):
    pass


class ParseNode:
    """Node generik untuk parse tree."""
    def __init__(self, name, children=None, value=None):
        self.name = name          # nama rule/grammar, misal 'program', 'statement'
        self.children = children or []
        self.value = value        # untuk leaf node (token)

    def __repr__(self):
        return self.pretty()

    def pretty(self, depth=0):
        pad = "  " * depth
        if self.value is not None:
            return f"{pad}{self.name}: {self.value!r}\n"
        out = f"{pad}{self.name}\n"
        for c in self.children:
            out += c.pretty(depth + 1)
        return out


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def error(self, msg):
        tok = self.current()
        raise ParserError(f"[Parser Error] Baris {tok.line}: {msg}, ditemukan {tok.type} ({tok.value!r})")

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, type_):
        if self.current().type != type_:
            self.error(f"Diharapkan {type_}")
        return self.advance()

    # ---------- GRAMMAR RULES ----------

    def parse_program(self):
        node = ParseNode("program")
        node.children.append(self._leaf(self.expect("MULAI")))
        node.children.append(self.parse_statement_list())
        node.children.append(self._leaf(self.expect("RAMPUNG")))
        self.expect("EOF")
        return node

    def parse_statement_list(self):
        node = ParseNode("statement_list")
        stop_tokens = {"RAMPUNG", "RBRACE", "EOF"}
        while self.current().type not in stop_tokens:
            node.children.append(self.parse_statement())
        return node

    def parse_statement(self):
        tok = self.current()

        if tok.type == "IDENTIFIER":
            return self.parse_assign_stmt()
        if tok.type == "BUKAK":
            return self.parse_print_stmt()
        if tok.type == "INPUT":
            return self.parse_input_stmt()
        if tok.type == "YEN":
            return self.parse_if_stmt()
        if tok.type == "NGULANGI":
            return self.parse_while_stmt()

        self.error("Statement tidak dikenali")

    def parse_assign_stmt(self):
        node = ParseNode("assign_stmt")
        node.children.append(self._leaf(self.expect("IDENTIFIER")))
        node.children.append(self._leaf(self.expect("DADI")))
        node.children.append(self.parse_expr())
        node.children.append(self._leaf(self.expect("SEMICOLON")))
        return node

    def parse_print_stmt(self):
        node = ParseNode("print_stmt")
        node.children.append(self._leaf(self.expect("BUKAK")))
        node.children.append(self._leaf(self.expect("LPAREN")))
        node.children.append(self.parse_expr())
        node.children.append(self._leaf(self.expect("RPAREN")))
        node.children.append(self._leaf(self.expect("SEMICOLON")))
        return node

    def parse_input_stmt(self):
        node = ParseNode("input_stmt")
        node.children.append(self._leaf(self.expect("INPUT")))
        node.children.append(self._leaf(self.expect("LPAREN")))
        node.children.append(self._leaf(self.expect("IDENTIFIER")))
        node.children.append(self._leaf(self.expect("RPAREN")))
        node.children.append(self._leaf(self.expect("SEMICOLON")))
        return node

    def parse_if_stmt(self):
        node = ParseNode("if_stmt")
        node.children.append(self._leaf(self.expect("YEN")))
        node.children.append(self._leaf(self.expect("LPAREN")))
        node.children.append(self.parse_condition())
        node.children.append(self._leaf(self.expect("RPAREN")))
        node.children.append(self._leaf(self.expect("LBRACE")))
        node.children.append(self.parse_statement_list())
        node.children.append(self._leaf(self.expect("RBRACE")))

        if self.current().type == "LIYANE":
            node.children.append(self._leaf(self.expect("LIYANE")))
            node.children.append(self._leaf(self.expect("LBRACE")))
            node.children.append(self.parse_statement_list())
            node.children.append(self._leaf(self.expect("RBRACE")))

        return node

    def parse_while_stmt(self):
        node = ParseNode("while_stmt")
        node.children.append(self._leaf(self.expect("NGULANGI")))
        node.children.append(self._leaf(self.expect("LPAREN")))
        node.children.append(self.parse_condition())
        node.children.append(self._leaf(self.expect("RPAREN")))
        node.children.append(self._leaf(self.expect("LBRACE")))
        node.children.append(self.parse_statement_list())
        node.children.append(self._leaf(self.expect("RBRACE")))
        return node

    def parse_condition(self):
        node = ParseNode("condition")
        node.children.append(self.parse_expr())
        compare_ops = {"OP_EQ", "OP_NEQ", "OP_LT", "OP_GT", "OP_LTE", "OP_GTE"}
        if self.current().type not in compare_ops:
            self.error("Diharapkan operator pembanding (==, !=, <, >, <=, >=)")
        node.children.append(self._leaf(self.advance()))
        node.children.append(self.parse_expr())
        return node

    def parse_expr(self):
        node = ParseNode("expr")
        node.children.append(self.parse_term())
        while self.current().type in ("OP_PLUS", "OP_MINUS"):
            node.children.append(self._leaf(self.advance()))
            node.children.append(self.parse_term())
        return node

    def parse_term(self):
        node = ParseNode("term")
        node.children.append(self.parse_factor())
        while self.current().type in ("OP_MUL", "OP_DIV"):
            node.children.append(self._leaf(self.advance()))
            node.children.append(self.parse_factor())
        return node

    def parse_factor(self):
        tok = self.current()
        if tok.type == "NUMBER":
            return ParseNode("factor", [self._leaf(self.advance())])
        if tok.type == "IDENTIFIER":
            return ParseNode("factor", [self._leaf(self.advance())])
        if tok.type == "STRING":
            return ParseNode("factor", [self._leaf(self.advance())])
        if tok.type == "LPAREN":
            self.advance()
            expr = self.parse_expr()
            self.expect("RPAREN")
            return ParseNode("factor", [expr])
        self.error("Diharapkan NUMBER, IDENTIFIER, STRING, atau '('")

    def _leaf(self, token: Token):
        return ParseNode(token.type, value=token.value)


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
    tree = Parser(tokens).parse_program()
    print(tree)