"""checker.py：區塊檢查（第一關）
用堆疊檢查 ROBOT / FOR / WHILE / IF 有沒有對應的 END，缺了就指出哪一行沒關。
這一關在 parser 之前，目的是給出比較好懂的錯誤訊息。
"""
import lexer as lexmod
from lexer import lexer

OPEN = {'ROBOT': 'ENDROBOT', 'FOR': 'ENDFOR',
        'WHILE': 'ENDWHILE', 'IF': 'ENDIF'}
CLOSE = set(OPEN.values())


def check_blocks(source):
    """檢查 ROBOT / FOR / WHILE / IF 有沒有正確關起來。"""
    lexmod.lex_quiet = True
    lexer.input(source)
    lexer.lineno = 1
    stack = []
    try:
        for tok in lexer:
            if tok.type in OPEN:
                stack.append(tok)
            elif tok.type == 'ELSE':
                if not stack or stack[-1].type != 'IF':
                    return f"Line {tok.lineno}: ELSE 前面沒有對應的 IF"
            elif tok.type in CLOSE:
                if not stack:
                    return f"Line {tok.lineno}: 多了一個 {tok.type}，前面沒有對應的開頭"
                top = stack[-1]
                if OPEN[top.type] != tok.type:
                    return (f"Line {tok.lineno}: 少了 {OPEN[top.type]}"
                            f"（第 {top.lineno} 行的 {top.type} 還沒關起來）")
                stack.pop()
    finally:
        lexmod.lex_quiet = False

    if stack:
        top = stack[-1]
        return (f"Line {top.lineno}: 少了 {OPEN[top.type]}"
                f"（{top.type} 一直沒有關起來）")
    return None