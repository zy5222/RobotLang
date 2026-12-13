from lexer import lexer

with open('auto.robo', encoding='utf-8') as f:
    lexer.input(f.read())

for tok in lexer:
    print(tok)