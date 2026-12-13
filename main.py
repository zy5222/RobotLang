"""main.py：程式進入點
用法：
  py main.py 程式檔 地圖檔 [--animate] [--delay=秒數]    直譯執行
  py main.py 程式檔 地圖檔 --compile                     編譯成 xxx_compiled.py
依序過關：checker（區塊配對）→ parser（文法）→ world（地圖）→ 執行或編譯，
任何一關失敗就停下來報錯。
"""
import contextlib
import io
import os
import sys
import time
from parser import parse
from interpreter import Interpreter, RobotError
from checker import check_blocks
from world import World, WorldError
from codegen import CodeGen


def read_file(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"找不到檔案：{path}（檢查檔名，以及是不是在 RobotLang 資料夾裡執行）")
        return None


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def play(world, delay):
    """把每一步的畫面依序播出來，最後一張會留在螢幕上。"""
    for frame in world.frames:
        clear_screen()
        print(world.render(frame))
        print(f"step {frame[3]}")
        time.sleep(delay)


def main():
    args = sys.argv[1:]
    animate = '--animate' in args
    compile_mode = '--compile' in args
    delay = 0.4
    for a in args:
        if a.startswith('--delay='):
            try:
                delay = float(a.split('=', 1)[1])
            except ValueError:
                print("--delay= 後面要接數字，例如 --delay=0.5")
                return
    files = [a for a in args if not a.startswith('--')]
    if len(files) != 2:
        print("用法：")
        print("  py main.py 程式檔 地圖檔 [--animate] [--delay=秒數]   直接執行")
        print("  py main.py 程式檔 地圖檔 --compile                  編譯成 Python 檔")
        return

    source = read_file(files[0])
    map_text = read_file(files[1])
    if source is None or map_text is None:
        return

    err = check_blocks(source)         # 第一關：區塊有沒有關好
    if err:
        print(err)
        return

    ast = parse(source)                # 第二關：文法
    if ast is None:
        return

    try:
        world = World(map_text)        # 第三關：地圖
    except WorldError as e:
        print(f"地圖錯誤：{e}")
        return

    if compile_mode:                   # 編譯模式：產生 Python 檔，不執行
        try:
            code = CodeGen().generate(ast, map_text)
        except RobotError as e:
            print(e)
            return
        out = os.path.splitext(files[0])[0] + '_compiled.py'
        with open(out, 'w', encoding='utf-8') as f:
            f.write(code)
        print(f"已編譯成 {out}，用 py {out} 執行（可加 --animate）")
        return

    error = None
    buf = io.StringIO()                # 先把程式的 PRINT 輸出收起來
    with contextlib.redirect_stdout(buf):
        try:
            Interpreter(world).run(ast)    # 第四關：執行
        except RobotError as e:
            error = e
    program_output = buf.getvalue()

    if animate:
        play(world, delay)             # 動畫播完，最後一張留在螢幕上
        print(program_output, end='')
    else:
        print(program_output, end='')
        print(world.render(world.frames[-1]))

    if error:
        print(error)
    elif world.at_goal():
        print(f"Goal reached! {world.steps} steps")
    else:
        print(f"Stopped. {world.steps} steps (goal not reached)")


if __name__ == '__main__':
    main()