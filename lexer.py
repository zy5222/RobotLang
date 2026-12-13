"""lexer.py：詞法分析（Lexer）
把程式原始碼切成一個個 Token（關鍵字、變數名、數字、符號）。
輸入：程式文字    輸出：Token 串流（給 parser.py 和 checker.py 用）
關鍵字都列在 reserved 表裡，要新增或改名關鍵字就改這裡。
註解（//）和空白會被忽略。
"""
import ply.lex as lex

reserved = {
    'ROBOT': 'ROBOT', 'ENDROBOT': 'ENDROBOT',
    'LET': 'LET', 'SET': 'SET', 'PRINT': 'PRINT',
    'FOR': 'FOR', 'FROM': 'FROM', 'TO': 'TO', 'ENDFOR': 'ENDFOR',
    'WHILE': 'WHILE', 'ENDWHILE': 'ENDWHILE',
    'IF': 'IF', 'THEN': 'THEN', 'ELSE': 'ELSE', 'ENDIF': 'ENDIF',
    'FORWARD': 'FORWARD', 'TURN': 'TURN', 'LEFT': 'LEFT', 'RIGHT': 'RIGHT',
    'FRONT_CLEAR': 'FRONT_CLEAR', 'AT_GOAL': 'AT_GOAL', 'NOT': 'NOT',
    'PENUP': 'PENUP', 'PENDOWN': 'PENDOWN',
}

tokens = [
    'ID', 'NUMBER', 'STRING',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'LPAREN', 'RPAREN', 'ASSIGN',
    'LT', 'GT', 'LE', 'GE', 'EQ', 'NE',
] + list(reserved.values())

t_PLUS   = r'\+'
t_MINUS  = r'-'
t_TIMES  = r'\*'
t_DIVIDE = r'/'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LE     = r'<='
t_GE     = r'>='
t_EQ     = r'=='
t_NE     = r'!='
t_LT     = r'<'
t_GT     = r'>'
t_ASSIGN = r'='

t_ignore = ' \t'
t_ignore_COMMENT = r'//[^\n]*'

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value) if '.' in t.value else int(t.value)
    return t

def t_STRING(t):
    r'"[^"\n]*"'
    t.value = t.value[1:-1]
    return t

def t_ID(t):
    r'[A-Za-z_][A-Za-z_0-9]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

lex_quiet = False   # 檢查階段先安靜，避免同一個錯誤印兩次

def t_error(t):
    if not lex_quiet:
        print(f"Line {t.lineno}: 看不懂的字元 '{t.value[0]}'")
    t.lexer.skip(1)

lexer = lex.lex()