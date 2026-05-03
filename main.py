# -*- coding: utf-8 -*-
from __future__ import annotations

import time
import cv2
import numpy as np
import mss
import pydirectinput
import keyboard
import threading
import sys
import ctypes
import json
import os
import traceback

CONFIG_FILE = 'config.json'


def enable_dpi_awareness():
    user32 = ctypes.windll.user32
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        return
    except Exception:
        pass

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except Exception:
        pass

    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass


def load_config():
    if not os.path.exists(CONFIG_FILE):
        raise FileNotFoundError(f"未找到 {CONFIG_FILE} / Could not find {CONFIG_FILE}. 请确保配置文件存在。")
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_screen_center():
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0) // 2, user32.GetSystemMetrics(1) // 2


enable_dpi_awareness()


LANG_DICT = {
    "zh": {
        "exit_press": "\n[{}] pressed, exiting...",
        "casting": "抛竿中",
        "prep_cast": "准备抛竿...",
        "cast_done": "已抛竿，等待浮漂稳定 ({}秒)...",
        "reel_in": "收杆中",
        "bite_detect": "检测到鱼咬钩，开始收杆！",
        "wait_anim": "等待收获动画 {} 秒...",
        "start_title": "=== 暗黑4自动钓鱼脚本 ===",
        "press_stop": "按 {} 停止脚本",
        "cfg_load": "配置文件已加载；如果开启了调试窗口可以直观看到屏幕检测范围。",
        "start_in": "5秒后开始执行...",
        "err_png": "错误: 找不到 target.png",
        "stopped": "已停止",
        "running": "运行中",
        "wait_bite": "等待上钩",
        "scan_icon": "正在检测上钩图标...",
        "timeout": "超时未钓上鱼，重新抛竿..."
    },
    "en": {
        "exit_press": "\n[{}] pressed, exiting...",
        "casting": "Casting",
        "prep_cast": "Preparing to cast...",
        "cast_done": "Cast complete, waiting to settle ({}s)...",
        "reel_in": "Reeling in",
        "bite_detect": "Bite detected, reeling in!",
        "wait_anim": "Waiting {}s for catch animation...",
        "start_title": "=== Diablo IV Auto Fishing ===",
        "press_stop": "Press {} to stop",
        "cfg_load": "Config loaded; inspection window enabled if requested.",
        "start_in": "Starting in 5 seconds...",
        "err_png": "Error: Missing target.png template image",
        "stopped": "Stopped",
        "running": "Running",
        "wait_bite": "Waiting for bite",
        "scan_icon": "Scanning for bite icon...",
        "timeout": "Timed out without a bite, recasting..."
    }
}


class AutoFisher:
    def __init__(self, config=None, log_callback=None, status_callback=None):
        self.config = config or load_config()
        self.log_callback = log_callback or print
        self.status_callback = status_callback
        self.running = False
        self._stop_event = threading.Event()
        self._exit_thread = None
        self.lang = self.config.get("language", "zh")

    def _t(self, key, *args):
        text = LANG_DICT[self.lang].get(key, key)
        if args:
            return text.format(*args)
        return text

    def log(self, message):
        self.log_callback(message)

    def set_status(self, message):
        if self.status_callback is not None:
            self.status_callback(message)

    def wait_or_stop(self, seconds):
        end_time = time.time() + seconds
        while time.time() < end_time:
            if self._stop_event.wait(timeout=0.05):
                return True
        return self._stop_event.is_set()

    def stop(self):
        self._stop_event.set()
        self.running = False

    def check_exit_hotkey(self):
        exit_hotkey = self.config['hotkeys']['exit']
        keyboard.wait(exit_hotkey)
        if not self._stop_event.is_set():
            self.log(self._t("exit_press", exit_hotkey))
            self.stop()

    def cast_line(self, center_x, center_y):
        cast_offset_x = self.config['cast_button']['offset_x']
        cast_offset_y = self.config['cast_button']['offset_y']
        cast_wait_time = self.config['delays']['cast_wait_time']

        self.set_status(self._t("casting"))
        self.log(self._t("prep_cast"))
        pydirectinput.press('e')
        if self.wait_or_stop(0.5):
            return False

        target_x = center_x + cast_offset_x
        target_y = center_y + cast_offset_y
        pydirectinput.moveTo(target_x, target_y)
        if self.wait_or_stop(0.2):
            return False
        pydirectinput.click()

        self.log(self._t("cast_done", cast_wait_time))
        return not self.wait_or_stop(cast_wait_time)

    def reel_in(self):
        reel_in_key = self.config['hotkeys']['reel_in']
        catch_wait_time = self.config['delays']['catch_wait_time']

        self.set_status(self._t("reel_in"))
        self.log(self._t("bite_detect"))
        if reel_in_key in ('left', 'click'):
            pydirectinput.click()
        elif reel_in_key == 'right':
            pydirectinput.rightClick()
        else:
            pydirectinput.press(reel_in_key)

        self.log(self._t("wait_anim", catch_wait_time))
        return not self.wait_or_stop(catch_wait_time)

    def run(self):
        self.running = True
        self._stop_event.clear()

        exit_hotkey = self.config['hotkeys']['exit']
        self.log(self._t("start_title"))
        self.log(self._t("press_stop", exit_hotkey))
        self.log(self._t("cfg_load"))
        self.log(self._t("start_in"))

        template = cv2.imread('target.png', 0)
        if template is None:
            raise FileNotFoundError(self._t("err_png"))

        self._exit_thread = threading.Thread(target=self.check_exit_hotkey, daemon=True)
        self._exit_thread.start()

        if self.wait_or_stop(5):
            self.set_status(self._t("stopped"))
            return

        template_w, template_h = template.shape[::-1]
        center_x, center_y = get_screen_center()
        detection_config = self.config['detection']

        monitor = {
            'top': center_y + detection_config['region_offset_y'],
            'left': center_x + detection_config['region_offset_x'],
            'width': detection_config['region_width'],
            'height': detection_config['region_height'],
        }

        debug_mode = detection_config['show_debug_window']
        threshold = detection_config['threshold']
        self.set_status(self._t("running"))

        try:
            with mss.mss() as sct:
                while not self._stop_event.is_set():
                    if not self.cast_line(center_x, center_y):
                        break

                    fishing = True
                    self.set_status(self._t("wait_bite"))
                    self.log(self._t("scan_icon"))
                    start_fish_time = time.time()

                    while fishing and not self._stop_event.is_set():
                        if time.time() - start_fish_time > 30:
                            self.log(self._t("timeout"))
                            break

                        img_bgra = np.array(sct.grab(monitor))
                        img_gray = cv2.cvtColor(img_bgra, cv2.COLOR_BGRA2GRAY)
                        res = cv2.matchTemplate(img_gray, template, cv2.TM_CCOEFF_NORMED)
                        loc = np.where(res >= threshold)

                        detected = False
                        for pt in zip(*loc[::-1]):
                            detected = True
                            if debug_mode:
                                cv2.rectangle(img_bgra, pt, (pt[0] + template_w, pt[1] + template_h), (0, 0, 255), 2)
                            break

                        if debug_mode:
                            img_resized = cv2.resize(img_bgra, (img_bgra.shape[1] // 2, img_bgra.shape[0] // 2))
                            cv2.imshow('Debug Vision', img_resized)
                            cv2.waitKey(1)

                        if detected:
                            if not self.reel_in():
                                break
                            fishing = False

                        if self.wait_or_stop(0.05):
                            break

        except Exception as e:
            traceback.print_exc()
            self.log(f"Error / 错误: {e}")
        finally:
            cv2.destroyAllWindows()
            self.running = False
            self.set_status(self._t("stopped"))
