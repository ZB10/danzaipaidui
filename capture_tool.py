"""模板截图工具 - 用于准备识别用的小图

用法：
    python capture_tool.py 成熟菜        # 保存为 templates/成熟菜.png
    python capture_tool.py 卖菜按钮      # 保存为 templates/卖菜按钮.png

操作：
    1. 启动后会先截一张当前全屏图
    2. 弹出窗口，用鼠标拖拽框选你要识别的区域
    3. 按回车确认保存，按 ESC 取消
"""
import sys
import os
import cv2
import numpy as np
import mss

TEMPLATE_DIR = "templates"
SCREEN_REGION = {"top": 0, "left": 0, "width": 1920, "height": 1080}


def capture_and_crop(save_name: str):
    if not save_name.endswith(".png"):
        save_name += ".png"

    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    save_path = os.path.join(TEMPLATE_DIR, save_name)

    # 截全屏
    with mss.mss() as sct:
        shot = np.array(sct.grab(SCREEN_REGION))
    shot = cv2.cvtColor(shot, cv2.COLOR_BGRA2BGR)

    # 交互式框选区域
    roi = cv2.selectROI("拖拽框选区域（回车确认 / ESC取消）", shot, showCrosshair=True)
    if roi == (0, 0, 0, 0):
        print("已取消")
        return

    x, y, w, h = roi
    template = shot[y:y + h, x:x + w]
    cv2.imwrite(save_path, template)
    print(f"已保存模板：{save_path}  尺寸 {w}x{h}")
    cv2.destroyAllWindows()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：python capture_tool.py <模板名>")
        print("例如：python capture_tool.py 成熟菜")
        sys.exit(1)
    capture_and_crop(sys.argv[1])
