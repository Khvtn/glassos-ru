#!/usr/bin/env python3
"""Android TV UI smoke test. Run only on a disposable emulator with both APKs installed."""
import pathlib
import re
import subprocess
import time
import xml.etree.ElementTree as ET

RU = "io.github.khvtn.glassosru"
MAIN = RU + "/io.github.abhishekkaisar.glassos.MainActivity"
UPSTREAM = "io.github.abhishekkaisar.glassos"
OUT = pathlib.Path("smoke-results")
OUT.mkdir(exist_ok=True)


def adb(*args, binary=False):
    return subprocess.check_output(["adb", *args], text=not binary, timeout=40)


def key(code):
    adb("shell", "input", "keyevent", str(code))
    time.sleep(0.5)


def nodes():
    adb("shell", "uiautomator", "dump", "/sdcard/glassos-smoke.xml")
    return list(ET.fromstring(adb("shell", "cat", "/sdcard/glassos-smoke.xml")).iter("node"))


def find(label, scroll=False):
    for attempt in range(24 if scroll else 5):
        for node in nodes():
            if label not in (node.get("text"), node.get("content-desc")):
                continue
            coords = list(map(int, re.findall(r"\d+", node.get("bounds", ""))))
            if len(coords) == 4 and coords[2] > coords[0] and coords[3] > coords[1]:
                return coords
        if scroll:
            key(20)
        else:
            time.sleep(0.5)
    raise AssertionError("UI control not found: " + label)


def click(label, scroll=False):
    x1, y1, x2, y2 = find(label, scroll)
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))
    time.sleep(0.6)


def shot(name):
    time.sleep(0.5)
    (OUT / (name + ".png")).write_bytes(adb("exec-out", "screencap", "-p", binary=True))


def prefs():
    return ET.fromstring(adb("shell", "run-as", RU, "cat", "shared_prefs/glass.xml"))


def archived():
    value = prefs().find("./string[@name='hidden']")
    return set((value.text or "").split(",")) if value is not None else set()


def open_archive():
    adb("shell", "am", "start", "-n", MAIN, "--ez", RU + ".OPEN_ARCHIVE", "true")
    time.sleep(1)
    find("Архив")


try:
    adb("shell", "pm", "grant", RU, "android.permission.READ_EXTERNAL_STORAGE")
    adb("shell", "am", "start", "-n", MAIN)
    time.sleep(2)
    shot("01-welcome-ru")
    click("Начать")
    find("Как вас зовут?")
    for letter in ("С", "а", "ш", "а"):
        click(letter)
    click("ABC")
    click("x")
    click("АБВ")
    click("ё")
    shot("02-russian-keyboard")
    click("Далее")
    profile = prefs().find("./string[@name='name']")
    assert profile is not None and profile.text == "Сашаxё", "Cyrillic and Latin input was not saved"
    click("Далее")
    click("Пропустить")
    click("Далее")
    click("Открыть")
    time.sleep(1)
    shot("03-home-before-archive")

    # Open the folder from its actual home tile, using the remote to reach the drawer.
    key(20)
    click("Архив", scroll=True)
    click("Добавить")
    click("GlassOS", scroll=True)
    click("Готово")
    assert UPSTREAM in archived(), "The archive selection was not saved"
    assert adb("shell", "pm", "path", UPSTREAM).startswith("package:"), "Archiving uninstalled the app"
    shot("04-archive")

    # The folder contents must survive process death.
    adb("shell", "am", "force-stop", RU)
    open_archive()
    assert UPSTREAM in archived(), "The archive was lost after restart"
    click("GlassOS")
    time.sleep(2)
    foreground = adb("shell", "dumpsys", "activity", "activities")
    assert re.search(r"mResumedActivity:.*" + re.escape(UPSTREAM) + r"/", foreground), "An archived app did not launch"
    shot("05-archived-app-running")

    open_archive()
    key(82)
    click("Вернуть на главный экран")
    assert UPSTREAM not in archived(), "Restoring did not remove the archive flag"
    assert adb("shell", "pm", "path", UPSTREAM).startswith("package:"), "Restoring affected the installed package"
    click("Закрыть")
    key(82)
    click("GlassOS")
    find("Настройки")
    click("Папка архива", scroll=True)
    visible = prefs().find("./boolean[@name='showArchive']")
    assert visible is not None and visible.get("value") == "false", "Folder visibility was not saved"
    click("Архив", scroll=True)
    find("Добавить")
    shot("06-hidden-folder-accessible-in-settings")
    print("PASS: Russian keyboard, archive selection, persistence, launch, restore, hidden folder access")
except Exception:
    shot("failure")
    (OUT / "ui.xml").write_text(adb("shell", "cat", "/sdcard/glassos-smoke.xml"))
    (OUT / "logcat.txt").write_text(adb("logcat", "-d", "-t", "500"))
    raise
