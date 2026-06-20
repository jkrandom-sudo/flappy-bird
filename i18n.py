"""Bilingual strings for Flappy Bird."""

STRINGS = {
    "zh_CN": {
        # Start screen
        "title": "Flappy Bird",
        "name_prompt": "请输入你的名字（3个字符，默认 BIR）:",
        "default_name": "BIR",
        "instructions_title": "操作说明:",
        "instructions_flap": "  空格键 - 拍翅膀（上升）",
        "instructions_pause": "  P 键  - 暂停 / 继续",
        "instructions_restart": "  R 键  - 重新开始（游戏结束后）",
        "instructions_quit": "  Q 键  - 退出游戏",
        "instructions_start": "按任意键开始游戏...",
        # In-game display
        "score_display": "分数: {score}",
        "difficulty_display": "速度 {speed}  间隙 {gap}",
        # Pause
        "paused": "=== 暂停中 ===",
        # Game over screen
        "game_over": "游戏结束!",
        "current_score": "得分: {score}",
        "player_name": "玩家: {name}",
        "high_scores_title": "--- 最高分 ---",
        "high_score_entry": "{rank}. {name}: {score}",
        "restart_quit_hint": "按 R 重新开始  |  按 Q 退出",
        # Terminal size error
        "terminal_size_required": "终端窗口至少需要 {width}x{height}",
    },
    "en_US": {
        # Start screen
        "title": "Flappy Bird",
        "name_prompt": "Enter your name (3 chars, default BIR):",
        "default_name": "BIR",
        "instructions_title": "Instructions:",
        "instructions_flap": "  SPACE - Flap (fly up)",
        "instructions_pause": "  P     - Pause / Resume",
        "instructions_restart": "  R     - Restart (after game over)",
        "instructions_quit": "  Q     - Quit",
        "instructions_start": "Press any key to start...",
        # In-game display
        "score_display": "Score: {score}",
        "difficulty_display": "Speed {speed}  Gap {gap}",
        # Pause
        "paused": "=== PAUSED ===",
        # Game over screen
        "game_over": "Game Over!",
        "current_score": "Score: {score}",
        "player_name": "Player: {name}",
        "high_scores_title": "--- High Scores ---",
        "high_score_entry": "{rank}. {name}: {score}",
        "restart_quit_hint": "Press R to Restart  |  Press Q to Quit",
        # Terminal size error
        "terminal_size_required": "Terminal window must be at least {width}x{height}",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    """Translate a string key to the specified language.

    Args:
        lang: Language code (e.g., "zh_CN", "en_US")
        key: String key to translate
        **kwargs: Format arguments for the string

    Returns:
        Translated string, falling back to English if lang not found
    """
    table = STRINGS.get(lang) or STRINGS["en_US"]
    s = table.get(key)
    if s is None:
        s = STRINGS["en_US"].get(key, key)
    if kwargs:
        try:
            return s.format(**kwargs)
        except Exception:
            return s
    return s
