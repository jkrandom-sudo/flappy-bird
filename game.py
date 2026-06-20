#!/usr/bin/env python3
"""Flappy Bird - 控制台版

使用 curses 库实现的终端 Flappy Bird 游戏。
所有游戏逻辑在 GameState 类中，不依赖 curses，便于测试。
"""

import curses
import math
import os
import random
import sys

from i18n import t


class GameState:
    """游戏核心逻辑，不依赖 curses

    管理小鸟物理、管道生成与移动、碰撞检测、计分、难度变化和最高分持久化。
    """

    # ---- 物理常量 ----
    GRAVITY = 0.4
    FLAP_VELOCITY = -2.0

    # ---- 场景尺寸 ----
    SCREEN_WIDTH = 80
    SCREEN_HEIGHT = 24
    GROUND_HEIGHT = 2

    # ---- 小鸟 ----
    BIRD_X = 10          # 固定水平位置
    BIRD_HEIGHT = 2      # 小鸟占 2 行

    # ---- 管道 ----
    PIPE_WIDTH = 3
    BASE_GAP_SIZE = 8
    MIN_GAP_SIZE = 4
    PIPE_SPAWN_INTERVAL = 35

    # ---- 难度 ----
    BASE_SPEED = 1
    MAX_SPEED = 4

    def __init__(self, scores_path=None):
        """初始化游戏状态

        Args:
            scores_path: 分数文件路径，为 None 则使用默认路径 scores.txt
        """
        if scores_path is None:
            self.scores_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), 'scores.txt'
            )
        else:
            self.scores_path = scores_path
        self.reset()

    # ------------------------------------------------------------------
    # 公开方法
    # ------------------------------------------------------------------

    def reset(self):
        """重置游戏到初始状态"""
        self.bird_y = float(self.SCREEN_HEIGHT // 2)
        self.bird_velocity = 0.0
        self.pipes = []               # list[dict]: x, gap_y, gap_size, passed
        self.score = 0
        self.game_over = False
        self.frame_count = 0
        self.speed = self.BASE_SPEED
        self.gap_size = self.BASE_GAP_SIZE
        self.player_name = "BIR"

    def tick(self):
        """推进一帧游戏逻辑

        包括：重力下落、管道移动与生成、计分、碰撞检测。
        """
        if self.game_over:
            return

        self.frame_count += 1

        # ---- 难度更新 ----
        self.speed = min(self.MAX_SPEED, self.BASE_SPEED + self.score // 5)
        self.gap_size = max(self.MIN_GAP_SIZE, self.BASE_GAP_SIZE - self.score // 3)

        # ---- 物理 ----
        self.bird_velocity += self.GRAVITY
        self.bird_y += self.bird_velocity

        # ---- 管道生成 ----
        interval = max(18, self.PIPE_SPAWN_INTERVAL - self.score // 2)
        if self.frame_count % interval == 0:
            self._spawn_pipe()

        # ---- 管道移动 ----
        for pipe in self.pipes:
            pipe['x'] -= self.speed

        # 移除完全离开屏幕的管道
        self.pipes = [p for p in self.pipes if p['x'] + self.PIPE_WIDTH > 0]

        # ---- 计分 ----
        for pipe in self.pipes:
            if not pipe['passed'] and pipe['x'] + self.PIPE_WIDTH < self.BIRD_X:
                pipe['passed'] = True
                self.score += 1

        # ---- 碰撞检测 ----
        if self.is_collided():
            self.game_over = True

    def flap(self):
        """拍翅膀：设置向上速度"""
        if not self.game_over:
            self.bird_velocity = self.FLAP_VELOCITY

    def is_collided(self):
        """检测小鸟是否与天花板、地面或管道碰撞

        Returns:
            True 表示发生碰撞
        """
        bird_top = math.floor(self.bird_y)
        bird_bottom = bird_top + self.BIRD_HEIGHT

        # 天花板
        if bird_top < 0:
            return True

        # 地面
        if bird_bottom > self.SCREEN_HEIGHT - self.GROUND_HEIGHT:
            return True

        # 管道碰撞
        bird_left = self.BIRD_X
        bird_right = self.BIRD_X + 1   # 小鸟水平占 1 列

        for pipe in self.pipes:
            pipe_left = pipe['x']
            pipe_right = pipe['x'] + self.PIPE_WIDTH

            # 水平重叠
            if bird_right >= pipe_left and bird_left < pipe_right:
                # 顶部管道区域：第 0 行 ~ gap_y-1 行
                if bird_top < pipe['gap_y']:
                    return True
                # 底部管道区域：gap_y+gap_size 行 ~ 地面
                if bird_bottom > pipe['gap_y'] + pipe['gap_size']:
                    return True

        return False

    def get_score(self):
        """返回当前分数"""
        return self.score

    def get_pipes(self):
        """返回管道列表"""
        return self.pipes

    def get_bird_position(self):
        """返回小鸟位置 (x, y)"""
        return (self.BIRD_X, int(self.bird_y))

    # ------------------------------------------------------------------
    # 最高分持久化
    # ------------------------------------------------------------------

    def get_high_scores(self, max_count=5):
        """从分数文件读取最高分列表

        Args:
            max_count: 返回的最大条目数

        Returns:
            list[(name, score)] 按分数降序排列
        """
        scores = []
        try:
            with open(self.scores_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split(',')
                    if len(parts) == 2:
                        try:
                            name = parts[0].strip()
                            score = int(parts[1].strip())
                            scores.append((name, score))
                        except ValueError:
                            pass
        except FileNotFoundError:
            pass
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:max_count]

    def save_score(self, name=None):
        """保存当前分数到文件

        Args:
            name: 玩家名，为 None 则使用 self.player_name
        """
        if name is None:
            name = self.player_name
        scores = self.get_high_scores(100)
        scores.append((name, self.score))
        scores.sort(key=lambda x: x[1], reverse=True)
        try:
            with open(self.scores_path, 'w') as f:
                for n, s in scores:
                    f.write(f"{n},{s}\n")
        except IOError:
            pass

    # ------------------------------------------------------------------
    # 内部方法
    # ------------------------------------------------------------------

    def _spawn_pipe(self):
        """在屏幕右侧生成一个新管道"""
        max_gap_y = self.SCREEN_HEIGHT - self.GROUND_HEIGHT - self.gap_size - 2
        min_gap_y = 2
        gap_y = random.randint(min_gap_y, max_gap_y)
        self.pipes.append({
            'x': self.SCREEN_WIDTH,
            'gap_y': gap_y,
            'gap_size': self.gap_size,
            'passed': False,
        })


# ======================================================================
# 渲染与主循环（依赖 curses）
# ======================================================================


def render(stdscr, state, ground_offset, lang="zh_CN"):
    """使用 curses 渲染一帧游戏画面

    Args:
        stdscr: curses 窗口对象
        state: GameState 实例
        ground_offset: 地面滚动偏移量
        lang: 语言代码
    """
    stdscr.clear()
    height, width = stdscr.getmaxyx()

    ground_y = state.SCREEN_HEIGHT - state.GROUND_HEIGHT

    # ---- 绘制管道 ----
    for pipe in state.get_pipes():
        for col in range(pipe['x'], pipe['x'] + state.PIPE_WIDTH):
            if col < 0 or col >= width:
                continue
            # 顶部管道
            for row in range(0, pipe['gap_y']):
                if row >= ground_y:
                    break
                try:
                    ch = '=' if row == pipe['gap_y'] - 1 else '#'
                    stdscr.addch(row, col, ch)
                except curses.error:
                    pass
            # 底部管道
            bottom_start = pipe['gap_y'] + pipe['gap_size']
            for row in range(bottom_start, ground_y):
                if row >= ground_y:
                    break
                try:
                    ch = '=' if row == bottom_start else '#'
                    stdscr.addch(row, col, ch)
                except curses.error:
                    pass

    # ---- 绘制小鸟 ----
    bird_x, bird_y = state.get_bird_position()
    if 0 <= bird_x < width and 0 <= bird_y < height:
        try:
            # 上升时显示 '^'，下降时显示 '@'
            head = '^' if state.bird_velocity < 0 else '@'
            stdscr.addch(bird_y, bird_x, head)
            if bird_y + 1 < ground_y:
                stdscr.addch(bird_y + 1, bird_x, 'o')
        except curses.error:
            pass

    # ---- 绘制地面（滚动效果） ----
    ground_pattern = ['_', '~', '_', '_', '~', '_', '~', '~', '_', '_']
    for row in range(ground_y, min(state.SCREEN_HEIGHT, height)):
        for col in range(width):
            idx = (col + ground_offset) % len(ground_pattern)
            try:
                stdscr.addch(row, col, ground_pattern[idx])
            except curses.error:
                pass

    # ---- 绘制分数 ----
    score_text = t(lang, "score_display", score=state.get_score())
    try:
        stdscr.addstr(0, width // 2 - len(score_text) // 2, score_text)
    except curses.error:
        pass

    # ---- 绘制难度指示 ----
    info_text = t(lang, "difficulty_display", speed=state.speed, gap=state.gap_size)
    try:
        stdscr.addstr(0, width - len(info_text) - 1, info_text)
    except curses.error:
        pass

    stdscr.refresh()


def draw_game_over(stdscr, state, lang="zh_CN"):
    """绘制游戏结束画面（支持多语言 + 最高分列表）"""
    height, width = stdscr.getmaxyx()
    stdscr.clear()

    # 标题
    title = t(lang, "game_over")
    try:
        stdscr.addstr(height // 2 - 6, width // 2 - len(title) // 2,
                      title, curses.A_BOLD)
    except curses.error:
        pass

    # 当前分数
    score_text = t(lang, "current_score", score=state.get_score())
    try:
        stdscr.addstr(height // 2 - 4, width // 2 - len(score_text) // 2,
                      score_text)
    except curses.error:
        pass

    # 玩家名
    name_text = t(lang, "player_name", name=state.player_name)
    try:
        stdscr.addstr(height // 2 - 3, width // 2 - len(name_text) // 2,
                      name_text)
    except curses.error:
        pass

    # 最高分列表
    hs_title = t(lang, "high_scores_title")
    try:
        stdscr.addstr(height // 2 - 1, width // 2 - len(hs_title) // 2,
                      hs_title)
    except curses.error:
        pass

    high_scores = state.get_high_scores(5)
    for i, (name, score) in enumerate(high_scores):
        hs_text = t(lang, "high_score_entry", rank=i + 1, name=name, score=score)
        try:
            stdscr.addstr(height // 2 + i, width // 2 - len(hs_text) // 2,
                          hs_text)
        except curses.error:
            pass

    # 操作提示
    restart_text = t(lang, "restart_quit_hint")
    try:
        stdscr.addstr(height // 2 + 6, width // 2 - len(restart_text) // 2,
                      restart_text)
    except curses.error:
        pass

    stdscr.refresh()


def draw_pause(stdscr, lang="zh_CN"):
    """绘制暂停提示"""
    height, width = stdscr.getmaxyx()
    pause_text = t(lang, "paused")
    try:
        stdscr.addstr(height // 2, width // 2 - len(pause_text) // 2,
                      pause_text, curses.A_BLINK)
    except curses.error:
        pass
    stdscr.refresh()


def draw_start_screen(stdscr, state, lang="zh_CN"):
    """绘制开始画面，让玩家输入名字并显示操作说明"""
    height, width = stdscr.getmaxyx()
    stdscr.clear()

    # 标题
    title = t(lang, "title")
    try:
        stdscr.addstr(height // 2 - 4, width // 2 - len(title) // 2,
                      title, curses.A_BOLD)
    except curses.error:
        pass

    # 名字输入提示
    prompt = t(lang, "name_prompt")
    try:
        stdscr.addstr(height // 2 - 2, width // 2 - len(prompt) // 2, prompt)
    except curses.error:
        pass

    # 默认名字
    default_name = t(lang, "default_name")
    try:
        stdscr.addstr(height // 2, width // 2 - 2, default_name)
    except curses.error:
        pass

    # 获取输入
    curses.echo()
    name = ""
    try:
        name = stdscr.getstr(height // 2, width // 2 - 2, 3).decode('utf-8')
    except Exception:
        pass
    curses.noecho()

    if name.strip():
        state.player_name = name.strip().upper()[:3]
    else:
        state.player_name = default_name

    # 操作说明
    instructions = [
        t(lang, "instructions_title"),
        t(lang, "instructions_flap"),
        t(lang, "instructions_pause"),
        t(lang, "instructions_restart"),
        t(lang, "instructions_quit"),
        "",
        t(lang, "instructions_start"),
    ]
    for i, line in enumerate(instructions):
        try:
            stdscr.addstr(height // 2 + 2 + i, width // 2 - len(line) // 2,
                          line)
        except curses.error:
            pass

    stdscr.refresh()
    stdscr.getch()


def main(stdscr):
    """主函数：初始化 curses 并运行游戏循环"""
    # ---- 语言设置 ----
    lang = "zh_CN"  # 默认语言

    # ---- curses 初始化 ----
    curses.curs_set(0)       # 隐藏光标
    stdscr.nodelay(1)        # 非阻塞输入
    stdscr.timeout(50)       # 50 ms 刷新间隔

    # ---- 检查终端尺寸 ----
    height, width = stdscr.getmaxyx()
    if height < GameState.SCREEN_HEIGHT or width < GameState.SCREEN_WIDTH:
        stdscr.clear()
        msg = t(lang, "terminal_size_required",
                width=GameState.SCREEN_WIDTH, height=GameState.SCREEN_HEIGHT)
        try:
            stdscr.addstr(0, 0, msg)
        except curses.error:
            pass
        stdscr.refresh()
        stdscr.timeout(3000)
        stdscr.getch()
        return

    # ---- 游戏初始化 ----
    state = GameState()
    draw_start_screen(stdscr, state, lang)

    # ---- 游戏循环 ----
    ground_offset = 0
    paused = False
    running = True

    while running:
        key = stdscr.getch()

        # 退出
        if key in (ord('q'), ord('Q')):
            running = False
            break

        # 游戏结束状态
        if state.game_over:
            if key in (ord('r'), ord('R')):
                state.reset()
                ground_offset = 0
                paused = False
                draw_start_screen(stdscr, state, lang)
            continue

        # 暂停切换
        if key in (ord('p'), ord('P')):
            paused = not paused

        # 拍翅膀
        if key == ord(' ') and not paused:
            state.flap()
            print('\a', end='', flush=True)  # 终端铃声

        # 暂停状态
        if paused:
            draw_pause(stdscr, lang)
            continue

        # ---- 更新 ----
        state.tick()

        # 碰撞音效
        if state.game_over:
            print('\a', end='', flush=True)

        # 地面滚动偏移
        ground_offset = (ground_offset + state.speed) % 10

        # ---- 渲染 ----
        if state.game_over:
            state.save_score()
            draw_game_over(stdscr, state, lang)
        else:
            render(stdscr, state, ground_offset, lang)


if __name__ == '__main__':
    curses.wrapper(main)
