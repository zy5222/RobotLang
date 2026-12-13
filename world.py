"""world.py：地圖與機器人的狀態
讀入地圖檔，記錄機器人的位置、面向、走過的格子、筆是否放下，
並回答 FRONT_CLEAR / AT_GOAL。
每個動作（走、轉、抬筆、落筆）都會用 snapshot() 存一張畫面到 frames，
--animate 動畫就是播放 frames。
抬筆時走過的格子不留痕跡；落筆時腳下那格會留下痕跡。
地圖符號：S 起點、G 終點、# 牆、. 空地。
注意：編譯模式會把這個檔案整份複製進產生的 .py，所以這裡不要 import 其他自己寫的檔案。
"""
class WorldError(Exception):
    pass

# 方向：0=東 1=南 2=西 3=北，用 (列, 行) 表示位移
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]
ARROWS = ['>', 'v', '<', '^']


class World:
    def __init__(self, text):
        rows = []
        for line in text.splitlines():
            line = line.replace(' ', '').strip()
            if line:
                rows.append(list(line))
        if not rows:
            raise WorldError("地圖是空的")
        width = len(rows[0])
        for r in rows:
            if len(r) != width:
                raise WorldError("地圖每一列的長度必須一樣")
            for ch in r:
                if ch not in '.#SG':
                    raise WorldError(f"地圖裡有看不懂的符號 '{ch}'（只能用 . # S G）")
        starts = [(i, j) for i, r in enumerate(rows) for j, ch in enumerate(r) if ch == 'S']
        if len(starts) != 1:
            raise WorldError("地圖必須剛好有一個起點 S")
        self.grid = rows
        self.height, self.width = len(rows), width
        self.start = starts[0]
        self.pos = self.start
        self.dir = 0                       # 一開始面向東邊
        self.path = {self.start}
        self.pen_down = True               # 筆一開始是放下的
        self.steps = 0
        self.frames = []
        self.snapshot()

    # ---- 狀態查詢 ----
    def cell(self, r, c):
        if 0 <= r < self.height and 0 <= c < self.width:
            return self.grid[r][c]
        return '#'                         # 地圖外當作牆

    def front(self):
        dr, dc = DIRS[self.dir]
        return self.pos[0] + dr, self.pos[1] + dc

    def front_clear(self):
        return self.cell(*self.front()) != '#'

    def at_goal(self):
        return self.cell(*self.pos) == 'G'

    # ---- 動作 ----
    def step_forward(self):
        nr, nc = self.front()
        if self.cell(nr, nc) == '#':
            return False
        self.pos = (nr, nc)
        if self.pen_down:
            self.path.add(self.pos)
        self.steps += 1
        self.snapshot()
        return True

    def turn(self, side):
        self.dir = (self.dir + (1 if side == 'RIGHT' else -1)) % 4
        self.steps += 1
        self.snapshot()

    def set_pen(self, down):
        self.pen_down = down
        if down:
            self.path.add(self.pos)        # 落筆時，腳下這格也會留下痕跡
        self.steps += 1
        self.snapshot()

    # ---- 畫面 ----
    def snapshot(self):
        self.frames.append((self.pos, self.dir, frozenset(self.path), self.steps))

    def render(self, frame):
        pos, d, path, steps = frame
        lines = []
        for i, row in enumerate(self.grid):
            out = []
            for j, ch in enumerate(row):
                if (i, j) == pos:
                    out.append(ARROWS[d])
                elif ch == '#':
                    out.append('#')
                elif ch == 'G':
                    out.append('G')
                elif (i, j) == self.start:
                    out.append('S')
                elif (i, j) in path:
                    out.append('*')
                else:
                    out.append('.')
            lines.append(' '.join(out))
        return '\n'.join(lines)