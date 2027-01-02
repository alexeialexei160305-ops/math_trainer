# -*- coding: utf-8 -*-
"""
Волшебное зеркало — Математический тренажёр (новогодняя версия v10.3)
Объёмные кнопки с тенью: RoundBox с ОДНОКРАТНЫМ добавлением Color в канву
(в v4-v7 цвет добавлялся дважды и помечался компилятором как GI_IGNORE —
потом фигуры рисовались белым цветом по умолчанию).
Восстановлен set_eos_callback (после ответа задача меняется сама).
"""
import os

os.environ["KIVY_VIDEO"] = "ffpyplayer"
os.environ["KIVY_NO_ARGS"] = "1"

import sys
import math
import traceback
import random
from datetime import datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
VERSION_TAG = "v10.3"

_LOG_DIRS = [APP_DIR]


def _init_log_dirs():
    try:
        from jnius import autoclass
        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        ext = activity.getExternalFilesDir(None)
        if ext is not None:
            _LOG_DIRS.append(ext.getAbsolutePath())
    except Exception:
        pass


_init_log_dirs()


def log(msg):
    line = "[%s] %s" % (datetime.now().strftime("%H:%M:%S"), msg)
    try:
        print(line, flush=True)
    except Exception:
        pass
    for d in _LOG_DIRS:
        try:
            with open(os.path.join(d, "log.txt"), "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass
    return line


log("=== СТАРТ main.py: Новогодняя версия %s ===" % VERSION_TAG)
try:
    log("Python: %s | APP_DIR: %s" % (sys.version.split()[0], APP_DIR))
    log("Папки лога: " + ", ".join(_LOG_DIRS))
except Exception:
    pass


def _thread_crash(args):
    try:
        log("=== ОШИБКА В ПОТОКЕ ===\n" + "".join(
            traceback.format_exception(args.exc_type, args.exc_value,
                                       args.exc_traceback)))
    except Exception:
        pass


try:
    import threading
    threading.excepthook = _thread_crash
except Exception:
    pass


def _global_crash(t, v, tb):
    try:
        log("=== PYTHON CRASH ===\n" +
            "".join(traceback.format_exception(t, v, tb)))
    except Exception:
        pass


try:
    sys.excepthook = _global_crash
except Exception:
    pass

log("-> импорт: kivy.app")
from kivy.app import App
log("-> импорт: kivy.clock / metrics / utils")
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import platform
log("-> импорт: kivy.core.window")
from kivy.core.window import Window
log("-> импорт: kivy.uix.*")
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
log("-> импорт: kivy.graphics")
from kivy.graphics import (
    Color, Ellipse, Rectangle, Line, StencilPush, StencilUse, StencilPop,
)
log("ОК все импорты прошли")


def _clock_safe():
    try:
        _orig_once = Clock.schedule_once
        _orig_int = Clock.schedule_interval

        def _wrap(cb):
            if cb is None:
                return cb

            def wrapped(*a, **k):
                try:
                    return cb(*a, **k)
                except Exception:
                    log("=== ОШИБКА В КОЛЛБЭКЕ (продолжаем работу) ===\n" +
                        traceback.format_exc())
            return wrapped

        try:
            Clock.schedule_once = (
                lambda cb, t=0, *args, **kw:
                    _orig_once(_wrap(cb), t, *args, **kw))
            Clock.schedule_interval = (
                lambda cb, t, *args, **kw:
                    _orig_int(_wrap(cb), t, *args, **kw))
            log("ОК защита Clock установлена")
        except Exception:
            log("Обёртка Clock не поддерживается (не страшно):\n" +
                traceback.format_exc())
    except Exception:
        pass


_clock_safe()


def _swallow(fn):
    def safe(*a, **k):
        try:
            return fn(*a, **k)
        except Exception:
            log("=== ОШИБКА В ОБРАБОТЧИКЕ (продолжаем работу) ===\n" +
                traceback.format_exc())
    return safe


def _is_real_file(path, min_size=4096):
    try:
        return bool(path) and os.path.exists(path) and \
            os.path.getsize(path) > min_size
    except OSError:
        return False


def find_video(correct):
    base = os.path.join(APP_DIR, "assets", "videos")
    names = ("correct", "verno", "right") if correct else \
            ("wrong", "neverno", "incorrect")
    for d in (base, APP_DIR, os.path.join(APP_DIR, "assets")):
        for n in names:
            for ext in (".mp4", ".avi", ".mov", ".mkv", ".webm"):
                p = os.path.join(d, n + ext)
                if _is_real_file(p):
                    return p
    return None


def make_task(max_value):
    if random.random() < 0.5:
        a = random.randint(1, max_value - 1)
        b = random.randint(1, max_value - a)
        return a, b, "+", a + b
    a = random.randint(2, max_value)
    b = random.randint(1, a - 1)
    return a, b, "-", a - b


class SnowField(Widget):
    def __init__(self, **kw):
        super(SnowField, self).__init__(**kw)
        self._flakes = []
        self._tick_ev = None
        self.bind(size=self._rebuild)

    def _rebuild(self, *args):
        self.canvas.clear()
        self._flakes = []
        w = max(self.width, 1)
        h = max(self.height, 1)
        with self.canvas:
            for i in range(70):
                r = random.uniform(1.5, 5.5)
                f = {
                    "x": random.uniform(0, w),
                    "y": random.uniform(0, h),
                    "r": r,
                    "speed": random.uniform(18, 55) * dp(1),
                    "drift": random.uniform(-12, 12),
                }
                f["obj"] = Ellipse(pos=(f["x"], f["y"]), size=(r * 2, r * 2))
                self._flakes.append(f)
        self.start()

    def start(self):
        if self._tick_ev is None:
            self._tick_ev = Clock.schedule_interval(self._tick, 1 / 30.0)

    def _tick(self, dt):
        w = max(self.width, 1)
        h = max(self.height, 1)
        for f in self._flakes:
            f["y"] -= f["speed"] * dt
            f["x"] += f["drift"] * dt
            if f["y"] < -10:
                f["y"] = h + 10
                f["x"] = random.uniform(0, w)
            f["obj"].pos = (f["x"], f["y"])


class RoundBox:
    """Скруглённый прямоугольник из примитивов.

    ВАЖНО: Color создаётся ВНУТРИ with-блока и добавляется в канву
    ровно ОДИН раз. В v4-v7 он добавлялся дважды (авто + group.add),
    компилятор помечал его GI_IGNORE и цвет никогда не применялся —
    кнопки рисовались белым цветом по умолчанию.
    """

    def __init__(self, group, rgba):
        with group:
            self.color = Color(rgba[0], rgba[1], rgba[2], rgba[3])
            self.h_rect = Rectangle()
            self.v_rect = Rectangle()
            self.e_bl = Ellipse()
            self.e_br = Ellipse()
            self.e_tl = Ellipse()
            self.e_tr = Ellipse()
        self.parts = (self.h_rect, self.v_rect,
                      self.e_bl, self.e_br, self.e_tl, self.e_tr)

    def set_rgba(self, r, g, b, a):
        # мутация свойства Color — как у мигающих лампочек/звезды
        self.color.rgba = (r, g, b, a)

    def set_geom(self, x, y, w, h, rad):
        if w <= 0 or h <= 0:
            for p in self.parts:
                p.size = (0, 0)
            return
        rad = min(rad, w / 2.0, h / 2.0)
        self.h_rect.pos = (x, y + rad)
        self.h_rect.size = (w, h - 2 * rad)
        self.v_rect.pos = (x + rad, y)
        self.v_rect.size = (w - 2 * rad, h)
        for e, (ex, ey) in zip(
                (self.e_bl, self.e_br, self.e_tl, self.e_tr),
                ((x, y), (x + w - 2 * rad, y),
                 (x, y + h - 2 * rad), (x + w - 2 * rad, y + h - 2 * rad))):
            e.pos = (ex, ey)
            e.size = (2 * rad, 2 * rad)


def _scale(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, c[3])


def _lighten(c, k):
    """Осветлить цвет к белому на долю k (0..1), альфа без изменений.
    Мутация через set_rgba — безопасно против GI_IGNORE."""
    return (c[0] + (1.0 - c[0]) * k,
            c[1] + (1.0 - c[1]) * k,
            c[2] + (1.0 - c[2]) * k,
            c[3])


class FancyButton(Widget):
    """Объёмная кнопка: скруглённый корпус + мягкая тень + блик.

    Цвет задаётся ТОЛЬКО через Color, добавленный в канву один раз.
    Нажатие: корпус темнеет, тень прижимается, блик гаснет.
    """

    def __init__(self, text="", font_size=24,
                 bg=(0.16, 0.28, 0.55, 1),
                 text_color=(1, 1, 1, 1), cb=None, **kw):
        super(FancyButton, self).__init__(**kw)
        self.bg = tuple(bg)
        self.cb = cb
        self._text = text
        self._font_size = font_size
        self._pressed = False
        self._touch = None
        self._core_tex = None
        self._core_rect = None
        self._core_col = None
        self._label_logged = False

        # Надпись-запаска: обычный Label без text_size (как у заголовка),
        # позиция — по центру кнопки. Основной механизм надписи — CoreLabel
        # (рендер текста прямо в текстуру) — включается после первого кадра.
        self.label = Label(text=text, font_size=font_size,
                           color=text_color, size_hint=(None, None))
        self.label.bind(texture_size=_swallow(self._on_texture_size))
        self.add_widget(self.label)

        with self.canvas.before:
            self.shadow = RoundBox(self.canvas.before,
                                   _scale(self.bg, 0.25))
        with self.canvas:
            self.body = RoundBox(self.canvas, self.bg)
        self.bind(size=self._layout, pos=self._layout)
        Clock.schedule_once(_swallow(self._render_core_text), 0)

    def _on_texture_size(self, *a):
        ts = self.label.texture_size
        if not self._label_logged:
            self._label_logged = True
            log("КНОПКА '%s': Label ts=%s texture=%s" % (
                self._text, list(ts),
                "да" if self.label.texture is not None else "НЕТ"))
        if ts[0] <= 0 or ts[1] <= 0:
            return
        self.label.size = ts
        self._layout()

    def _render_core_text(self, *a):
        """Рендерим надпись напрямую в текстуру (CoreLabel) и рисуем
        Rectangle(texture=...) в канве кнопки. Тот же низкоуровневый механизм,
        что и у лампочек/звезды — без Label-Widget и его layout-правил."""
        if self._core_tex is not None or not self._text:
            return
        try:
            from kivy.core.text import Label as CoreLabel
            cl = CoreLabel(text=self._text, font_size=self._font_size)
            cl.refresh()
            tex = cl.texture
            ts = tuple(tex.size) if tex is not None else (0, 0)
            log("КНОПКА '%s': CoreLabel ts=%s texture=%s" % (
                self._text, ts, "да" if tex else "НЕТ"))
            if tex is None or ts[0] <= 0 or ts[1] <= 0:
                # текст не отрендерился — оставляем Label как запаску
                return
            self._core_tex = tex
            # оба добавляются в канву ровно один раз:
            self._core_col = Color(1, 1, 1, 1)
            self._core_rect = Rectangle(texture=tex)
            self.canvas.add(self._core_col)
            self.canvas.add(self._core_rect)
            self.remove_widget(self.label)
            self._layout()
        except Exception:
            log("CoreLabel не удался на кнопке '%s':\n%s" % (
                self._text, traceback.format_exc()))

    def _layout(self, *a):
        try:
            x, y, w, h = self.x, self.y, self.width, self.height
            if w <= 0 or h <= 0:
                return
            rad = min(dp(16), h / 2.0)
            if self._pressed:
                drop = dp(2)
            else:
                drop = dp(5)
            self.shadow.set_geom(x, y - drop, w, h, rad)
            self.shadow.set_rgba(*_scale(self.bg, 0.25))
            self.body.set_geom(x, y + drop * 0.4, w, h, rad)
            if self._pressed:
                self.body.set_rgba(*_scale(_lighten(self.bg, 0.28), 0.78))
            else:
                self.body.set_rgba(*_lighten(self.bg, 0.28))
            if self._core_rect is not None and self._core_tex is not None:
                tw, th = self._core_tex.size
                self._core_rect.pos = (x + (w - tw) / 2.0,
                                       y + (h - th) / 2.0)
            if self.label.parent is not None:
                self.label.pos = (x + (w - self.label.width) / 2.0,
                                  y + (h - self.label.height) / 2.0)
        except Exception:
            log("ошибка _layout кнопки:\n" + traceback.format_exc())

    def set_bg(self, rgba):
        self.bg = tuple(rgba)
        self._layout()

    def on_touch_down(self, touch):
        if self._touch is not None:
            return False
        if self.collide_point(*touch.pos):
            self._touch = touch
            touch.grab(self)
            self._pressed = True
            self._layout()
            return True
        return False

    def on_touch_move(self, touch):
        if self._touch is not touch:
            return False
        inside = self.collide_point(*touch.pos)
        if inside != self._pressed:
            self._pressed = inside
            self._layout()
        return True

    def on_touch_up(self, touch):
        if self._touch is not touch:
            return False
        touch.ungrab(self)
        self._touch = None
        was_pressed = self._pressed
        self._pressed = False
        self._layout()
        if was_pressed:
            if self.cb:
                Clock.schedule_once(_swallow(
                    lambda dt: self.cb(self)), 0)
        return True


class RoundMirror(Widget):
    BULB_COLORS = [
        (1.0, 0.35, 0.30),
        (1.0, 0.85, 0.30),
        (0.35, 0.85, 0.45),
        (0.45, 0.70, 1.00),
    ]

    def __init__(self, **kw):
        super(RoundMirror, self).__init__(**kw)
        self.video = None
        self._eos_cb = None
        self._t = 0.0
        self._r = 0.0
        self._bulbs = []
        self._bulb_specs = []
        n = 16
        for i in range(n):
            ang = 2.0 * math.pi * i / n
            self._bulb_specs.append((
                self.BULB_COLORS[i % len(self.BULB_COLORS)],
                ang,
                random.uniform(0, 6.28),
            ))
        with self.canvas.before:
            StencilPush()
            self._mask = Ellipse()
            StencilUse()
            self._glow_color = Color(0.08, 0.14, 0.30, 1)
            self._glow = Ellipse()
            self._star_col = Color(1, 0.9, 0.5, 0.0)
            self._star = Line(width=dp(2))
            self._star2_col = Color(1, 0.7, 0.3, 0.0)
            self._star2 = Line(width=dp(1.5))
        with self.canvas.after:
            StencilPop()
            Color(1, 0.85, 0.4, 0.95)
            self._ring = Line(width=dp(2.5))
            Color(1, 0.75, 0.3, 0.35)
            self._ring2 = Line(width=dp(1.2))
            for rgb, ang, ph in self._bulb_specs:
                col = Color(rgb[0], rgb[1], rgb[2], 1.0)
                bulb = Ellipse(pos=(0, 0), size=(dp(10), dp(10)))
                self._bulbs.append((col, bulb, ph))
        self.bind(size=self._relayout, pos=self._relayout)
        Clock.schedule_interval(self._idle_tick, 1 / 30.0)

    def _relayout(self, *args):
        cx = self.center_x
        cy = self.center_y
        side = min(self.width, self.height)
        r = side / 2.0 - dp(3)
        self._r = r
        self._mask.pos = (cx - r, cy - r)
        self._mask.size = (r * 2, r * 2)
        self._glow.pos = (cx - r * 0.97, cy - r * 0.97)
        self._glow.size = (r * 1.94, r * 1.94)
        self._ring.circle = [cx, cy, r + dp(1.5)]
        self._ring2.circle = [cx, cy, r + dp(5)]
        bulb_r = r + dp(5)
        for (col, bulb, ph), (rgb, ang, _) in zip(self._bulbs,
                                                  self._bulb_specs):
            bx = cx + bulb_r * math.cos(ang)
            by = cy + bulb_r * math.sin(ang)
            bulb.pos = (bx - dp(5), by - dp(5))
        if self.video is not None:
            self.video.size = (side, side)
            self.video.pos = (cx - side / 2.0, cy - side / 2.0)

    def _idle_tick(self, dt):
        self._t += dt
        t = self._t
        for (col, bulb, ph), (rgb, ang, base_ph) in zip(self._bulbs,
                                                        self._bulb_specs):
            col.a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 2.2 + base_ph))
        if self.video is None:
            cx, cy = self.center_x, self.center_y
            rr = self._r * 0.45
            ang = t * 0.7
            pts = []
            for k in range(4):
                a = ang + k * math.pi / 2
                pts += [cx, cy,
                        cx + math.cos(a) * rr, cy + math.sin(a) * rr]
            self._star.points = pts
            self._star_col.a = 0.55 + 0.25 * math.sin(t * 2.0)
            rr2 = rr * 0.5
            ang2 = -t * 1.1
            pts2 = []
            for k in range(4):
                a = ang2 + k * math.pi / 2 + math.pi / 4
                pts2 += [cx, cy,
                         cx + math.cos(a) * rr2, cy + math.sin(a) * rr2]
            self._star2.points = pts2
            self._star2_col.a = 0.45 + 0.2 * math.sin(t * 2.6 + 1.0)
            self._glow_color.rgb = (
                0.08 + 0.04 * (0.5 + 0.5 * math.sin(t * 1.3)),
                0.14 + 0.05 * (0.5 + 0.5 * math.sin(t * 1.7)),
                0.30 + 0.10 * (0.5 + 0.5 * math.sin(t * 1.1)),
            )
        else:
            self._star_col.a = 0.0
            self._star2_col.a = 0.0
            self._star.points = []
            self._star2.points = []

    def play(self, path):
        self.stop()
        try:
            from kivy.uix.video import Video
            v = Video(source=path, state="play", allow_stretch=True)
            self.video = v
            self.add_widget(v)
            self._relayout()
            try:
                v.bind(eos=self._handle_eos)
            except Exception:
                pass
            log("ОК зеркало: видео играет %s" % path)
            return True
        except Exception:
            log("Видео недоступно в зеркале:\n" + traceback.format_exc())
            self.video = None
            return False

    def flash(self, correct):
        self._glow_color.rgb = (0.1, 0.55, 0.2, 1) if correct \
            else (0.6, 0.12, 0.12, 1)

    def stop(self):
        if self.video is not None:
            try:
                self.remove_widget(self.video)
                self.video.unload()
            except Exception:
                pass
            self.video = None

    def set_eos_callback(self, cb):
        # в v7 метод потерялся — из-за этого после ответа задача не менялась
        self._eos_cb = cb

    def _handle_eos(self, *args):
        log("Зеркало: видео закончилось")
        cb = self._eos_cb
        self._eos_cb = None
        if cb:
            _swallow(cb)()


MODE_COLOR = (0.16, 0.28, 0.55, 1)
MODE_SELECTED = (0.92, 0.62, 0.12, 1)
DIGIT_COLOR = (0.16, 0.28, 0.55, 1)
DEL_COLOR = (0.78, 0.42, 0.12, 1)
OK_COLOR = (0.16, 0.55, 0.22, 1)


class TrainerScreen(BoxLayout):
    def __init__(self, **kw):
        super(TrainerScreen, self).__init__(
            orientation="vertical", padding=dp(10), spacing=dp(6), **kw)
        self.max_value = 10
        self.current = None
        self.typed = ""
        self.video_token = 0

        self._build_ui()
        self.set_mode(self.mode_btns[0])
        Window.bind(size=self._on_window_resize)
        self._on_window_resize(Window, Window.size)
        log("ОК экран построен, первая задача")

    def _build_ui(self):
        self.title = Label(
            text="Волшебное зеркало",
            font_size=sp(26),
            color=(1, 0.85, 0.4, 1),
            size_hint=(1, None), height=dp(40),
        )
        self.add_widget(self.title)

        self.subtitle = Label(
            text="Новогодняя версия %s" % VERSION_TAG,
            font_size=sp(12),
            color=(1, 1, 1, 0.55),
            size_hint=(1, None), height=dp(20),
        )
        self.add_widget(self.subtitle)

        row = BoxLayout(size_hint=(1, None), height=dp(52), spacing=dp(8))
        self.mode_btns = []
        names = ("до 10", "до 20", "до 100")
        for i, name in enumerate(names):
            btn = FancyButton(
                text=name, font_size=sp(15),
                bg=MODE_COLOR,
                cb=_swallow(lambda inst: self.set_mode(inst)),
            )
            btn._mode_value = (10, 20, 100)[i]
            self.mode_btns.append(btn)
            row.add_widget(btn)
        self.add_widget(row)

        self.center_box = BoxLayout(size_hint=(1, None), height=dp(220))
        self.center_box.add_widget(Widget())
        self.mirror = RoundMirror(size_hint=(None, None),
                                  size=(dp(200), dp(200)))
        self.center_box.add_widget(self.mirror)
        self.center_box.add_widget(Widget())
        self.add_widget(self.center_box)

        self.task_label = Label(
            text="Выбери режим сверху",
            font_size=sp(34),
            color=(1, 1, 1, 1),
            size_hint=(1, None), height=dp(54),
        )
        self.add_widget(self.task_label)

        self.answer_label = Label(
            text="Ответ: _",
            font_size=sp(26),
            color=(0.55, 0.85, 1, 1),
            size_hint=(1, None), height=dp(42),
        )
        self.add_widget(self.answer_label)

        key_wrap = BoxLayout(size_hint=(1, 1))
        key_wrap.add_widget(Widget())
        self._grid = GridLayout(cols=3, size_hint=(None, 1),
                                spacing=dp(8), width=dp(360))
        self._keypad_buttons = []

        for d in "123456789":
            self._add_key(d, DIGIT_COLOR, self._make_digit_cb(d), sp(24))
        self._add_key("Стереть", DEL_COLOR, self._backspace, sp(16))
        self._add_key("0", DIGIT_COLOR, self._make_digit_cb("0"), sp(24))
        self._add_key("ОТВЕТ", OK_COLOR, self._check, sp(18))

        key_wrap.add_widget(self._grid)
        key_wrap.add_widget(Widget())
        self._key_wrap = key_wrap
        self.add_widget(key_wrap)
        log("ОК интерфейс построен (кнопок: %d)" % len(self._keypad_buttons))
        Clock.schedule_once(_swallow(self._label_report), 3.0)

    def _label_report(self, *a):
        # сводная диагностика надписей: что реально отрендерилось на телефоне
        parts = []
        for b in self._keypad_buttons + self.mode_btns:
            parts.append("'%s' label_ts=%s core=%s" % (
                b._text,
                list(b.label.texture_size) if b.label.parent is not None
                else "removed",
                "да" if b._core_rect is not None else "НЕТ"))
        log("СВОДКА надписей (3с): " + "; ".join(parts))
        Clock.schedule_once(_swallow(self._label_report2), 2.0)

    def _label_report2(self, *a):
        parts = []
        for b in self._keypad_buttons + self.mode_btns:
            parts.append("'%s' label_ts=%s core=%s" % (
                b._text,
                list(b.label.texture_size) if b.label.parent is not None
                else "removed",
                "да" if b._core_rect is not None else "НЕТ"))
        log("СВОДКА надписей (5с): " + "; ".join(parts))

    def _add_key(self, text, color, cb, font):
        btn = FancyButton(text=text, font_size=font, bg=color, cb=cb)
        self._grid.add_widget(btn)
        self._keypad_buttons.append(btn)

    def _on_window_resize(self, *args):
        try:
            min_dim = min(Window.width, Window.height)
            side = max(dp(150), min(min_dim * 0.5, dp(290)))
            self.mirror.size = (side, side)
            self.center_box.height = side + dp(22)
            self._grid.width = min(Window.width - dp(20), dp(430))
        except Exception:
            log("Ошибка адаптации размера:\n" + traceback.format_exc())

    def set_mode(self, btn, *_args):
        if not hasattr(btn, "_mode_value") and self.mode_btns:
            btn = self.mode_btns[0]
        self.max_value = btn._mode_value
        for b in self.mode_btns:
            if b is not btn:
                b.set_bg(MODE_COLOR)
        btn.set_bg(MODE_SELECTED)
        log("Режим: до %d" % self.max_value)
        self.new_task()

    def new_task(self):
        self.video_token += 1
        self.mirror.stop()
        self.typed = ""
        self._update_answer()
        a, b, op, ans = make_task(self.max_value)
        self.current = (a, b, op, ans)
        self.task_label.text = "%d %s %d = ?" % (a, op, b)
        self.task_label.color = (1, 1, 1, 1)
        log("Задача: %d %s %d = %d" % (a, op, b, ans))

    def _make_digit_cb(self, d):
        def cb(*args):
            if len(self.typed) < 6:
                self.typed += d
                self._update_answer()
        return cb

    def _backspace(self, *args):
        self.typed = self.typed[:-1]
        self._update_answer()

    def _update_answer(self):
        self.answer_label.text = "Ответ: " + (self.typed or "_")

    def _check(self, *args):
        if self.current is None:
            return
        a, b, op, ans = self.current
        if not self.typed:
            self.task_label.text = "Введи ответ кнопками!"
            self.task_label.color = (1, 0.85, 0.4, 1)
            return
        try:
            got = int(self.typed)
        except ValueError:
            got = None
        if got == ans:
            log("Верно: %s %s %s = %s" % (a, op, b, self.typed))
            self.task_label.text = "Верно!"
            self.task_label.color = (0.4, 1, 0.45, 1)
            self._play_feedback(True)
        else:
            log("Неверно: %s %s %s -> %s (надо %d)" % (a, op, b, self.typed, ans))
            self.task_label.text = "Попробуй ещё!"
            self.task_label.color = (1, 0.45, 0.35, 1)
            self._play_feedback(False)
        self.typed = ""
        self._update_answer()

    def _play_feedback(self, correct):
        self.video_token += 1
        token = self.video_token
        path = find_video(correct)
        played = False
        if path:
            try:
                played = self.mirror.play(path)
            except Exception:
                log("Ошибка mirror.play:\n" + traceback.format_exc())
        if not played:
            self.mirror.flash(correct)

        def after_video(dt):
            if token != self.video_token:
                return
            self.new_task()

        self.mirror.set_eos_callback(lambda: after_video(0))
        Clock.schedule_once(after_video, 5.0)


class MathTrainerApp(App):
    title = "Волшебное зеркало"

    def build(self):
        log("=== ПРИЛОЖЕНИЕ: build() === platform=" + str(platform))
        Window.clearcolor = (0.03, 0.06, 0.15, 1)
        try:
            self.snow = SnowField()
            self.snow.size = Window.size
            self.snow.pos = (0, 0)
            Window.add_widget(self.snow)
            self.snow.start()
            Window.bind(size=self._on_win_size)
            log("ОК снег запущен")
        except Exception:
            log("Снег не удался:\n" + traceback.format_exc())
        try:
            screen = TrainerScreen()
        except Exception:
            log("=== ОШИБКА В TrainerScreen ===\n" + traceback.format_exc())
            raise
        return screen

    def _on_win_size(self, win, size):
        try:
            self.snow.size = size
        except Exception:
            pass

    def on_start(self):
        log("=== on_start: приложение полностью работает ===")

    def on_stop(self):
        log("=== on_stop ===")


def _show_error_screen(title, detail):
    try:
        class _ErrorApp(App):
            def build(self):
                Window.clearcolor = (0.12, 0.02, 0.02, 1)
                root = BoxLayout(orientation="vertical", padding=dp(10),
                                 spacing=dp(8))
                root.add_widget(Label(text=title, font_size=sp(18),
                                      color=(1, 0.5, 0.3, 1),
                                      size_hint=(1, None), height=dp(40)))
                from kivy.uix.scrollview import ScrollView
                scroll = ScrollView()
                text = detail[:6000]
                try:
                    lp = os.path.join(APP_DIR, "log.txt")
                    if os.path.exists(lp):
                        with open(lp, "r", encoding="utf-8",
                                  errors="replace") as f:
                            tail = f.read()[-3000:]
                        text = tail + "\n\n=== ОШИБКА ===\n" + detail[:4000]
                except Exception:
                    pass
                lbl = Label(text=text, font_size=sp(11),
                            color=(1, 1, 1, 1),
                            halign="left", valign="top",
                            size_hint_y=None)
                lbl.bind(width=lambda l, w: setattr(l, "text_size", (w, None)))
                lbl.bind(texture_size=lambda l, s: setattr(l, "height", s[1]))
                scroll.add_widget(lbl)
                root.add_widget(scroll)
                return root

        _ErrorApp().run()
    except Exception:
        log("Не удалось показать экран ошибки:\n" + traceback.format_exc())


if __name__ == "__main__":
    log("-> MathTrainerApp().run() ...")
    try:
        MathTrainerApp().run()
        log("=== App.run() завершился нормально ===")
    except BaseException:
        tb = traceback.format_exc()
        log("=== ОШИБКА ЗАПУСКА ===\n" + tb)
        _show_error_screen("ОШИБКА ЗАПУСКА", tb)
