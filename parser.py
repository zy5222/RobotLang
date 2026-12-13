"""parser.py：語法分析（Parser）
依照 BNF 文法檢查 Token 的順序對不對，並建出語法樹（AST，用 tuple 表示）。
輸入：Token    輸出：AST，例如 ('forward', None, 5)
每個 p_ 函式對應一條文法規則。
"""
import ply.yacc as yacc
from lexer import tokens, lexer

def p_program(p):
    'program : ROBOT stmt_list ENDROBOT'
    p[0] = ('program', p[2])

def p_stmt_list(p):
    '''stmt_list : stmt stmt_list
                 | empty'''
    p[0] = [p[1]] + p[2] if len(p) == 3 else []

def p_empty(p):
    'empty :'
    pass

def p_stmt(p):
    '''stmt : decl
            | assign
            | print_stmt
            | move_stmt
            | turn_stmt
            | pen_stmt
            | if_stmt
            | for_stmt
            | while_stmt'''
    p[0] = p[1]

def p_decl(p):
    'decl : LET ID ASSIGN expr'
    p[0] = ('decl', p[2], p[4], p.lineno(1))

def p_assign(p):
    'assign : SET ID ASSIGN expr'
    p[0] = ('assign', p[2], p[4], p.lineno(1))

def p_print(p):
    'print_stmt : PRINT expr'
    p[0] = ('print', p[2])

# ---- 新語法：機器人指令 ----
def p_forward(p):
    'move_stmt : FORWARD'
    p[0] = ('forward', None, p.lineno(1))

def p_forward_n(p):
    'move_stmt : FORWARD expr'
    p[0] = ('forward', p[2], p.lineno(1))

def p_turn(p):
    '''turn_stmt : TURN LEFT
                 | TURN RIGHT'''
    p[0] = ('turn', p[2], p.lineno(1))
    
def p_pen(p):
    '''pen_stmt : PENUP
                | PENDOWN'''
    p[0] = ('pen', 'UP' if p[1] == 'PENUP' else 'DOWN', p.lineno(1))

def p_if(p):
    'if_stmt : IF cond THEN stmt_list ENDIF'
    p[0] = ('if', p[2], p[4], [])

def p_if_else(p):
    'if_stmt : IF cond THEN stmt_list ELSE stmt_list ENDIF'
    p[0] = ('if', p[2], p[4], p[6])

def p_for(p):
    'for_stmt : FOR ID FROM expr TO expr stmt_list ENDFOR'
    p[0] = ('for', p[2], p[4], p[6], p[7])

def p_while(p):
    'while_stmt : WHILE cond stmt_list ENDWHILE'
    p[0] = ('while', p[2], p[3])

# ---- 條件：比較 或 詢問地圖 ----
def p_cond_compare(p):
    'cond : expr relop expr'
    p[0] = ('binop', p[2], p[1], p[3])

def p_cond_front(p):
    'cond : FRONT_CLEAR'
    p[0] = ('sense', 'front_clear')

def p_cond_goal(p):
    'cond : AT_GOAL'
    p[0] = ('sense', 'at_goal')

def p_cond_not(p):
    'cond : NOT cond'
    p[0] = ('not', p[2])

def p_relop(p):
    '''relop : LT
             | GT
             | LE
             | GE
             | EQ
             | NE'''
    p[0] = p[1]

def p_expr_binop(p):
    '''expr : expr PLUS term
            | expr MINUS term'''
    p[0] = ('binop', p[2], p[1], p[3])

def p_expr_term(p):
    'expr : term'
    p[0] = p[1]

def p_term_binop(p):
    '''term : term TIMES factor
            | term DIVIDE factor'''
    p[0] = ('binop', p[2], p[1], p[3])

def p_term_factor(p):
    'term : factor'
    p[0] = p[1]

def p_factor_num(p):
    'factor : NUMBER'
    p[0] = ('num', p[1])

def p_factor_str(p):
    'factor : STRING'
    p[0] = ('str', p[1])

def p_factor_id(p):
    'factor : ID'
    p[0] = ('var', p[1], p.lineno(1))

def p_factor_paren(p):
    'factor : LPAREN expr RPAREN'
    p[0] = p[2]

def p_error(p):
    if p is None:
        print("語法錯誤：程式提早結束了，是不是少了 ENDROBOT 或其他 END？")
    else:
        print(f"Line {p.lineno}: 語法錯誤，'{p.value}' 附近的指令看不懂")

parser = yacc.yacc(debug=False, write_tables=False)

def parse(text):
    lexer.lineno = 1
    return parser.parse(text, lexer=lexer)