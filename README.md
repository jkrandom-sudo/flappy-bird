# Flappy Bird - 控制台版 🐦

一个用 Python + curses 库实现的终端版 Flappy Bird 游戏。

## 游戏预览 / Preview

```
               分数: 5
  ###        ###
  ###  ^    ###
  ###  o    ###
  ###       ###
       ###
       ###
       ###
  ~~__~___~__~_~___
```

终端中的 Flappy Bird！按空格控制小鸟飞行，穿过管道获得分数。

## 功能特性 / Features

- 🎮 **经典 Flappy Bird 玩法**：空格键控制小鸟飞行，穿过管道间隙
- 📈 **难度递增**：速度逐渐加快，管道间隙逐渐缩小
- 🏆 **最高分记录**：自动保存 Top 5 最高分到 `scores.txt`
- ⏸️ **暂停/继续**：按 P 键随时暂停
- 🎯 **玩家名字**：游戏开始前可输入名字（3字符）
- 🔔 **音效提示**：使用终端铃声（`\a`）提供碰撞和飞行动作反馈
- 📜 **中文界面**：所有游戏提示和界面文字均为中文
- 🌍 **无外部依赖**：仅使用 Python 3 标准库（curses, random, json, os）

## 操作说明 / Controls

| 按键 | 功能 |
|------|------|
| `空格` | 拍翅膀（小鸟上升） |
| `P` | 暂停/继续 |
| `R` | 游戏结束后重新开始 |
| `Q` | 退出游戏 |

## 安装与运行 / Installation & Running

```bash
# 确保 Python 3.6+ 已安装（curses 是标准库，无需额外安装）
python3 game.py
```

**注意**：游戏需要终端窗口至少 80x24 字符大小。macOS/Linux 终端均支持 curses。

## 项目结构 / Project Structure

```
flappy-bird/
├── game.py          # 主游戏文件（GameState 类 + curses 渲染）
├── tests/
│   └── test_game.py # 55 个单元测试（不依赖 curses）
├── scores.txt       # 最高分持久化文件
├── .gitignore
└── README.md        # 本文件
```

## 技术架构 / Architecture

游戏采用 **核心逻辑与渲染分离** 的设计模式：

- **GameState 类**：包含所有游戏逻辑（物理、碰撞检测、计分、难度管理），**完全不依赖 curses**，可单独测试
- **渲染函数**：`render()`, `draw_game_over()`, `draw_start_screen()` 等函数使用 curses 进行终端渲染
- **主循环**：`main()` 函数管理游戏循环、键盘输入和状态切换

### GameState 公开 API

| 方法 | 说明 |
|------|------|
| `tick()` | 推进一帧游戏逻辑（物理、管道、碰撞） |
| `flap()` | 拍翅膀（设置向上速度） |
| `is_collided()` | 检测是否发生碰撞 |
| `get_score()` | 获取当前分数 |
| `get_pipes()` | 获取管道列表 |
| `get_bird_position()` | 获取小鸟位置 (x, y) |
| `reset()` | 重置游戏状态 |
| `save_score(name)` | 保存分数到文件 |
| `get_high_scores(n)` | 获取 Top N 最高分 |

## 运行测试 / Running Tests

```bash
# 安装 pytest（如未安装）
pip install pytest

# 运行全部 55 个测试
cd flappy-bird && python3 -m pytest tests/test_game.py -v

# 运行测试（简短输出）
python3 -m pytest tests/test_game.py -q
```

测试覆盖：初始状态、重力与飞行、管道生成与移动、碰撞检测（天花板/地面/顶部管道/底部管道/间隙无碰撞）、计分、难度递增、最高分持久化、重置、边界情况。

## GitHub

[https://github.com/jkrandom-sudo/flappy-bird](https://github.com/jkrandom-sudo/flappy-bird)

## License

MIT
