"""
=====================================================
DESAIN BAHASA - COMPILER MINI BAHASA JAWA
=====================================================

1. TABEL KEYWORD (Bahasa Jawa)
-----------------------------------------------------
Keyword         Arti (Bahasa Indonesia/Inggris)
-----------------------------------------------------
MULAI           start program (begin)
RAMPUNG         end program (end)
YEN             if
LIYANE          else
NGULANGI        while
DADI            assignment (=)
BUKAK           print/output
INPUT           input
LAN             and (&&)
UTAWA           or (||)
BENER           true
LUPUT           false

2. TABEL OPERATOR
-----------------------------------------------------
Simbol   Arti
-----------------------------------------------------
+        tambah
-        kurang
*        kali
/        bagi
==       sama dengan
!=       tidak sama dengan
<        kurang dari
>        lebih dari
<=       kurang dari sama dengan
>=       lebih dari sama dengan
(  )     kurung buka/tutup
{  }     blok buka/tutup
;        akhir statement

3. TABEL TIPE TOKEN
-----------------------------------------------------
Tipe         Contoh
-----------------------------------------------------
KEYWORD      MULAI, YEN, BUKAK, dst
IDENTIFIER   nama variabel (x, total, nilai1)
NUMBER       angka (10, 3.14)
STRING       teks dalam tanda kutip ("halo")
OPERATOR     + - * / == != < > <= >= DADI
DELIMITER    ( ) { } ;

4. GRAMMAR (BNF SEDERHANA)
-----------------------------------------------------
program     -> "MULAI" statement_list "RAMPUNG"
statement_list -> statement statement_list | epsilon
statement   -> assign_stmt | print_stmt | input_stmt
             | if_stmt | while_stmt
assign_stmt -> IDENTIFIER "DADI" expr ";"
print_stmt  -> "BUKAK" "(" expr ")" ";"
input_stmt  -> "INPUT" "(" IDENTIFIER ")" ";"
if_stmt     -> "YEN" "(" condition ")" "{" statement_list "}"
               [ "LIYANE" "{" statement_list "}" ]
while_stmt  -> "NGULANGI" "(" condition ")" "{" statement_list "}"
condition   -> expr COMPARE_OP expr
expr        -> term (("+"|"-") term)*
term        -> factor (("*"|"/") factor)*
factor      -> NUMBER | IDENTIFIER | "(" expr ")"

5. CONTOH PROGRAM
-----------------------------------------------------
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
=====================================================
"""

# Tabel keyword yang dipakai oleh lexer
KEYWORDS = {
    "MULAI": "MULAI",
    "RAMPUNG": "RAMPUNG",
    "YEN": "YEN",
    "LIYANE": "LIYANE",
    "NGULANGI": "NGULANGI",
    "DADI": "DADI",
    "BUKAK": "BUKAK",
    "INPUT": "INPUT",
    "LAN": "LAN",
    "UTAWA": "UTAWA",
    "BENER": "BENER",
    "LUPUT": "LUPUT",
}

if __name__ == "__main__":
    print("=== TABEL SIMBOL / KEYWORD BAHASA JAWA ===")
    for k, v in KEYWORDS.items():
        print(f"{k:12} -> {v}")