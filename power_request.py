import ctypes
import time
from ctypes import wintypes
from datetime import datetime

import pyautogui
# ==========================================
# pip install pyautogui
# ==========================================

# ==========================================

# gpresult /r /scope user [適用されているユーザー向けグループポリシーの確認]
# gpresult /r [適用されているグループポリシーの確認]
# powercfg /requests [電源管理要求の確認]
# ==========================================

# ==========================================
# 設定
# ==========================================

ENABLE_DISPLAY_WAKE_LOCK = True
ENABLE_SYSTEM_WAKE_LOCK = True

ENABLE_MOUSE_INPUT = True
ENABLE_KEYBOARD_INPUT = True

IDLE_THRESHOLD = 50
MONITOR_INTERVAL = 0.2

INPUT_KEY = "f15"
MOUSE_MOVE_PIXELS = 1

pyautogui.FAILSAFE = True


# ==========================================
# Windows API
# ==========================================

kernel32 = ctypes.WinDLL(
    "kernel32", use_last_error=True
)

user32 = ctypes.WinDLL(
    "user32", use_last_error=True
)

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002

kernel32.SetThreadExecutionState.argtypes = [
    wintypes.DWORD
]
kernel32.SetThreadExecutionState.restype = (
    wintypes.DWORD
)

kernel32.GetTickCount.restype = wintypes.DWORD


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD),
    ]


user32.GetLastInputInfo.argtypes = [
    ctypes.POINTER(LASTINPUTINFO)
]
user32.GetLastInputInfo.restype = wintypes.BOOL


# ==========================================
# 電源管理要求
# ==========================================

def enable_wake_lock():
    flags = ES_CONTINUOUS

    if ENABLE_DISPLAY_WAKE_LOCK:
        flags |= ES_DISPLAY_REQUIRED

    if ENABLE_SYSTEM_WAKE_LOCK:
        flags |= ES_SYSTEM_REQUIRED

    if not kernel32.SetThreadExecutionState(flags):
        raise ctypes.WinError()

    print("[Wake Lock] 有効化")


def disable_wake_lock():
    kernel32.SetThreadExecutionState(
        ES_CONTINUOUS
    )

    print("[Wake Lock] 解除")


# ==========================================
# 無操作時間の取得
# ==========================================

def get_idle_seconds():
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)

    if not user32.GetLastInputInfo(
        ctypes.byref(info)
    ):
        raise ctypes.WinError()

    current_tick = kernel32.GetTickCount()

    elapsed = (
        current_tick - info.dwTime
    ) & 0xFFFFFFFF

    return elapsed / 1000.0


# ==========================================
# 擬似マウス入力
# ==========================================

def simulate_mouse_input():
    x, y = pyautogui.position()

    pyautogui.moveRel(
        MOUSE_MOVE_PIXELS, 0
    )

    pyautogui.moveTo(x, y)

    print("[Mouse] 擬似マウス移動")


# ==========================================
# 擬似キーボード入力
# ==========================================

def simulate_keyboard_input():
    pyautogui.press(INPUT_KEY)

    print(f"[Keyboard] {INPUT_KEY} 入力")


# ==========================================
# 擬似入力の実行
# ==========================================

def simulate_input():
    before = get_idle_seconds()

    now = datetime.now().strftime("%H:%M:%S")

    print(f"\n\n[{now}] 擬似入力テスト")

    if ENABLE_MOUSE_INPUT:
        simulate_mouse_input()

    if ENABLE_KEYBOARD_INPUT:
        simulate_keyboard_input()

    time.sleep(0.2)

    after = get_idle_seconds()

    print(f"入力前: {before:.2f} 秒")
    print(f"入力後: {after:.2f} 秒")

    if after < before:
        print("判定: 無操作時間が減少しました")
    else:
        print("判定: 無操作時間に変化なし")


# ==========================================
# メイン処理
# ==========================================

def main():
    print("=" * 50)
    print("Windows Wake Lock Monitor")
    print("=" * 50)

    print(
        f"Display Wake Lock : "
        f"{ENABLE_DISPLAY_WAKE_LOCK}"
    )
    print(
        f"System Wake Lock  : "
        f"{ENABLE_SYSTEM_WAKE_LOCK}"
    )
    print(
        f"Mouse Input       : "
        f"{ENABLE_MOUSE_INPUT}"
    )
    print(
        f"Keyboard Input    : "
        f"{ENABLE_KEYBOARD_INPUT}"
    )

    print(f"Idle Threshold    : {IDLE_THRESHOLD}s")
    print("終了: Ctrl + C")
    print("=" * 50)

    input_executed = False

    try:
        enable_wake_lock()

        while True:
            idle = get_idle_seconds()

            print(
                f"\r無操作時間: {idle:8.2f} 秒",
                end="",
                flush=True,
            )

            if idle >= IDLE_THRESHOLD:
                if (
                    not input_executed
                    and (
                        ENABLE_MOUSE_INPUT
                        or ENABLE_KEYBOARD_INPUT
                    )
                ):
                    input_executed = True
                    simulate_input()
            else:
                input_executed = False

            time.sleep(MONITOR_INTERVAL)

    except KeyboardInterrupt:
        print("\n終了処理を開始します。")

    except pyautogui.FailSafeException:
        print("\n緊急停止しました。")

    finally:
        disable_wake_lock()
        print("プログラム終了")


if __name__ == "__main__":
    main()