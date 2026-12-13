# RobotLang

用指令控制機器人走地圖、並且能畫圖的迷你程式語言（編譯器課 Final Project）。
支援直接執行，也能編譯成獨立的 Python 檔。

## 安裝與執行

先安裝 PLY：`py -m pip install ply`（Windows 請用 `py`，不要用 `python`）

    py main.py auto.robo maze1.txt                      直接執行
    py main.py auto.robo maze1.txt --animate            逐步動畫
    py main.py auto.robo maze1.txt --animate --delay=0.8   調整動畫速度（秒）
    py main.py auto.robo maze1.txt --compile            編譯成 auto_compiled.py
    py auto_compiled.py [--animate]                     執行編譯結果（不需要 PLY）

## 流程

    程式檔 → checker → lexer → parser → AST ─┬→ interpreter ⇄ world → 畫面
                                              └→ codegen → xxx_compiled.py

## 檔案分工

| 檔案 | 作用 |
|---|---|
| lexer.py | 切 Token（關鍵字表在這） |
| checker.py | 檢查 ROBOT / FOR / WHILE / IF 有沒有對應的 END |
| parser.py | 依 BNF 檢查文法、建語法樹 |
| world.py | 地圖、機器人位置、筆、每一步的畫面 |
| interpreter.py | 直接執行語法樹 |
| codegen.py | 把語法樹翻譯成 Python |
| main.py | 串起所有步驟 |

## 語言語法

- 外框：`ROBOT` … `ENDROBOT`
- 變數：`LET x = 5`（宣告）、`SET x = x + 1`（修改）、`PRINT x`
- 迴圈：`FOR i FROM 1 TO 5 … ENDFOR`、`WHILE 條件 … ENDWHILE`
- 條件：`IF 條件 THEN … ELSE … ENDIF`
- 機器人：`FORWARD`、`FORWARD n`、`TURN LEFT`、`TURN RIGHT`
- 畫筆：`PENUP`（抬筆）、`PENDOWN`（落筆；腳下這格也會留下痕跡）
- 詢問地圖：`FRONT_CLEAR`、`AT_GOAL`、`NOT`
- 註解：`//`

## 地圖格式

    S . . .
    # # # .
    . . . G

`S` 起點（剛好一個）、`G` 終點、`#` 牆、`.` 空地。機器人一開始面向東邊（右邊）。

## 規則

- 走一格、轉一次、抬筆或落筆各算 1 步。
- 撞牆會報錯並停在原地；機器人最多走 1000 步，程式最多執行 10 萬個敘述（防無限迴圈）。
- 走過的格子畫 `*`，機器人用 `> v < ^` 表示面向。

## 範例檔

| 檔案 | 內容 |
|---|---|
| manual.robo | 變數、算術、PRINT、FOR |
| auto.robo | WHILE + IF + FRONT_CLEAR，自動走到終點 |
| rhr.robo | 右手法則走迷宮（搭配 maze2.txt） |
| year.robo | 畫出 2027（搭配 year_map.txt） |
| bump.robo / short.robo | 撞牆、沒走到終點 |
| noend.robo / syn.robo | 缺 END、語法錯誤 |
| bad1.txt / bad2.txt | 地圖格式錯誤 |
| pen1.robo | 抬筆落筆小測試 |

## 開發用的小工具

`test_lexer.py`、`test_parser.py`、`test_checker.py` 可以單獨看 Token、語法樹、區塊檢查的輸出，
簡報講原理時可以截圖。

## 已知限制

- 不支援負號（`SET x = -5` 會報語法錯誤，請寫 `0 - 5`）。
- 沒有函式、陣列、輸入。
- 編譯版遇到型別錯誤（例如字串加數字），訊息是 Python 原本的英文。
- 動畫用 `cls` / `clear` 清畫面，不同終端機行為可能不同，上台前請先試過。

## Demo 腳本

上台建議的順序，每一步對應一個重點。指令都在 `RobotLang` 資料夾裡執行（Windows 請用 `py`）。

| 順序 | 指令 | 展示重點 |
|---|---|---|
| 1 | `py main.py manual.robo maze1.txt` | 變數、算術、`PRINT`、`FOR`（作業要求的基本功能） |
| 2 | `py main.py auto.robo maze1.txt --animate` | `WHILE`、`IF/ELSE`、`FRONT_CLEAR`：機器人自己走到終點 |
| 3 | `py main.py auto.robo maze1.txt --compile`，再執行 `py auto_compiled.py` | **編譯**：把我們的語言翻成獨立的 Python 檔，並執行翻譯結果 |
| 4 | `py main.py rhr.robo maze2.txt --animate --delay=0.15` | 右手法則走迷宮：用這個語言實作真正的演算法 |
| 5 | `py main.py noend.robo maze1.txt` | 編譯階段的錯誤：少了 `ENDWHILE`，執行前就被擋下 |
| 6 | `py main.py bump.robo maze1.txt` | 執行階段的錯誤：機器人撞牆 |
| 7 | `py main.py year.robo year_map.txt --animate --delay=0.1` | 壓軸：用 `PENUP` / `PENDOWN` 畫出 2027 |

### 預期輸出

**1. `manual.robo`**

```
Going forward
3
S * * *
# # # *
. . . v
Goal reached! 6 steps
```

**2. `auto.robo`（動畫播完後停在這張）**

```
S * * *
# # # *
. . . v
Goal reached! 6 steps
```

**3. 編譯**

`--compile` 會印出：

```
已編譯成 auto_compiled.py，用 py auto_compiled.py 執行（可加 --animate）
```

接著把 `auto.robo`（左）和 `auto_compiled.py`（右，拉到最下面的「你的程式（編譯結果）」）並排顯示：

```
auto.robo                          auto_compiled.py
────────────────────────────       ──────────────────────────────────
WHILE NOT AT_GOAL                  def _program():
    IF FRONT_CLEAR THEN                while not (_at_goal()):
        FORWARD                            _tick()
    ELSE                                   if _front_clear():
        TURN RIGHT                             _forward(1, 5)
    ENDIF                                  else:
ENDWHILE                                       _turn('RIGHT')
```

再執行 `py auto_compiled.py`，輸出和直接執行**完全相同**，而且這個檔案不需要 PLY 或其他原始碼就能跑。

**4. `rhr.robo`**

```
S * # . . . .
# * # . # # .
* * . . . # .
* # # # . # .
* * * # . . .
# # * # # # .
* * * * * * * >
Goal reached! 54 steps
```

**5. `noend.robo`**

```
Line 4: 少了 ENDWHILE（第 2 行的 WHILE 還沒關起來）
```

**6. `bump.robo`**（先畫出機器人停的位置，再顯示原因）

```
v . . .
# # # .
. . . G
Line 3: 機器人撞到牆了
```

**7. `year.robo`**

```
S * * . * * * . * * * . * * *
. . * . * . * . . . * . . . *
* * * . * . * . * * * . . . *
* . . . * . * . * . . . . . *
* * * . * * * . * * * . . . v
Goal reached! 77 steps
```

`year.robo` 必須是有 `PENUP` / `PENDOWN` 的版本（77 步）。沒有抬筆的舊版是 67 步，數字之間會連在一起。

### 不放進 Demo 的測試檔

| 檔案 | 用途 |
|---|---|
| `short.robo` | 沒走到終點，顯示 `Stopped. 2 steps (goal not reached)` |
| `syn.robo` | 語法錯誤（`TURN` 後面少了方向） |
| `pen1.robo` | 抬筆落筆的小測試 |
| `bad1.txt` / `bad2.txt` | 地圖格式錯誤（每列長度不同／沒有起點） |

### 上台前檢查

- [ ] 在**上台用的那台電腦**上把 7 個指令都跑過一遍，輸出和上面對得上。
- [ ] 動畫會用 `cls`（Windows）或 `clear` 清畫面，不同終端機行為可能不同，要實際看過。
- [ ] 刪掉舊的 `auto_compiled.py`，讓第 3 步現場產生。
