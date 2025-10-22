
# BKC AutoClicer - speed_autoclicker_clone.py
# Modified: name changed to "BKC AutoClicer", owner text added "Hamdi Bükcü" on GUI.
# Same functionality as previous clone.

import threading
import time
import random
import sys
import math
import PySimpleGUI as sg
from pynput.mouse import Controller as MouseController, Button
from pynput import keyboard
from pathlib import Path
mouse = MouseController()

state = {
    "running": False,
    "mode": "toggle",
    "hotkey": "f6",
    "button": "left",
    "rate": 10.0,
    "randomize": False,
    "random_min_pct": 90,
    "random_max_pct": 110,
    "duty_cycle": 1.0,
    "unlimited": False,
    "stop_thread": False
}

def button_from_name(name):
    if name == "left":
        return Button.left
    if name == "right":
        return Button.right
    return Button.middle

def clicker_loop():
    while not state["stop_thread"]:
        if not state["running"]:
            time.sleep(0.01)
            continue
        if state["unlimited"]:
            base_interval = 0.0005
        else:
            rate = max(0.0001, float(state["rate"]))
            base_interval = 1.0 / rate
        if state["randomize"] and not state["unlimited"]:
            pct = random.uniform(state["random_min_pct"]/100.0, state["random_max_pct"]/100.0)
            interval = base_interval * pct
        else:
            interval = base_interval
        dc = max(0.0, min(1.0, float(state["duty_cycle"])))
        if dc <= 0:
            time.sleep(0.01)
            continue
        active_time = interval * dc if not state["unlimited"] else 0.01 * dc
        inactive_time = interval * (1 - dc) if not state["unlimited"] else 0.01 * (1 - dc)
        mouse_button = button_from_name(state["button"])
        if not state["unlimited"]:
            try:
                mouse.click(mouse_button)
            except Exception:
                pass
            time.sleep(active_time if active_time>0 else 0)
            if inactive_time > 0:
                time.sleep(inactive_time)
        else:
            burst_end = time.time() + 0.02 * dc
            while time.time() < burst_end and state["running"]:
                try:
                    mouse.click(mouse_button)
                except Exception:
                    pass
            time.sleep(0.002)

def on_press(key):
    try:
        if hasattr(key, "char") and key.char is not None:
            pressed = key.char.lower()
        else:
            pressed = key.name.lower() if hasattr(key, "name") else ""
    except Exception:
        pressed = ""
    hk = state["hotkey"].lower()
    if (pressed == hk) or (str(key).lower().endswith(hk)):
        if state["mode"] == "toggle":
            state["running"] = not state["running"]
        elif state["mode"] == "hold":
            state["running"] = True

def on_release(key):
    try:
        pressed = key.char.lower() if hasattr(key, "char") and key.char else key.name.lower() if hasattr(key, "name") else ""
    except Exception:
        pressed = ""
    hk = state["hotkey"].lower()
    if state["mode"] == "hold":
        if (pressed == hk) or (str(key).lower().endswith(hk)):
            state["running"] = False

def start_keyboard_listener():
    def _run():
        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            listener.join()
    th = threading.Thread(target=_run, daemon=True)
    th.start()
    return th

click_thread = threading.Thread(target=clicker_loop, daemon=True)
click_thread.start()
key_thread = start_keyboard_listener()

sg.theme("DarkBlue3")
layout = [
    [sg.Text("BKC AutoClicer", font=("Any", 16, "bold")), sg.Text("", key="-STATUS-", size=(30,1))],
    [sg.Text("Activation hotkey (single key, e.g. f6):"), sg.Input(default_text=state["hotkey"], key="-HOTKEY-", size=(10,1)),
     sg.Combo(["toggle","hold"], default_value=state["mode"], key="-MODE-", readonly=True)],
    [sg.Text("Mouse button:"), sg.Combo(["left","right","middle"], default_value=state["button"], key="-BUTTON-", readonly=True)],
    [sg.Text("Clicks per second (CPS):"), sg.Input(default_text=str(state["rate"]), key="-RATE-", size=(8,1)), 
     sg.Checkbox("Unlimited (max)", key="-UNLIM-"), sg.Text(" (Python speed limited)")],
    [sg.Checkbox("Randomize rate", key="-RND-"), sg.Text("min%:"), sg.Input("90", key="-RMIN-", size=(5,1)),
     sg.Text("max%:"), sg.Input("110", key="-RMAX-", size=(5,1))],
    [sg.Text("Duty cycle (0.0 - 1.0):"), sg.Input(default_text=str(state["duty_cycle"]), key="-DC-", size=(6,1))],
    [sg.Button("Start", key="-START-"), sg.Button("Stop", key="-STOP-"), sg.Button("Exit")],
    [sg.Text("Notes:"), sg.Multiline("Press the activation hotkey (e.g. F6) to toggle/start clicking.\nHold mode: click while key held down.\nUnlimited may be CPU intensive and may not reach original program speeds.", size=(70,4), disabled=True)],
    [sg.Text("Hamdi Bükcü", size=(20,1), justification="left")]
]

window = sg.Window("BKC AutoClicer", layout, finalize=True)

try:
    while True:
        event, values = window.read(timeout=100)
        if event == sg.WIN_CLOSED or event == "Exit":
            break
        if event == "-START-":
            state["hotkey"] = values["-HOTKEY-"].lower()
            state["mode"] = values["-MODE-"]
            state["button"] = values["-BUTTON-"]
            try:
                state["rate"] = float(values["-RATE-"])
            except Exception:
                state["rate"] = 10.0
            state["unlimited"] = values["-UNLIM-"]
            state["randomize"] = values["-RND-"]
            try:
                state["random_min_pct"] = float(values["-RMIN-"])
                state["random_max_pct"] = float(values["-RMAX-"])
            except Exception:
                state["random_min_pct"] = 90.0
                state["random_max_pct"] = 110.0
            try:
                state["duty_cycle"] = float(values["-DC-"])
            except Exception:
                state["duty_cycle"] = 1.0
            state["running"] = True
            window["-STATUS-"].update("Running (manual start)")
        if event == "-STOP-":
            state["running"] = False
            window["-STATUS-"].update("Stopped")
        if state["running"]:
            window["-STATUS-"].update("Running")
        else:
            window["-STATUS-"].update("Stopped")
except Exception as e:
    sg.popup_error("Error:", str(e))
finally:
    state["stop_thread"] = True
    time.sleep(0.2)
    window.close()
    sys.exit(0)
