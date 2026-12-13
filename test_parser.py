import pprint
from parser import parse

for name in ['auto.robo', 'manual.robo']:
    print("=" * 10, name, "=" * 10)
    with open(name, encoding='utf-8') as f:
        ast = parse(f.read())
    pprint.pprint(ast, width=70)