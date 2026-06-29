"""疯狂农场 - 自动收菜 & 卖菜状态机脚本

业务流程见 业务文档.md
配置区坐标/模板路径待回家确认后填入（标记 TODO 的位置）

状态机：
    收获阶段 ──"未熟/锁定"──> 移动阶段 ──> 收获阶段
            ──"仓库满"────> 卖货阶段 ──> 挂机等10分钟 ──> 收获阶段
"""
import os
import time
import random
import cv2
import numpy as np
import mss
import pyautogui

# ========== 配置区（回家确认后填写） ==========
# 截图区域：TODO 回家确认分辨率后改
SCREEN_REGION = {"top": 0, "left": 0, "width": 1920, "height": 1080}

# 按钮屏幕坐标 (x, y)：TODO 回家截图确认后填
HARVEST_BTN_POS = (0, 0)         # 收获按钮
WAREHOUSE_BTN_POS = (0, 0)       # 仓库按钮
SELECT_ALL_BTN_POS = (0, 0)      # 全选按钮
SELL_BTN_POS = (0, 0)            # 出售按钮

# 准星位置（屏幕正中，固定不动）
CROSSHAIR_POS = (SCREEN_REGION["width"] // 2, SCREEN_REGION["height"] // 2)

# 提示模板文件名（放 templates/ 目录，TODO 回家截模板）
TEMPLATE_DIR = "templates"
HINT_UNRIPE = "未成熟.png"       # "农作物未成熟"提示
HINT_LOCKED = "被锁定.png"       # "作物被锁定"提示
HINT_FULL = "仓库满了.png"       # "仓库满了"提示

# 行为参数
MATCH_THRESHOLD = 0.8            # 模板匹配相似度阈值
HARVEST_CLICKS = 10              # 每次收获阶段狂点次数
HARVEST_CLICK_INTERVAL = 0.1     # 狂点间隔（秒）
MOVE_DURATION = 1.0              # 单次移动时长（秒）
SELL_STEP_INTERVAL = 0.8         # 卖货三步之间间隔（秒）
CYCLE_WAIT = 600                 # 一轮收完挂机等待（秒，10分钟）
STARTUP_DELAY = 3                # 启动后切窗口时间（秒）
# ===================================================

# 视角调整：TODO 回家确认拖拽方向与像素后再实现
# 当前预留接口 adjust_view()，暂不启用


def log(msg):
    """统一日志输出"""
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


def grab_screen():
    """截取当前屏幕，返回 BGR 格式 numpy 数组"""
    with mss.mss() as sct:
        shot = np.array(sct.grab(SCREEN_REGION))
    return cv2.cvtColor(shot, cv2.COLOR_BGRA2BGR)


def load_template(name):
    """加载单张模板图，不存在返回 None"""
    path = os.path.join(TEMPLATE_DIR, name)
    if not os.path.exists(path):
        return None
    return cv2.imread(path, cv2.IMREAD_COLOR)


def detect_hint(screen):
    """检测当前画面是哪种提示
    返回: 'unripe'(未熟) / 'locked'(锁定) / 'full'(仓库满) / None
    """
    hints = [
        (HINT_UNRIPE, "unripe"),
        (HINT_LOCKED, "locked"),
        (HINT_FULL, "full"),
    ]
    for tpl_name, key in hints:
        tpl = load_template(tpl_name)
        if tpl is None:
            continue
        res = cv2.matchTemplate(screen, tpl, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(res)
        if max_val >= MATCH_THRESHOLD:
            log(f"识别到提示：{key} (相似度 {max_val:.2f})")
            return key
    return None


def harvest_phase():
    """收获阶段：狂点收获按钮，监听提示。返回提示类型或 None"""
    log("进入收获阶段，狂点收获按钮")
    for i in range(HARVEST_CLICKS):
        pyautogui.click(HARVEST_BTN_POS)
        time.sleep(HARVEST_CLICK_INTERVAL)
        # 每次点击后检查是否出现提示
        hint = detect_hint(grab_screen())
        if hint:
            return hint
    return None


def move_phase():
    """移动阶段：WASD 随机方向走一段，换一片菜地"""
    direction = random.choice(['w', 'a', 's', 'd'])
    log(f"进入移动阶段，按 {direction.upper()} 走 {MOVE_DURATION}s")
    pyautogui.keyDown(direction)
    time.sleep(MOVE_DURATION)
    pyautogui.keyUp(direction)


def sell_phase():
    """卖货阶段：仓库 → 全选 → 出售，三步固定点击"""
    log("进入卖货阶段")
    steps = [
        ("仓库", WAREHOUSE_BTN_POS),
        ("全选", SELECT_ALL_BTN_POS),
        ("出售", SELL_BTN_POS),
    ]
    for name, pos in steps:
        pyautogui.click(pos)
        log(f"  点击 {name} -> {pos}")
        time.sleep(SELL_STEP_INTERVAL)


def main():
    log("=== 疯狂农场自动脚本启动 ===")
    log("鼠标甩到屏幕左上角(0,0) 强制停止")
    log(f"{STARTUP_DELAY} 秒后开始，请切回游戏窗口...")
    time.sleep(STARTUP_DELAY)

    try:
        while True:
            # 一轮：反复收获+移动，直到仓库满 → 卖货
            while True:
                hint = harvest_phase()
                if hint == "full":
                    sell_phase()
                    break  # 卖完，本轮结束
                elif hint in ("unripe", "locked"):
                    move_phase()
                    continue
                else:
                    # 没提示：可能这片收完了，移动找下一片
                    move_phase()
            # 本轮结束，挂机等 10 分钟再收
            log(f"本轮结束，挂机等待 {CYCLE_WAIT}s 后再收")
            time.sleep(CYCLE_WAIT)
    except KeyboardInterrupt:
        log("已停止")


if __name__ == "__main__":
    main()
