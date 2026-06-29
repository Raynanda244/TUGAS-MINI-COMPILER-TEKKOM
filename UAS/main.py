"""
=====================================================
MAIN - COMPILER MINI BAHASA JAWA
=====================================================
Menjalankan seluruh fase pembuatan compiler secara urut:

  1. Lexical Analysis (Lexer)        -> Token
  2. Syntax Analysis  (Parser)       -> Parse Tree
  3. AST Generation                  -> AST
  4. Semantic Analysis               -> validasi tipe & variabel
  5. Code Optimization               -> AST teroptimasi
  6. Code Generation                 -> kode Python
  7. Eksekusi

Cara pakai:
    python main.py program.jawa
    python main.py            (pakai contoh bawaan)
=====================================================
"""

import sys

from lexer import Lexer, LexerError
from parser import Parser, ParserError
from ast_builder import ASTBuilder, print_ast_tree
from semantic import SemanticAnalyzer, SemanticError
from optimizer import optimize_program
from codegen import CodeGenerator


CONTOH_PROGRAM = '''
MULAI
    x DADI 5;
    y DADI 10;
    total DADI x + y * 2;
    BUKAK("Hasil total:");
    BUKAK(total);

    YEN (x < y) {
        BUKAK("x lebih kecil dari y");
    } LIYANE {
        BUKAK("x lebih besar atau sama dengan y");
    }

    i DADI 0;
    NGULANGI (i < 3) {
        BUKAK(i);
        i DADI i + 1;
    }
RAMPUNG
'''

# ─── Helper tampilan ────────────────────────────────────────────────────────

WIDTH = 62

def header(title):
    bar = "═" * WIDTH
    print(f"\n╔{bar}╗")
    print(f"║  {title:<{WIDTH-2}}║")
    print(f"╚{bar}╝")

def subheader(title):
    bar = "─" * WIDTH
    print(f"┌{bar}┐")
    print(f"│  {title:<{WIDTH-2}}│")
    print(f"└{bar}┘")

def divider():
    print("─" * (WIDTH + 2))

def box_line(text=""):
    print(f"  {text}")

# ─── Pohon faktor untuk Parse Tree ──────────────────────────────────────────

def print_parse_tree(node, prefix="", is_last=True):
    connector = "└── " if is_last else "├── "
    if node.value is not None:
        label = f"{node.name}: {node.value!r}"
    else:
        label = node.name
    print(prefix + connector + label)
    child_prefix = prefix + ("    " if is_last else "│   ")
    children = node.children
    for i, child in enumerate(children):
        print_parse_tree(child, child_prefix, i == len(children) - 1)

# ─── Pohon faktor untuk AST ─────────────────────────────────────────────────

def print_ast_tree(node, prefix="", is_last=True):
    from ast_builder import Program, Assign, Print, Input, If, While, BinOp, Num, Str, Var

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
        # Condition
        print(child_prefix + "├── Cond")
        print_ast_tree(node.cond, child_prefix + "│   ", True)
        # Then
        has_else = node.else_body is not None
        then_prefix = "├── " if has_else else "└── "
        print(child_prefix + then_prefix + "Then")
        then_child = child_prefix + ("│   " if has_else else "    ")
        for i, s in enumerate(node.then_body):
            print_ast_tree(s, then_child, i == len(node.then_body) - 1)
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


# ─── Runner utama ────────────────────────────────────────────────────────────

def run(source: str, verbose: bool = True):

    # ── [1] LEXER ────────────────────────────────────────────────
    header("FASE 1 ❯ LEXICAL ANALYSIS (LEXER)")
    tokens = Lexer(source).tokenize()
    if verbose:
        # Cetak token dalam kolom yang rapi
        col_w = 14
        print(f"  {'No':<4} {'Tipe':<16} {'Nilai':<20} {'Baris'}")
        divider()
        for i, t in enumerate(tokens[:-1], 1):  # skip EOF
            val = repr(t.value) if t.value is not None else "-"
            print(f"  {i:<4} {t.type:<16} {val:<20} {t.line}")
        divider()
        print(f"  Total token: {len(tokens)-1}  (+ EOF)")

    # ── [2] PARSER -> Parse Tree ──────────────────────────────────
    header("FASE 2 ❯ SYNTAX ANALYSIS (PARSER) → PARSE TREE")
    parse_tree = Parser(tokens).parse_program()
    if verbose:
        subheader("Pohon Faktor – Parse Tree (Concrete Syntax Tree)")
        print_parse_tree(parse_tree, "", True)

    # ── [3] AST ───────────────────────────────────────────────────
    header("FASE 3 ❯ AST (ABSTRACT SYNTAX TREE)")
    ast = ASTBuilder().build(parse_tree)
    if verbose:
        subheader("Pohon Faktor – AST (sudah dipangkas dari noise)")
        print_ast_tree(ast, "", True)

    # ── [4] SEMANTIC ANALYSIS ─────────────────────────────────────
    header("FASE 4 ❯ SEMANTIC ANALYSIS")
    symbol_table = SemanticAnalyzer().analyze(ast)
    if verbose:
        subheader("Tabel Simbol")
        print(f"  {'Variabel':<16} Tipe")
        divider()
        for k, v in symbol_table.items():
            print(f"  {k:<16} {v}")
        divider()
        print(f"  ✔  Semua variabel & tipe valid.")

    # ── [5] CODE OPTIMIZATION ─────────────────────────────────────
    header("FASE 5 ❯ CODE OPTIMIZATION")
    optimized_ast = optimize_program(ast)
    if verbose:
        subheader("Pohon Faktor – AST setelah Optimasi")
        print_ast_tree(optimized_ast, "", True)
        print()
        print("  Optimasi yang diterapkan:")
        print("    • Constant Folding  : operasi antar konstanta dihitung saat compile-time")
        print("    • Dead Code Elim.   : cabang IF yang tidak mungkin dieksekusi dibuang")

    # ── [6] CODE GENERATION ───────────────────────────────────────
    header("FASE 6 ❯ CODE GENERATION  (Target: Python)")
    code = CodeGenerator().generate(optimized_ast)
    subheader("Kode Python yang dihasilkan")
    for i, line in enumerate(code.splitlines(), 1):
        print(f"  {i:>3} │ {line}")
    divider()

    # ── [7] OUTPUT EKSEKUSI ───────────────────────────────────────
    header("FASE 7 ❯ OUTPUT PROGRAM")
    print()
    exec(code, {})
    print()
    divider()
    print("  ✔  Program selesai dieksekusi dengan sukses.")
    divider()


def main():
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        with open(filepath, "r", encoding="utf-8") as f:
            source = f.read()
    else:
        print()
        print("  (Tidak ada file diberikan — menjalankan program contoh bawaan)")
        source = CONTOH_PROGRAM

    bar = "═" * WIDTH
    print(f"\n╔{bar}╗")
    print(f"║{'COMPILER MINI – BAHASA JAWA':^{WIDTH}}║")
    print(f"║{'Tugas Akhir Semester (UAS)':^{WIDTH}}║")
    print(f"╚{bar}╝")

    try:
        run(source)
    except (LexerError, ParserError, SemanticError) as e:
        print(f"\n  ✘ [GAGAL] {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
