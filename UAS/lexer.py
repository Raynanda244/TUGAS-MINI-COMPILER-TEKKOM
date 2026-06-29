"""
=====================================================
LEXER (TOKENIZER) - COMPILER MINI BAHASA JAWA
=====================================================
Tugas lexer: memecah source code menjadi token-token.

JENIS-JENIS TOKEN (7 jenis):
1. KEYWORD     -> MULAI, RAMPUNG, YEN, LIYANE, NGULANGI, DADI, BUKAK, INPUT, LAN, UTAWA
2. IDENTIFIER  -> nama variabel (x, total, dst)
3. NUMBER      -> bilangan (123, 3.14)
4. STRING      -> teks diantara kutip dua
5. OPERATOR    -> + - * / == != < > <= >=
6. DELIMITER   -> ( ) { } ;
7. EOF         -> tanda akhir file/program
=====================================================
"""

from desain_bahasa import KEYWORDS


class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line={self.line})"


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.tokens = []

    def error(self, msg):
        raise LexerError(f"[Lexer Error] Baris {self.line}: {msg}")

    def peek(self, offset=0):
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return None

    def advance(self):
        ch = self.source[self.pos]
        if ch == "\n":
            self.line += 1
        self.pos += 1
        return ch

    def tokenize(self):
        while self.pos < len(self.source):
            ch = self.peek()

            # Lewati spasi/tab/newline
            if ch in " \t\r\n":
                self.advance()
                continue

            # Lewati komentar // sampai akhir baris
            if ch == "/" and self.peek(1) == "/":
                while self.pos < len(self.source) and self.peek() != "\n":
                    self.advance()
                continue

            # Angka (NUMBER)
            if ch.isdigit():
                self.tokens.append(self._read_number())
                continue

            # Identifier / Keyword
            if ch.isalpha() or ch == "_":
                self.tokens.append(self._read_identifier())
                continue

            # String literal
            if ch == '"':
                self.tokens.append(self._read_string())
                continue

            # Operator & Delimiter
            tok = self._read_symbol()
            if tok:
                self.tokens.append(tok)
                continue

            self.error(f"Karakter tidak dikenal: {ch!r}")

        self.tokens.append(Token("EOF", None, self.line))
        return self.tokens

    def _read_number(self):
        start_line = self.line
        result = ""
        is_float = False
        while self.peek() is not None and (self.peek().isdigit() or self.peek() == "."):
            if self.peek() == ".":
                if is_float:
                    self.error("Format angka tidak valid (titik ganda)")
                is_float = True
            result += self.advance()
        value = float(result) if is_float else int(result)
        return Token("NUMBER", value, start_line)

    def _read_identifier(self):
        start_line = self.line
        result = ""
        while self.peek() is not None and (self.peek().isalnum() or self.peek() == "_"):
            result += self.advance()
        if result in KEYWORDS:
            return Token(KEYWORDS[result], result, start_line)
        return Token("IDENTIFIER", result, start_line)

    def _read_string(self):
        start_line = self.line
        self.advance()  # lewati kutip pembuka
        result = ""
        while self.peek() is not None and self.peek() != '"':
            if self.peek() == "\\":  # escape char sederhana
                self.advance()
                nxt = self.advance()
                escape_map = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
                result += escape_map.get(nxt, nxt)
            else:
                result += self.advance()
        if self.peek() != '"':
            self.error("String tidak ditutup dengan kutip dua")
        self.advance()  # lewati kutip penutup
        return Token("STRING", result, start_line)

    def _read_symbol(self):
        start_line = self.line
        two_char = (self.peek() or "") + (self.peek(1) or "")

        two_char_ops = {"==": "OP_EQ", "!=": "OP_NEQ", "<=": "OP_LTE", ">=": "OP_GTE"}
        if two_char in two_char_ops:
            self.advance()
            self.advance()
            return Token(two_char_ops[two_char], two_char, start_line)

        one_char_ops = {
            "+": "OP_PLUS", "-": "OP_MINUS", "*": "OP_MUL", "/": "OP_DIV",
            "<": "OP_LT", ">": "OP_GT",
            "(": "LPAREN", ")": "RPAREN",
            "{": "LBRACE", "}": "RBRACE",
            ";": "SEMICOLON",
        }
        ch = self.peek()
        if ch in one_char_ops:
            self.advance()
            return Token(one_char_ops[ch], ch, start_line)

        return None


if __name__ == "__main__":
    contoh = '''
    MULAI
        x DADI 5;
        y DADI 10;
        BUKAK(x + y);
    RAMPUNG
    '''
    lexer = Lexer(contoh)
    for t in lexer.tokenize():
        print(t)