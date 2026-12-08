import os
import sys

import webview


MUTEX_NAME = "rengeng_xiaochuang_single_instance"
WINDOW_TITLE = "热梗小窗"


def acquire_lock():
    """单实例锁：已经有一个在跑，就把它的窗口叫到前面，然后自己退出。

    多开会让几个进程抢同一个 WebView2 用户数据目录，最容易表现成窗口
    卡住不动、Windows 报「停止与 Windows 交互」。
    """
    if sys.platform != "win32":
        return True
    try:
        import ctypes
        from ctypes import wintypes

        k32 = ctypes.windll.kernel32
        k32.CreateMutexW.restype = wintypes.HANDLE
        k32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        k32.GetLastError.restype = wintypes.DWORD

        handle = k32.CreateMutexW(None, True, MUTEX_NAME)
        if k32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
            u32 = ctypes.windll.user32
            hwnd = u32.FindWindowW(None, WINDOW_TITLE)
            if hwnd:
                u32.ShowWindow(hwnd, 9)          # SW_RESTORE
                u32.SetForegroundWindow(hwnd)
            return False
        return True
    except Exception:
        return True


def storage_dir():
    """给 WebView2 一个固定且独立的用户数据目录，避免和其他程序打架。"""
    try:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        path = os.path.join(base, "RegengXiaochuang", "WebView2")
        os.makedirs(path, exist_ok=True)
        return path
    except Exception:
        return None


def write_clipboard(text):
    """直接用 Win32 写剪贴板，绕开 WebView 里的权限限制。"""
    try:
        import ctypes
        from ctypes import wintypes

        CF_UNICODETEXT = 13
        GMEM_MOVEABLE = 0x0002
        k32 = ctypes.windll.kernel32
        u32 = ctypes.windll.user32

        # 64 位下必须声明类型，否则句柄会被截断成 32 位
        k32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
        k32.GlobalAlloc.restype = wintypes.HGLOBAL
        k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
        k32.GlobalLock.restype = ctypes.c_void_p
        k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
        k32.GlobalUnlock.restype = wintypes.BOOL
        u32.OpenClipboard.argtypes = [wintypes.HWND]
        u32.OpenClipboard.restype = wintypes.BOOL
        u32.EmptyClipboard.restype = wintypes.BOOL
        u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
        u32.SetClipboardData.restype = wintypes.HANDLE
        u32.CloseClipboard.restype = wintypes.BOOL

        if not u32.OpenClipboard(None):
            return False
        try:
            u32.EmptyClipboard()
            raw = text.encode("utf-16-le")
            size = len(raw) + 2
            handle = k32.GlobalAlloc(GMEM_MOVEABLE, size)
            if not handle:
                return False
            ptr = k32.GlobalLock(handle)
            if not ptr:
                return False
            ctypes.memmove(ptr, raw, len(raw))
            k32.GlobalUnlock(handle)
            if not u32.SetClipboardData(CF_UNICODETEXT, handle):
                return False
            return True
        finally:
            u32.CloseClipboard()
    except Exception:
        return False


def read_clipboard():
    """自测用：读回剪贴板文本。"""
    try:
        import ctypes
        from ctypes import wintypes

        CF_UNICODETEXT = 13
        u32 = ctypes.windll.user32
        k32 = ctypes.windll.kernel32
        u32.OpenClipboard.argtypes = [wintypes.HWND]
        u32.OpenClipboard.restype = wintypes.BOOL
        u32.GetClipboardData.argtypes = [wintypes.UINT]
        u32.GetClipboardData.restype = wintypes.HANDLE
        k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
        k32.GlobalLock.restype = ctypes.c_void_p
        k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]

        if not u32.OpenClipboard(None):
            return ""
        try:
            handle = u32.GetClipboardData(CF_UNICODETEXT)
            if not handle:
                return ""
            ptr = k32.GlobalLock(handle)
            if not ptr:
                return ""
            value = ctypes.c_wchar_p(ptr).value or ""
            k32.GlobalUnlock(handle)
            return value
        finally:
            u32.CloseClipboard()
    except Exception:
        return ""


class Api:
    """暴露给页面 JS 的窗口控制。"""

    def __init__(self):
        # 注意：不能把 webview Window 对象挂在对外暴露的 api 上。
        # pywebview 会遍历 api 的非下划线属性做 JS 暴露，一旦进到
        # WinForms 原生控件代理，pythonnet 反射会无限递归导致卡死。
        self._win = None
        self.top = False

    def bind(self, win):
        self._win = win

    def minimize(self):
        if self._win:
            self._win.minimize()
        return True

    def quit(self):
        # 直接结束进程：走 win.destroy() 时若 WebView 正在渲染，UI 线程会
        # 僵在消息循环里，表现为点了关闭窗口还在、之后再点就整体卡死。
        try:
            if self._win:
                self._win.destroy()
        except Exception:
            pass
        os._exit(0)

    def toggle_top(self):
        if not self._win:
            return False
        self.top = not self.top
        self._win.on_top = self.top
        return self.top

    def copy(self, text):
        return write_clipboard(str(text or ""))

    def resize(self, w, h):
        if not self._win:
            return False
        try:
            self._win.resize(max(520, int(w)), max(400, int(h)))
            return True
        except Exception:
            return False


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


FALLBACK = """<!doctype html><html><body style="margin:0;background:#f7f7f5;color:#111214;
font-family:'Microsoft YaHei',sans-serif;display:flex;align-items:center;justify-content:center;height:100vh">
<div style="text-align:center;line-height:2">
<div style="font-size:16px;font-weight:600;letter-spacing:.06em">没找到 热梗小窗.html</div>
<div style="font-size:12px;color:#6b7280">把它放在本程序同一目录，再启动一次。</div>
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
    if not acquire_lock():
        return

    # 高分屏下按物理像素渲染，窗口与文字不会发虚
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    api = Api()
    page = find_html()

    if page is None:
        window = webview.create_window(
            "热梗小窗",
            html=FALLBACK,
            width=520,
            height=240,
            background_color="#f7f7f5",
        )
    else:
        x, y = center_pos(980, 620)
        window = webview.create_window(
            "热梗小窗",
            page,
            width=980,
            height=620,
            x=x,
            y=y,
            min_size=(520, 400),
            frameless=True,
            easy_drag=True,
            background_color="#f7f7f5",
            js_api=api,
        )

    api.bind(window)
    start_kwargs = {"private_mode": False}
    store = storage_dir()
    if store:
        start_kwargs["storage_path"] = store
    try:
        webview.start(**start_kwargs)
    except TypeError:
        # 老版本 pywebview 不认 storage_path
        webview.start(private_mode=False)


if __name__ == "__main__":
    main()
