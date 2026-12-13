"""interpreter.py：執行語法樹（直譯）
走訪 parser 產生的 AST，一個節點一個節點執行。
變數存在 self.env；機器人動作（FORWARD、TURN、PENUP、PENDOWN）
和詢問（FRONT_CLEAR、AT_GOAL）交給 world.py。
有兩個安全上限（MAX_STEPS、MAX_TICKS），避免無限迴圈當機。
"""
class RobotError(Exception):
    pass

MAX_TICKS = 100000     # 最多執行幾個敘述（防止無限迴圈）
MAX_STEPS = 1000       # 機器人最多走幾步


class Interpreter:
    def __init__(self, world):
        self.env = {}
        self.world = world
        self.ticks = 0

    def run(self, ast):
        _, stmts = ast
        self.exec_block(stmts)

    def exec_block(self, stmts):
        for s in stmts:
            self.exec_stmt(s)

    def exec_stmt(self, s):
        self.ticks += 1
        if self.ticks > MAX_TICKS:
            raise RobotError("程式跑太久了，是不是有無限迴圈？")
        kind = s[0]

        if kind == 'decl':
            _, name, expr, line = s
            self.env[name] = self.eval(expr)

        elif kind == 'assign':
            _, name, expr, line = s
            if name not in self.env:
                raise RobotError(f"Line {line}: 變數 {name} 還沒用 LET 宣告就想 SET")
            self.env[name] = self.eval(expr)

        elif kind == 'print':
            print(self.eval(s[1]))

        elif kind == 'forward':
            _, expr, line = s
            n = 1 if expr is None else self.eval(expr)
            if not isinstance(n, int) or n < 0:
                raise RobotError(f"Line {line}: FORWARD 後面要接一個不是負數的整數")
            for _ in range(n):
                self.check_steps()
                if not self.world.step_forward():
                    raise RobotError(f"Line {line}: 機器人撞到牆了")

        elif kind == 'turn':
            _, side, line = s
            self.check_steps()
            self.world.turn(side)

        elif kind == 'pen':
            _, state, line = s
            self.check_steps()
            self.world.set_pen(state == 'DOWN')

        elif kind == 'if':
            _, cond, then_stmts, else_stmts = s
            if self.eval_cond(cond):
                self.exec_block(then_stmts)
            else:
                self.exec_block(else_stmts)

        elif kind == 'for':
            _, name, start, end, body = s
            a, b = self.eval(start), self.eval(end)
            if not (isinstance(a, int) and isinstance(b, int)):
                raise RobotError("FOR 的 FROM 和 TO 必須是整數")
            for v in range(a, b + 1):
                self.env[name] = v
                self.exec_block(body)

        elif kind == 'while':
            _, cond, body = s
            while self.eval_cond(cond):
                self.exec_block(body)
                self.ticks += 1
                if self.ticks > MAX_TICKS:
                    raise RobotError("程式跑太久了，是不是有無限迴圈？")

    def check_steps(self):
        if self.world.steps >= MAX_STEPS:
            raise RobotError(f"機器人已經走了 {MAX_STEPS} 步還沒停，可能在繞圈圈")

    # ---- 條件（比較 或 詢問地圖）----
    def eval_cond(self, c):
        if c[0] == 'sense':
            return self.world.front_clear() if c[1] == 'front_clear' else self.world.at_goal()
        if c[0] == 'not':
            return not self.eval_cond(c[1])
        return self.eval(c)

    def eval(self, e):
        kind = e[0]
        if kind in ('num', 'str'):
            return e[1]
        if kind == 'var':
            _, name, line = e
            if name not in self.env:
                raise RobotError(f"Line {line}: 變數 {name} 還沒宣告")
            return self.env[name]
        if kind == 'binop':
            _, op, left, right = e
            l, r = self.eval(left), self.eval(right)
            try:
                if op == '+':  return l + r
                if op == '-':  return l - r
                if op == '*':  return l * r
                if op == '/':
                    q = l / r
                    return int(q) if q == int(q) else q
                if op == '<':  return l < r
                if op == '>':  return l > r
                if op == '<=': return l <= r
                if op == '>=': return l >= r
                if op == '==': return l == r
                if op == '!=': return l != r
            except ZeroDivisionError:
                raise RobotError("除以零")
            except TypeError:
                raise RobotError(f"型別錯誤：不能對 {l!r} 和 {r!r} 做 {op}")