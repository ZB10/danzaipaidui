"""疯狂农场 - 自动收菜 & 卖菜脚本

用法：
    1. 先用 capture_tool.py 截好模板（如 成熟菜.png、卖菜按钮.png）放到 templates/ 目录
    2. python auto_farm.py 启动
    3. 鼠标快速甩到屏幕左上角(0,0)可强制停止（pyautogui 内置保护）
"""
import os
import time
import random
import cv2
import numpy as np
import mss
import pyautogui

# ========== 配置区（按你的屏幕分辨率改） ==========
SCREEN_REGION = {"top": 0, "left": 0, "width": 1920, "height": 1080}  # 截图区域
MATCH_THRESHOLD = 0.8      # 模板匹配相似度阈值（0~1，越高越严格，0.8 是经验值）
LOOP_INTERVAL = 1.0        # 主循环间隔（秒），太快可能被反作弊盯上
ACTION_INTERVAL = 0.5      # 单次点击后冷却（秒）
TEMPLATE_DIR = "templates" # 模板图片目录
STARTUP_DELAY = 3          # 启动后留几秒切回游戏窗口
# ===================================================

# pyautogui 防恶意保护保留开启（默认 True），鼠标甩到左上角(0,0)即停


def load_templates():
    """加载模板目录下所有 png，文件名作为 key"""
    templates = {}
    if not os.path.exists(TEMPLATE_DIR):
        print(f"模板目录不存在：{TEMPLATE_DIR}，请先运行 capture_tool.py 截模板")
        return templates
    for name in os.listdir(TEMPLATE_DIR):
        if name.endswith(".png"):
            img = cv2.imread(os.path.join(TEMPLATE_DIR, name), cv2.IMREAD_COLOR)
            if img is not None:
                templates[name] = img
    print(f"已加载 {len(templates)} 个模板：{list(templates.keys())}")
    return templates


def grab_screen():
    """截取当前屏幕指定区域，返回 BGR 格式 numpy 数组"""
    with mss.mss() as sct:
        shot = np.array(sct.grab(SCREEN_REGION))
    return cv2.cvtColor(shot, cv2.COLOR_BGRA2BGR)


def find_and_click(screen, template, name):
    """在 screen 中查找 template，匹配则点击中心点（带随机抖动避免精确点击）"""
    h, w = template.shape[:2]
    res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    if max_val >= MATCH_THRESHOLD:
        # 中心点 + 随机抖动，让点击位置每次都不完全一样
        cx = max_loc[0] + w // 2 + random.randint(-3, 3)
        cy = max_loc[1] + h // 2 + random.randint(-3, 3)
        pyautogui.click(cx, cy)
        print(f"[{time.strftime('%H:%M:%S')}] 点击 {name} -> ({cx},{cy}) 相似度 {max_val:.2f}")
        return True
    return False


def main():
    print("=== 疯狂农场自动脚本启动 ===")
    print("提示：鼠标快速甩到屏幕左上角(0,0) 可强制停止")
    print(f"{STARTUP_DELAY} 秒后开始，请切回游戏窗口...")
    time.sleep(STARTUP_DELAY)

    templates = load_templates()
    if not templates:
        print("没有可用模板，退出")
        return

    try:
        while True:
            screen = grab_screen()
            # 一帧只点一个目标，从第一个匹配到的开始
            for name, tmpl in templates.items():
                if find_and_click(screen, tmpl, name):
                    time.sleep(ACTION_INTERVAL)
                    break
            time.sleep(LOOP_INTERVAL)
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
