import os
import json
import random
import math

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Rectangle, RoundedRectangle, Line
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.utils import platform

# ============================================================
# ADMOB / ÖDÜLLÜ REKLAM
# ============================================================

ADMOB_READY = False

try:
    if platform == "android":
        from kivmob import KivMob, TestIds, RewardedListenerInterface
        ADMOB_READY = True
    else:
        class RewardedListenerInterface:
            pass
except Exception as e:
    print("AdMob yüklenemedi:", e)

    class RewardedListenerInterface:
        pass


class HouseflyRewardListener(RewardedListenerInterface):

    def __init__(self, app):
        self.app = app

    def on_rewarded(self, reward_name, reward_amount):
        # Ödül gerçekten kazanıldığında çağrılır.
        Clock.schedule_once(
            lambda dt: self.app.reward_earned(),
            0
        )

    def on_rewarded_video_ad_closed(self):
        # Reklam kapandıktan sonra sıradaki reklamı hazırla.
        Clock.schedule_once(
            lambda dt: self.app.load_rewarded_ad(),
            0.25
        )

    def on_rewarded_video_ad_failed_to_load(self, error_code):
        print("Ödüllü reklam yükleme hatası:", error_code)
        Clock.schedule_once(
            lambda dt: self.app.reward_ad_failed(),
            0
        )

    def on_rewarded_video_ad_loaded(self):
        print("Ödüllü reklam hazır.")
        Clock.schedule_once(
            lambda dt: self.app.reward_ad_loaded(),
            0
        )

    def on_rewarded_video_ad_opened(self):
        pass

    def on_rewarded_video_ad_started(self):
        pass

    def on_rewarded_video_ad_completed(self):
        # Ödülü on_rewarded() üzerinden veriyoruz; burada tekrar vermiyoruz.
        pass

    def on_rewarded_video_ad_left_application(self):
        pass


# ============================================================
# PENCERE
# ============================================================

Window.size = (400, 750)


# ============================================================
# KAYIT DOSYASI
# ============================================================

SAVE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "save_data.json"
)


DEFAULT_DATA = {
    "coins": 0,
    "best_score": 0,
    "selected_fly": "Ev Sineği",
    "owned_flies": ["Ev Sineği"]
}


def load_data():

    if not os.path.exists(SAVE_FILE):
        return DEFAULT_DATA.copy()

    try:

        with open(
            SAVE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        for key, value in DEFAULT_DATA.items():

            if key not in data:
                data[key] = value

        return data

    except Exception:

        return DEFAULT_DATA.copy()


def save_data(data):

    try:

        with open(
            SAVE_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    except Exception as e:

        print("Kayıt hatası:", e)


# ============================================================
# SİNEKLER
# ============================================================

FLIES = {

    "Ev Sineği": {
        "price": 0,
        "body": (0.10, 0.08, 0.06),
        "body2": (0.22, 0.18, 0.12),
        "wing": (0.82, 0.90, 0.96, 0.72),
        "eye": (0.95, 0.05, 0.03)
    },

    "Bok Sineği": {
        "price": 250,
        "body": (0.18, 0.07, 0.025),
        "body2": (0.30, 0.13, 0.04),
        "wing": (0.62, 0.50, 0.35, 0.72),
        "eye": (0.95, 0.10, 0.02)
    },

    "At Sineği": {
        "price": 750,
        "body": (0.28, 0.13, 0.04),
        "body2": (0.45, 0.24, 0.08),
        "wing": (0.75, 0.80, 0.85, 0.75),
        "eye": (1.0, 0.75, 0.02)
    },

    "Çöp Sineği": {
        "price": 1500,
        "body": (0.08, 0.24, 0.08),
        "body2": (0.15, 0.40, 0.12),
        "wing": (0.55, 0.78, 0.58, 0.72),
        "eye": (0.80, 1.0, 0.05)
    },

    "Altın Sinek": {
        "price": 5000,
        "body": (0.95, 0.58, 0.03),
        "body2": (1.0, 0.78, 0.12),
        "wing": (1.0, 0.90, 0.40, 0.80),
        "eye": (1.0, 0.04, 0.02)
    }
}


# ============================================================
# ANA UYGULAMA
# ============================================================

class FlappySinekApp(App):

    def build(self):

        self.data = load_data()

        self.root_widget = Widget()

        self.ads = None
        self.reward_listener = None
        self.reward_ad_is_ready = False

        self.setup_ads()

        self.show_menu()

        return self.root_widget

    def setup_ads(self):

        if not ADMOB_READY:
            print("AdMob: Masaüstü/test modu. Reklam gösterilmeyecek.")
            return

        try:
            # GELİŞTİRME AŞAMASINDA SADECE GOOGLE TEST KİMLİKLERİ.
            self.ads = KivMob(TestIds.APP)

            self.reward_listener = HouseflyRewardListener(self)

            self.ads.set_rewarded_ad_listener(
                self.reward_listener
            )

            self.load_rewarded_ad()

        except Exception as e:
            print("AdMob başlatma hatası:", e)
            self.ads = None
            self.reward_ad_is_ready = False

    def load_rewarded_ad(self):

        if self.ads is None:
            return

        try:
            self.reward_ad_is_ready = False

            self.ads.load_rewarded_ad(
                TestIds.REWARDED_VIDEO
            )

        except Exception as e:
            print("Ödüllü reklam yüklenemedi:", e)

    def reward_ad_loaded(self):

        self.reward_ad_is_ready = True

        game = getattr(self, "game", None)

        if game is not None:
            game.refresh_reward_button()

    def reward_ad_failed(self):

        self.reward_ad_is_ready = False

        game = getattr(self, "game", None)

        if game is not None:
            game.refresh_reward_button()

    def show_rewarded_ad(self):

        if self.ads is None:
            return False

        try:
            if not self.ads.is_rewarded_loaded():
                self.reward_ad_is_ready = False
                self.load_rewarded_ad()
                return False

            self.reward_ad_is_ready = False
            self.ads.show_rewarded_ad()
            return True

        except Exception as e:
            print("Ödüllü reklam gösterme hatası:", e)
            self.reward_ad_is_ready = False
            return False

    def reward_earned(self):

        game = getattr(self, "game", None)

        if game is not None:
            game.continue_after_reward()

    def show_menu(self):

        self.root_widget.clear_widgets()

        self.menu = MainMenu(self)

        self.root_widget.add_widget(
            self.menu
        )

    def show_game(self):

        self.root_widget.clear_widgets()

        self.game = GameWidget(self)

        self.root_widget.add_widget(
            self.game
        )

    def show_shop(self):

        self.root_widget.clear_widgets()

        self.shop = ShopWidget(self)

        self.root_widget.add_widget(
            self.shop
        )


# ============================================================
# ANA MENÜ
# ============================================================

class MainMenu(Widget):

    def __init__(self, app, **kwargs):

        super().__init__(**kwargs)

        self.app = app

        with self.canvas.before:

            Color(
                0.08,
                0.11,
                0.15
            )

            self.bg = Rectangle(
                pos=(0, 0),
                size=Window.size
            )

            Color(
                0.16,
                0.20,
                0.25
            )

            self.wall = Rectangle(
                pos=(0, 100),
                size=(400, 650)
            )

            Color(
                0.08,
                0.06,
                0.05
            )

            self.floor = Rectangle(
                pos=(0, 0),
                size=(400, 100)
            )

        self.title = Label(
            text="FLY ESCAPE",
            font_size="42sp",
            bold=True,
            color=(1, 0.84, 0.20, 1),
            size_hint=(None, None),
            size=(400, 70),
            pos=(0, 625)
        )

        self.add_widget(self.title)

        self.subtitle = Label(
            text="SİNEK OL • KAÇ • HAYATTA KAL",
            font_size="16sp",
            bold=True,
            color=(0.80, 0.85, 0.90, 1),
            size_hint=(None, None),
            size=(400, 40),
            pos=(0, 590)
        )

        self.add_widget(self.subtitle)

        with self.canvas:

            Color(
                0.05,
                0.07,
                0.09,
                0.9
            )

            self.coin_panel = RoundedRectangle(
                pos=(110, 530),
                size=(180, 48),
                radius=[15]
            )

        self.coin_label = Label(
            text=f"🪙 {self.app.data['coins']}",
            font_size="23sp",
            bold=True,
            color=(1, 0.82, 0.10, 1),
            size_hint=(None, None),
            size=(180, 48),
            pos=(110, 530)
        )

        self.add_widget(self.coin_label)

        self.draw_menu_fly()

        self.play_button = Button(
            text="▶  OYNA",
            font_size="26sp",
            bold=True,
            size_hint=(None, None),
            size=(300, 65),
            pos=(50, 350)
        )

        self.play_button.bind(
            on_release=self.start_game
        )

        self.add_widget(self.play_button)

        self.shop_button = Button(
            text="🪰  SİNEK MAĞAZASI",
            font_size="20sp",
            bold=True,
            size_hint=(None, None),
            size=(300, 60),
            pos=(50, 280)
        )

        self.shop_button.bind(
            on_release=self.open_shop
        )

        self.add_widget(self.shop_button)

        self.record_button = Button(
            text=f"🏆  REKOR  {self.app.data['best_score']}",
            font_size="19sp",
            size_hint=(None, None),
            size=(300, 55),
            pos=(50, 220)
        )

        self.add_widget(self.record_button)

        self.selected_label = Label(
            text="Seçili: " + self.app.data["selected_fly"],
            font_size="17sp",
            bold=True,
            color=(0.80, 0.85, 0.90, 1),
            size_hint=(None, None),
            size=(400, 40),
            pos=(0, 165)
        )

        self.add_widget(self.selected_label)

    def draw_menu_fly(self):

        info = FLIES[
            self.app.data["selected_fly"]
        ]

        x = 173
        y = 430

        with self.canvas:

            Color(*info["wing"])

            Ellipse(
                pos=(x - 15, y + 18),
                size=(50, 28)
            )

            Ellipse(
                pos=(x + 22, y + 18),
                size=(50, 28)
            )

            Color(*info["body2"])

            Ellipse(
                pos=(x, y),
                size=(72, 44)
            )

            Color(*info["body"])

            Ellipse(
                pos=(x + 12, y + 5),
                size=(58, 35)
            )

            Color(*info["eye"])

            Ellipse(
                pos=(x + 53, y + 22),
                size=(12, 12)
            )

            Color(
                0.05,
                0.05,
                0.05
            )

            Ellipse(
                pos=(x + 57, y + 26),
                size=(4, 4)
            )

            Color(
                0.10,
                0.10,
                0.10
            )

            Line(
                points=[
                    x + 15, y + 3,
                    x + 3, y - 12,
                    x - 8, y - 8
                ],
                width=1.5
            )

    def start_game(self, instance):

        self.app.show_game()

    def open_shop(self, instance):

        self.app.show_shop()


# ============================================================
# MAĞAZA
# ============================================================

class ShopWidget(Widget):

    def __init__(self, app, **kwargs):

        super().__init__(**kwargs)

        self.app = app

        with self.canvas.before:

            Color(
                0.06,
                0.08,
                0.11
            )

            Rectangle(
                pos=(0, 0),
                size=Window.size
            )

        self.title = Label(
            text="🪰 SİNEK MAĞAZASI",
            font_size="29sp",
            bold=True,
            color=(1, 0.84, 0.20, 1),
            size_hint=(None, None),
            size=(400, 60),
            pos=(0, 670)
        )

        self.add_widget(self.title)

        with self.canvas:

            Color(
                0.10,
                0.13,
                0.17
            )

            RoundedRectangle(
                pos=(100, 615),
                size=(200, 48),
                radius=[15]
            )

        self.coin_label = Label(
            text=f"🪙 {self.app.data['coins']}",
            font_size="23sp",
            bold=True,
            color=(1, 0.84, 0.20, 1),
            size_hint=(None, None),
            size=(200, 48),
            pos=(100, 615)
        )

        self.add_widget(self.coin_label)

        y = 515

        for name in FLIES:

            self.create_fly_card(
                name,
                y
            )

            y -= 100

        self.back_button = Button(
            text="‹  ANA MENÜ",
            font_size="20sp",
            size_hint=(None, None),
            size=(280, 55),
            pos=(60, 22)
        )

        self.back_button.bind(
            on_release=self.back_menu
        )

        self.add_widget(self.back_button)

    def create_fly_card(self, name, y):

        info = FLIES[name]

        with self.canvas:

            Color(
                0.11,
                0.14,
                0.18
            )

            RoundedRectangle(
                pos=(20, y),
                size=(360, 85),
                radius=[14]
            )

            Color(*info["wing"])

            Ellipse(
                pos=(38, y + 46),
                size=(42, 23)
            )

            Ellipse(
                pos=(62, y + 46),
                size=(42, 23)
            )

            Color(*info["body2"])

            Ellipse(
                pos=(48, y + 25),
                size=(62, 38)
            )

            Color(*info["body"])

            Ellipse(
                pos=(58, y + 29),
                size=(48, 30)
            )

            Color(*info["eye"])

            Ellipse(
                pos=(91, y + 45),
                size=(9, 9)
            )

        name_label = Label(
            text=name,
            font_size="18sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(135, 32),
            pos=(120, y + 43)
        )

        self.add_widget(name_label)

        if name == "Ev Sineği":

            price = "ÜCRETSİZ"

        else:

            price = f"🪙 {info['price']}"

        price_label = Label(
            text=price,
            font_size="14sp",
            color=(1, 0.82, 0.20, 1),
            size_hint=(None, None),
            size=(120, 30),
            pos=(120, y + 15)
        )

        self.add_widget(price_label)

        if name in self.app.data["owned_flies"]:

            if name == self.app.data["selected_fly"]:
                button_text = "SEÇİLİ"
            else:
                button_text = "SEÇ"

        else:

            button_text = "SATIN AL"

        button = Button(
            text=button_text,
            font_size="14sp",
            bold=True,
            size_hint=(None, None),
            size=(105, 46),
            pos=(260, y + 20)
        )

        button.bind(
            on_release=lambda instance, n=name:
            self.fly_action(n)
        )

        self.add_widget(button)

    def fly_action(self, name):

        if name in self.app.data["owned_flies"]:

            self.app.data["selected_fly"] = name

            save_data(self.app.data)

            self.app.show_shop()

            return

        price = FLIES[name]["price"]

        if self.app.data["coins"] >= price:

            self.app.data["coins"] -= price

            self.app.data["owned_flies"].append(name)

            self.app.data["selected_fly"] = name

            save_data(self.app.data)

            self.app.show_shop()

        else:

            self.coin_label.text = (
                f"🪙 {self.app.data['coins']}  YETERSİZ!"
            )

            Clock.schedule_once(
                self.refresh_coins,
                1.5
            )

    def refresh_coins(self, dt):

        self.coin_label.text = (
            f"🪙 {self.app.data['coins']}"
        )

    def back_menu(self, instance):

        self.app.show_menu()


# ============================================================
# OYUN
# ============================================================

class GameWidget(Widget):

    def __init__(self, app, **kwargs):

        super().__init__(**kwargs)

        self.app = app

        # ----------------------------------------------------
        # OYUN DURUMLARI
        # ----------------------------------------------------

        self.game_over = False
        self.burning = False
        self.game_running = False
        self.reward_used = False

        self.game_clock = None
        self.burn_clock = None

        self.score = 0
        self.level = 1

        self.fly_x = 85
        self.fly_y = 390

        self.velocity_y = 0

        self.gravity = -0.55
        self.jump_power = 9.5

        self.obstacle_x = 390

        self.gap_y = 320
        self.gap_height = 215

        self.obstacle_speed = 3.4

        self.anim_time = 0

        # ----------------------------------------------------
        # ARKA PLAN
        # ----------------------------------------------------

        with self.canvas.before:

            self.bg_color = Color(
                0.72,
                0.65,
                0.53
            )

            self.background = Rectangle(
                pos=(0, 0),
                size=Window.size
            )

        # ----------------------------------------------------
        # EV
        # ----------------------------------------------------

        with self.canvas:

            Color(
                0.30,
                0.22,
                0.16,
                0.30
            )

            Rectangle(
                pos=(0, 95),
                size=(400, 8)
            )

            Color(
                0.18,
                0.10,
                0.06
            )

            self.window_frame = Rectangle(
                pos=(275, 495),
                size=(92, 125)
            )

            Color(
                0.25,
                0.62,
                0.88
            )

            self.window = Rectangle(
                pos=(283, 503),
                size=(76, 109)
            )

            Color(
                0.18,
                0.10,
                0.06
            )

            Rectangle(
                pos=(319, 503),
                size=(5, 109)
            )

            Rectangle(
                pos=(283, 554),
                size=(76, 5)
            )

            Color(
                0.42,
                0.22,
                0.10
            )

            self.cabinet = RoundedRectangle(
                pos=(0, 95),
                size=(105, 205),
                radius=[8]
            )

            Color(
                0.25,
                0.12,
                0.05
            )

            Line(
                rectangle=(
                    8,
                    103,
                    89,
                    188
                ),
                width=2
            )

            Color(
                0.35,
                0.16,
                0.07
            )

            RoundedRectangle(
                pos=(165, 95),
                size=(235, 28),
                radius=[5]
            )

            Rectangle(
                pos=(180, 0),
                size=(18, 95)
            )

            Rectangle(
                pos=(350, 0),
                size=(18, 95)
            )

            Color(
                0.16,
                0.10,
                0.07
            )

            Rectangle(
                pos=(0, 0),
                size=(400, 95)
            )

            Color(
                0.23,
                0.15,
                0.10
            )

            Line(
                points=[
                    0, 95,
                    400, 95
                ],
                width=2
            )

        # ----------------------------------------------------
        # SİNEK
        # ----------------------------------------------------

        info = FLIES[
            self.app.data["selected_fly"]
        ]

        with self.canvas:

            self.fly_wing_color = Color(
                *info["wing"]
            )

            self.wing_left = Ellipse(
                pos=(self.fly_x - 10, self.fly_y + 25),
                size=(48, 26)
            )

            self.wing_right = Ellipse(
                pos=(self.fly_x + 20, self.fly_y + 25),
                size=(48, 26)
            )

            Color(
                0.02,
                0.02,
                0.02,
                0.25
            )

            self.fly_shadow = Ellipse(
                pos=(self.fly_x + 4, self.fly_y - 3),
                size=(62, 16)
            )

            Color(*info["body2"])

            self.fly_body_back = Ellipse(
                pos=(self.fly_x, self.fly_y),
                size=(68, 43)
            )

            Color(*info["body"])

            self.fly_body = Ellipse(
                pos=(self.fly_x + 8, self.fly_y + 5),
                size=(55, 34)
            )

            self.fly_head = Ellipse(
                pos=(self.fly_x + 42, self.fly_y + 8),
                size=(31, 31)
            )

            self.fly_eye_color = Color(
                *info["eye"]
            )

            self.fly_eye = Ellipse(
                pos=(self.fly_x + 62, self.fly_y + 22),
                size=(12, 12)
            )

            Color(
                0.02,
                0.02,
                0.02
            )

            self.fly_pupil = Ellipse(
                pos=(self.fly_x + 66, self.fly_y + 26),
                size=(4, 4)
            )

            self.antenna = Line(
                points=[
                    self.fly_x + 58,
                    self.fly_y + 34,
                    self.fly_x + 66,
                    self.fly_y + 50,
                    self.fly_x + 75,
                    self.fly_y + 48
                ],
                width=1.3
            )

            self.legs = Line(
                points=[
                    self.fly_x + 15,
                    self.fly_y + 5,
                    self.fly_x + 4,
                    self.fly_y - 10,
                    self.fly_x - 8,
                    self.fly_y - 8,

                    self.fly_x + 28,
                    self.fly_y + 2,
                    self.fly_x + 23,
                    self.fly_y - 12,

                    self.fly_x + 40,
                    self.fly_y + 4,
                    self.fly_x + 48,
                    self.fly_y - 9
                ],
                width=1.3
            )

        # ----------------------------------------------------
        # KOL
        # ----------------------------------------------------

        with self.canvas:

            self.arm_color = Color(
                0.70,
                0.43,
                0.28
            )

            self.arm_upper = RoundedRectangle(
                pos=(self.obstacle_x, 540),
                size=(60, 130),
                radius=[20]
            )

            self.arm_lower = RoundedRectangle(
                pos=(self.obstacle_x + 15, 490),
                size=(45, 105),
                radius=[18]
            )

            self.arm_hand = Ellipse(
                pos=(self.obstacle_x + 5, 650),
                size=(55, 48)
            )

            Color(
                0.76,
                0.48,
                0.31
            )

            self.finger1 = RoundedRectangle(
                pos=(self.obstacle_x + 5, 675),
                size=(13, 30),
                radius=[6]
            )

            self.finger2 = RoundedRectangle(
                pos=(self.obstacle_x + 18, 680),
                size=(13, 32),
                radius=[6]
            )

            self.finger3 = RoundedRectangle(
                pos=(self.obstacle_x + 31, 678),
                size=(13, 30),
                radius=[6]
            )

        # ----------------------------------------------------
        # BACAK
        # ----------------------------------------------------

        with self.canvas:

            self.leg_color = Color(
                0.48,
                0.28,
                0.16
            )

            self.leg_upper = RoundedRectangle(
                pos=(self.obstacle_x, 95),
                size=(65, 125),
                radius=[18]
            )

            self.leg_knee = Ellipse(
                pos=(self.obstacle_x + 5, 190),
                size=(58, 48)
            )

            self.leg_lower = RoundedRectangle(
                pos=(self.obstacle_x + 15, 205),
                size=(48, 120),
                radius=[18]
            )

            self.foot = RoundedRectangle(
                pos=(self.obstacle_x - 15, 300),
                size=(105, 45),
                radius=[18]
            )

        # ----------------------------------------------------
        # ALEV
        # ----------------------------------------------------

        with self.canvas:

            self.fire_color1 = Color(
                1,
                0.12,
                0,
                0
            )

            self.fire1 = Ellipse(
                pos=(0, 0),
                size=(30, 50)
            )

            self.fire_color2 = Color(
                1,
                0.60,
                0,
                0
            )

            self.fire2 = Ellipse(
                pos=(0, 0),
                size=(28, 48)
            )

            self.fire_color3 = Color(
                1,
                0.88,
                0.15,
                0
            )

            self.fire3 = Ellipse(
                pos=(0, 0),
                size=(18, 35)
            )

            self.smoke_color1 = Color(
                0.20,
                0.20,
                0.20,
                0
            )

            self.smoke1 = Ellipse(
                pos=(0, 0),
                size=(28, 28)
            )

            self.smoke_color2 = Color(
                0.35,
                0.35,
                0.35,
                0
            )

            self.smoke2 = Ellipse(
                pos=(0, 0),
                size=(20, 20)
            )

        # ----------------------------------------------------
        # SKOR
        # ----------------------------------------------------

        with self.canvas:

            Color(
                0.03,
                0.04,
                0.05,
                0.75
            )

            RoundedRectangle(
                pos=(12, 680),
                size=(170, 52),
                radius=[14]
            )

            Color(
                0.03,
                0.04,
                0.05,
                0.75
            )

            RoundedRectangle(
                pos=(245, 680),
                size=(143, 52),
                radius=[14]
            )

        self.score_label = Label(
            text="SKOR: 0",
            font_size="23sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(170, 52),
            pos=(12, 680)
        )

        self.add_widget(self.score_label)

        self.coin_label = Label(
            text=f"🪙 {self.app.data['coins']}",
            font_size="20sp",
            bold=True,
            color=(1, 0.84, 0.18, 1),
            size_hint=(None, None),
            size=(143, 52),
            pos=(245, 680)
        )

        self.add_widget(self.coin_label)

        self.level_label = Label(
            text="BÖLÜM 1 • EV",
            font_size="17sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(250, 42),
            pos=(75, 635)
        )

        self.add_widget(self.level_label)

        # ----------------------------------------------------
        # OYUN BİTTİ
        # ----------------------------------------------------

        self.game_over_label = Label(
            text="",
            font_size="36sp",
            bold=True,
            color=(1, 0.18, 0.05, 1),
            size_hint=(None, None),
            size=(400, 100),
            pos=(0, 455)
        )

        self.add_widget(self.game_over_label)

        self.reward_button = Button(
            text="📺  REKLAM İZLE • DEVAM ET",
            font_size="19sp",
            bold=True,
            size_hint=(None, None),
            size=(300, 60),
            pos=(50, 405),
            opacity=0,
            disabled=True
        )

        self.reward_button.bind(
            on_release=self.watch_rewarded_ad
        )

        self.add_widget(self.reward_button)

        self.restart_button = Button(
            text="↻  TEKRAR OYNA",
            font_size="22sp",
            bold=True,
            size_hint=(None, None),
            size=(280, 65),
            pos=(60, 335),
            opacity=0,
            disabled=True
        )

        self.restart_button.bind(
            on_release=self.restart_game
        )

        self.add_widget(self.restart_button)

        self.menu_button = Button(
            text="⌂  ANA MENÜ",
            font_size="21sp",
            size_hint=(None, None),
            size=(280, 60),
            pos=(60, 265),
            opacity=0,
            disabled=True
        )

        self.menu_button.bind(
            on_release=self.go_menu
        )

        self.add_widget(self.menu_button)

        # ----------------------------------------------------
        # OYUNU BAŞLAT
        # ----------------------------------------------------

        self.start_game_loop()

    # ========================================================
    # OYUN DÖNGÜSÜ
    # ========================================================

    def start_game_loop(self):

        self.stop_game_loop()

        self.game_running = True

        self.game_clock = Clock.schedule_interval(
            self.update,
            1 / 60
        )

    def stop_game_loop(self):

        if self.game_clock is not None:

            try:
                self.game_clock.cancel()
            except:
                pass

            self.game_clock = None

    # ========================================================
    # DOKUNMA
    # ========================================================

    def on_touch_down(self, touch):

        # Oyun bittikten sonra butonların dokunmasını
        # önce kendimiz kontrol ediyoruz.

        if (
            self.reward_button.opacity == 1
            and not self.reward_button.disabled
            and self.reward_button.collide_point(
                touch.x,
                touch.y
            )
        ):

            self.watch_rewarded_ad(
                self.reward_button
            )

            return True

        if (
            self.restart_button.opacity == 1
            and not self.restart_button.disabled
            and self.restart_button.collide_point(
                touch.x,
                touch.y
            )
        ):

            self.restart_game(
                self.restart_button
            )

            return True

        if (
            self.menu_button.opacity == 1
            and not self.menu_button.disabled
            and self.menu_button.collide_point(
                touch.x,
                touch.y
            )
        ):

            self.go_menu(
                self.menu_button
            )

            return True

        # Normal oyun

        if not self.game_running:
            return True

        if self.game_over:
            return True

        if self.burning:
            return True

        self.velocity_y = self.jump_power

        self.score += 1

        self.app.data["coins"] += 1

        self.score_label.text = (
            f"SKOR: {self.score}"
        )

        self.coin_label.text = (
            f"🪙 {self.app.data['coins']}"
        )

        self.update_level()

        save_data(
            self.app.data
        )

        return True

    # ========================================================
    # BÖLÜM
    # ========================================================

    def update_level(self):

        previous_level = self.level

        if self.score < 30:

            self.level = 1

        elif self.score < 60:

            self.level = 2

        else:

            self.level = 3

        if previous_level != self.level:

            self.change_background()

    def change_background(self):

        if self.level == 1:

            self.level_label.text = (
                "BÖLÜM 1 • EV"
            )

            self.bg_color.rgb = (
                0.72,
                0.65,
                0.53
            )

            self.obstacle_speed = 3.4

            self.gap_height = 215

        elif self.level == 2:

            self.level_label.text = (
                "BÖLÜM 2 • RESTORAN"
            )

            self.bg_color.rgb = (
                0.42,
                0.16,
                0.08
            )

            self.obstacle_speed = 4.0

            self.gap_height = 195

        else:

            self.level_label.text = (
                "BÖLÜM 3 • ÇÖPLÜK"
            )

            self.bg_color.rgb = (
                0.27,
                0.34,
                0.23
            )

            self.obstacle_speed = 4.7

            self.gap_height = 175

    # ========================================================
    # SİNEK
    # ========================================================

    def update_fly_graphics(self):

        flap = math.sin(
            self.anim_time * 14
        ) * 8

        self.fly_shadow.pos = (
            self.fly_x + 4,
            self.fly_y - 3
        )

        self.fly_body_back.pos = (
            self.fly_x,
            self.fly_y
        )

        self.fly_body.pos = (
            self.fly_x + 8,
            self.fly_y + 5
        )

        self.fly_head.pos = (
            self.fly_x + 42,
            self.fly_y + 8
        )

        self.fly_eye.pos = (
            self.fly_x + 62,
            self.fly_y + 22
        )

        self.fly_pupil.pos = (
            self.fly_x + 66,
            self.fly_y + 26
        )

        self.wing_left.pos = (
            self.fly_x - 10,
            self.fly_y + 25 + flap
        )

        self.wing_right.pos = (
            self.fly_x + 20,
            self.fly_y + 25 - flap
        )

        self.antenna.points = [
            self.fly_x + 58,
            self.fly_y + 34,
            self.fly_x + 66,
            self.fly_y + 50,
            self.fly_x + 75,
            self.fly_y + 48
        ]

        self.legs.points = [
            self.fly_x + 15,
            self.fly_y + 5,
            self.fly_x + 4,
            self.fly_y - 10,
            self.fly_x - 8,
            self.fly_y - 8,

            self.fly_x + 28,
            self.fly_y + 2,
            self.fly_x + 23,
            self.fly_y - 12,

            self.fly_x + 40,
            self.fly_y + 4,
            self.fly_x + 48,
            self.fly_y - 9
        ]

    # ========================================================
    # ENGELLER
    # ========================================================

    def update_obstacles(self):

        movement = math.sin(
            self.anim_time * 3
        ) * 22

        x = self.obstacle_x

        self.arm_upper.pos = (
            x + movement,
            self.gap_y + self.gap_height + 45
        )

        self.arm_lower.pos = (
            x + 15 + movement,
            self.gap_y + self.gap_height - 5
        )

        self.arm_hand.pos = (
            x + 5 + movement,
            self.gap_y + self.gap_height + 150
        )

        self.finger1.pos = (
            x + 5 + movement,
            self.gap_y + self.gap_height + 175
        )

        self.finger2.pos = (
            x + 18 + movement,
            self.gap_y + self.gap_height + 180
        )

        self.finger3.pos = (
            x + 31 + movement,
            self.gap_y + self.gap_height + 178
        )

        leg_movement = math.sin(
            self.anim_time * 2.3 + 2
        ) * 18

        self.leg_upper.pos = (
            x + leg_movement,
            95
        )

        self.leg_knee.pos = (
            x + 5 + leg_movement,
            190
        )

        self.leg_lower.pos = (
            x + 15 + leg_movement,
            205
        )

        self.foot.pos = (
            x - 15 + leg_movement,
            300
        )

    # ========================================================
    # ÇARPIŞMA
    # ========================================================

    def check_collision(self):

        fly_left = self.fly_x + 5
        fly_right = self.fly_x + 58

        fly_bottom = self.fly_y
        fly_top = self.fly_y + 42

        obstacle_left = self.obstacle_x - 5
        obstacle_right = self.obstacle_x + 80

        if fly_right < obstacle_left:
            return False

        if fly_left > obstacle_right:
            return False

        gap_bottom = self.gap_y

        gap_top = (
            self.gap_y +
            self.gap_height
        )

        if fly_bottom < gap_bottom:
            return True

        if fly_top > gap_top:
            return True

        return False

    # ========================================================
    # YANMA
    # ========================================================

    def start_burning(self):

        if self.burning:
            return

        self.burning = True

        self.fire_color1.a = 1
        self.fire_color2.a = 1
        self.fire_color3.a = 1

        self.smoke_color1.a = 0.55
        self.smoke_color2.a = 0.40

        self.burning_time = 0

        self.stop_game_loop()

        self.burn_clock = Clock.schedule_interval(
            self.burning_animation,
            1 / 30
        )

    def burning_animation(self, dt):

        if not self.burning:
            return

        self.burning_time += dt

        self.fly_y -= 0.5

        self.update_fly_graphics()

        flicker = random.uniform(
            0.85,
            1.15
        )

        self.fire1.pos = (
            self.fly_x + 4,
            self.fly_y - 28
        )

        self.fire2.pos = (
            self.fly_x + 18,
            self.fly_y - 25
        )

        self.fire3.pos = (
            self.fly_x + 24,
            self.fly_y - 15
        )

        self.fire1.size = (
            30 * flicker,
            55 * flicker
        )

        self.fire2.size = (
            28 * flicker,
            50 * flicker
        )

        self.fire3.size = (
            18 * flicker,
            36 * flicker
        )

        smoke_y = (
            self.fly_y +
            self.burning_time * 25
        )

        self.smoke1.pos = (
            self.fly_x + 10,
            smoke_y + 30
        )

        self.smoke2.pos = (
            self.fly_x + 35,
            smoke_y + 50
        )

        if self.burning_time >= 1.5:

            if self.burn_clock is not None:

                try:
                    self.burn_clock.cancel()
                except:
                    pass

                self.burn_clock = None

            self.burning = False

            self.finish_game()

    # ========================================================
    # OYUN BİTTİ
    # ========================================================

    def finish_game(self):

        self.game_over = True

        self.game_running = False

        self.stop_game_loop()

        self.fire_color1.a = 0
        self.fire_color2.a = 0
        self.fire_color3.a = 0

        self.smoke_color1.a = 0
        self.smoke_color2.a = 0

        if self.score > self.app.data["best_score"]:

            self.app.data["best_score"] = self.score

        save_data(
            self.app.data
        )

        self.game_over_label.text = (
            "YAKALANDIN!\n"
            f"SKOR  {self.score}"
        )

        if not self.reward_used and self.app.ads is not None:
            self.reward_button.opacity = 1
            self.refresh_reward_button()
        else:
            self.reward_button.opacity = 0
            self.reward_button.disabled = True

        self.restart_button.opacity = 1

        self.restart_button.disabled = False

        self.menu_button.opacity = 1

        self.menu_button.disabled = False

    # ========================================================
    # ÖDÜLLÜ REKLAM İLE DEVAM ET
    # ========================================================

    def refresh_reward_button(self):

        if self.reward_used or self.app.ads is None:
            self.reward_button.opacity = 0
            self.reward_button.disabled = True
            return

        if not self.game_over:
            self.reward_button.opacity = 0
            self.reward_button.disabled = True
            return

        self.reward_button.opacity = 1

        if self.app.reward_ad_is_ready:
            self.reward_button.text = "📺  REKLAM İZLE • DEVAM ET"
            self.reward_button.disabled = False
        else:
            self.reward_button.text = "📺  REKLAM HAZIRLANIYOR..."
            self.reward_button.disabled = False

    def watch_rewarded_ad(self, instance):

        if self.reward_used:
            return

        if not self.game_over:
            return

        shown = self.app.show_rewarded_ad()

        if shown:
            self.reward_button.text = "REKLAM AÇILIYOR..."
            self.reward_button.disabled = True
        else:
            self.reward_button.text = "REKLAM HAZIRLANIYOR..."
            self.reward_button.disabled = True

            Clock.schedule_once(
                lambda dt: self._enable_reward_retry(),
                1.5
            )

    def _enable_reward_retry(self):

        if self.game_over and not self.reward_used:
            self.refresh_reward_button()

    def continue_after_reward(self):

        if self.reward_used:
            return

        if not self.game_over:
            return

        self.reward_used = True
        self.game_over = False
        self.burning = False
        self.game_running = False

        self.stop_game_loop()

        if self.burn_clock is not None:
            try:
                self.burn_clock.cancel()
            except Exception:
                pass

            self.burn_clock = None

        # Oyuncuyu güvenli bir noktadan aynı skorla devam ettir.
        self.fly_x = 85
        self.fly_y = max(
            150,
            min(
                self.gap_y + (self.gap_height / 2) - 20,
                560
            )
        )

        self.velocity_y = 0

        # Engel anında tekrar çarpmasın.
        self.obstacle_x = 430

        self.fire_color1.a = 0
        self.fire_color2.a = 0
        self.fire_color3.a = 0
        self.smoke_color1.a = 0
        self.smoke_color2.a = 0

        self.game_over_label.text = ""

        self.reward_button.opacity = 0
        self.reward_button.disabled = True

        self.restart_button.opacity = 0
        self.restart_button.disabled = True

        self.menu_button.opacity = 0
        self.menu_button.disabled = True

        self.update_fly_graphics()
        self.update_obstacles()

        Clock.schedule_once(
            self._restart_game_loop,
            0
        )

    # ========================================================
    # TEKRAR OYNA
    # ========================================================

    def restart_game(self, instance):

        print("================================")
        print("TEKRAR OYNA BASILDI")
        print("OYUN SIFIRLANIYOR")
        print("================================")

        # ----------------------------------------------------
        # ESKİ OYUN DÖNGÜSÜNÜ DURDUR
        # ----------------------------------------------------

        self.stop_game_loop()

        # ----------------------------------------------------
        # ESKİ YANMA DÖNGÜSÜNÜ DURDUR
        # ----------------------------------------------------

        if self.burn_clock is not None:

            try:
                self.burn_clock.cancel()

            except Exception:
                pass

            self.burn_clock = None

        # ----------------------------------------------------
        # DURUMLARI SIFIRLA
        # ----------------------------------------------------

        self.game_over = False

        self.burning = False

        self.game_running = False

        self.reward_used = False

        # ----------------------------------------------------
        # SKOR
        # ----------------------------------------------------

        self.score = 0

        self.level = 1

        # ----------------------------------------------------
        # SİNEK
        # ----------------------------------------------------

        self.fly_x = 85

        self.fly_y = 390

        self.velocity_y = 0

        # ----------------------------------------------------
        # ENGEL
        # ----------------------------------------------------

        self.obstacle_x = 390

        self.gap_y = 320

        self.gap_height = 215

        self.obstacle_speed = 3.4

        # ----------------------------------------------------
        # ANİMASYON
        # ----------------------------------------------------

        self.anim_time = 0

        # ----------------------------------------------------
        # EKRAN
        # ----------------------------------------------------

        self.score_label.text = "SKOR: 0"

        self.coin_label.text = (
            f"🪙 {self.app.data['coins']}"
        )

        self.level_label.text = (
            "BÖLÜM 1 • EV"
        )

        self.game_over_label.text = ""

        # ----------------------------------------------------
        # REKLAM BUTONU
        # ----------------------------------------------------

        self.reward_button.opacity = 0
        self.reward_button.disabled = True

        # ----------------------------------------------------
        # TEKRAR OYNA BUTONU
        # ----------------------------------------------------

        self.restart_button.opacity = 0

        self.restart_button.disabled = True

        # ----------------------------------------------------
        # ANA MENÜ BUTONU
        # ----------------------------------------------------

        self.menu_button.opacity = 0

        self.menu_button.disabled = True

        # ----------------------------------------------------
        # ALEVLERİ KAPAT
        # ----------------------------------------------------

        self.fire_color1.a = 0

        self.fire_color2.a = 0

        self.fire_color3.a = 0

        # ----------------------------------------------------
        # DUMANLARI KAPAT
        # ----------------------------------------------------

        self.smoke_color1.a = 0

        self.smoke_color2.a = 0

        # ----------------------------------------------------
        # ARKA PLANI SIFIRLA
        # ----------------------------------------------------

        self.bg_color.rgb = (
            0.72,
            0.65,
            0.53
        )

        # ----------------------------------------------------
        # GÖRSELLERİ SIFIRLA
        # ----------------------------------------------------

        self.update_fly_graphics()

        self.update_obstacles()

        # ----------------------------------------------------
        # OYUNU BİR SONRAKİ FRAME'DE BAŞLAT
        # ----------------------------------------------------

        Clock.schedule_once(
            self._restart_game_loop,
            0
        )

    def _restart_game_loop(self, dt):

        if self.game_over:

            return

        self.game_running = True

        self.start_game_loop()

        print("YENI OYUN BASLADI")

    # ========================================================
    # ANA MENÜ
    # ========================================================

    def go_menu(self, instance):

        self.stop_game_loop()

        if self.burn_clock is not None:

            try:
                self.burn_clock.cancel()
            except:
                pass

            self.burn_clock = None

        self.game_running = False

        self.app.show_menu()

    # ========================================================
    # OYUN DÖNGÜSÜ
    # ========================================================

    def update(self, dt):

        if not self.game_running:
            return

        if self.game_over:
            return

        if self.burning:
            return

        self.anim_time += dt

        # ----------------------------------------------------
        # SİNEK FİZİĞİ
        # ----------------------------------------------------

        self.velocity_y += self.gravity

        self.fly_y += self.velocity_y

        if self.fly_y <= 95:

            self.fly_y = 95

            self.start_burning()

            return

        if self.fly_y >= 620:

            self.fly_y = 620

            self.velocity_y = -2

        self.update_fly_graphics()

        # ----------------------------------------------------
        # ENGEL
        # ----------------------------------------------------

        self.obstacle_x -= (
            self.obstacle_speed
        )

        if self.obstacle_x < -130:

            self.obstacle_x = 430

            self.gap_y = random.randint(
                150,
                380
            )

            if self.level == 1:

                self.gap_height = 215

            elif self.level == 2:

                self.gap_height = 195

            else:

                self.gap_height = 175

        self.update_obstacles()

        # ----------------------------------------------------
        # ÇARPIŞMA
        # ----------------------------------------------------

        if self.check_collision():

            self.start_burning()


# ============================================================
# UYGULAMAYI BAŞLAT
# ============================================================

if __name__ == "__main__":

    FlappySinekApp().run()