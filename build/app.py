import os
import sys

import webview


class Api:
    """暴露给页面 JS 的窗口控制。"""

    def __init__(self):
        self.win = None
        self.top = False

    def bind(self, win):
        self.win = win

    def minimize(self):
        if self.win:
            self.win.minimize()
        return True

    def quit(self):
        if self.win:
            self.win.destroy()
        return True

    def toggle_top(self):
        if not self.win:
            return False
        self.top = not self.top
        self.win.on_top = self.top
        return self.top


def base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def find_html():
    base = base_dir()
    candidates = [
        os.path.join(base, "热梗小窗.html"),
        os.path.join(base, "index.html"),
        os.path.join(getattr(sys, "_MEIPASS", base), "热梗小窗.html"),
        os.path.join(getattr(sys, "_MEIPASS", base), "index.html"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


FALLBACK = """<!doctype html><html><body style="margin:0;background:#05050a;color:#f4f4f8;
font-family:'Microsoft YaHei',sans-serif;display:flex;align-items:center;justify-content:center;height:100vh">
<div style="text-align:center;line-height:2">
<div style="font-size:18px;font-weight:700;letter-spacing:.1em">没找到 热梗小窗.html</div>
<div style="font-size:12px;color:#7c8194">把它放在本程序同一目录，再启动一次。</div>
</div></body></html>"""


def center_pos(w, h):
    """按主屏尺寸把窗口摆在中间偏上一点。"""
    try:
        import ctypes

        u = ctypes.windll.user32
        sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        return max(0, (sw - w) // 2), max(0, (sh - h) // 2 - 24)
    except Exception:
        return None, None


def main():
    api = Api()
    page = find_html()

    if page is None:
        window = webview.create_window(
            "热梗小窗",
            html=FALLBACK,
            width=520,
            height=240,
            background_color="#05050a",
        )
    else:
        x, y = center_pos(1000, 680)
        window = webview.create_window(
            "热梗小窗",
            page,
            width=1000,
            height=680,
            x=x,
            y=y,
            min_size=(560, 420),
            frameless=True,
            easy_drag=True,
            background_color="#05050a",
            js_api=api,
        )

    api.bind(window)
    webview.start()


if __name__ == "__main__":
    main()
