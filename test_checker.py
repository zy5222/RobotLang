from checker import check_blocks

files = ['auto.robo', 'noend.robo']
for name in files:
    with open(name, encoding='utf-8') as f:
        result = check_blocks(f.read())
    print(name, '->', result if result else '沒問題')