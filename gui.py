import tkinter as tk
from tkinter import messagebox
import random as random
import os as os

from config import *
from colours import *
from game import Game
import savegame
import sound
from layout import screen_box, GAP, OUTER, WIDTH, HEIGHT
from widgets import GameButton

TAGLINES = [
    "Can't you even tell green from orange? Tourist!",
    "Mister ecilop! Mister ecilop! They stole our things!",
    "At least it wasn't the Etsikh with Nails...",
    "How can I slow down when you've drunk all the brake fluid!? ",
    "Ku!",
    "Kyu!",
    "Get them! Ku! Get them!"
]

RACE_COLOURS = {
    "potsak": MINT,
    "chatlanin": ORANGE,
    "ecilop": BLUE
}

PANTS_COLOURS = {
    "unranked": GREY,
    "yellow": ACCENT,
    "crimson": RED
}

# decided to use Comic Sans for everything
FONT = "Comic Sans MS"

# this is a label class, it is a common label used throughout the UI.
def label(parent, text, size=11, colour=TEXT, wrap=0, width=0, justify=tk.LEFT):
    # text=text avoids weird bug
    l = tk.Label(parent, text=text, font=(FONT, size), bg=parent.cget("bg"), fg=colour, width=width, justify=justify)
    # need to have label wrap, in the event of overflow:
    if wrap > 0:
        l.config(wraplength=wrap)
    return l

# generalized empty sound which plays on all interactions, so it can be easily replaced
# This allows basically placeholder empty sounds
# func is passed as the button function, so it is played "with sound"
def with_sound(func, name="talk"):
    def run():
        sound.play(name)
        func()
    return run

# this exists because GameButton callbacks take no arguments,
# but sometimes you must know what called this
def run_with(func, value):
    def run():
        func(value)
    return run

# generalized button
# just takes some parameters for easier calling and functionality
def button(parent, text, func):
    return GameButton(
        parent,
        text=text,
        command=with_sound(func),   # passes function into command
        # text and button are used for relevant colour matching
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_ACTIVE, # same with active version, for hovering mouse
        activeforeground=TEXT,
        font=(FONT, 12),
        relief=tk.RAISED,   # most similar to OG Gazillionaire
        bd=2,
        # padding
        padx=GAP,
        pady=GAP
    )

# variant which is a larger button
def big_button(parent, text, func):
    return GameButton(
        parent,
        text=text,
        command=with_sound(func),
        bg=GREEN_BUTTON,
        fg=TEXT,
        activebackground=GREEN_BUTTON_ACTIVE,
        activeforeground=TEXT,
        font=(FONT, 12),
        relief=tk.RAISED,
        bd=2,
        padx=GAP,
        pady=GAP
    )

# loads photo with fallback to some placeholder (used planet_desert)
# zoom parameter is left so you can zoom in for more customization
def load_photo(name, zoom=1):
    # sprites exported as PNGs, so it will only use .png extension
    # probably unsafe, but it's effective for what I'm doing here
    path = os.path.join(SPRITE_FOLDER, name + ".png")

    # added this as a safety check which produces the placeholder
    if not os.path.exists(path):
        name = "planet_desert"
        path = os.path.join(SPRITE_FOLDER, name + ".png")

    # loads photo
    pic = tk.PhotoImage(file=path)
    # zoom mod
    if zoom > 1:
        pic = pic.zoom(zoom)
    return pic

# same thing but small, basically, just subsample the image so it's exactly half
# idea found on StackOverflow
def small_photo(name):
    return load_photo(name, 1).subsample(2)

# helper for loading planets
def planet_sprite(planet_id):
    return "planet_" + PLANETS[planet_id]["sprite"]

# money format helper. just rounds money to nearest int
def money(value):
    return format(int(value), ",")

# helper to basically mimic UI and turn True/False in "yes"/"no"
def yes_no(value):
    if value:
        return "yes"
    return "no"

# state of your self care. basically used to represent care state as words for UI
# didn't really allocate much time to the self care mechanic
def care_word(care):
    if care >= 80:
        return "fine"
    if care >= 50:
        return "tired"
    if care >= 20:
        return "sick"
    return "dying"

# converting box into title bar
def title_box(box, text):
    # generally same as label to match Gazillionaire vibe
    box.frame.config(bg=PANEL_2, bd=2, relief=tk.RAISED)
    l = label(box.frame, text, 20, TEXT)    # creating label

    # this is basically greedy scaling, where expand uses all available space from parent
    # tk.BOTH is like tk.X and tk.Y in both... dropping this here for future reference
    l.pack(fill=tk.BOTH, expand=True)

# converting box to panel and return inset box within it
def panel(box, bg=PANEL):
    # pretty obvious, just sets background to bg, and pads it
    return box.panel(bg).pad(GAP)

# basically just convenience label helper, returns formatted widget
# discovered you can just use strings instead of tk.W or whatever
def put_label(box, text, size=11, colour=TEXT, wrap=0, anchor="w"):
    l = label(box.frame, text, size, colour, wrap=wrap)
    # config is not configured to use default anchor, so it is called here
    # technically, could modify default, but... who cares
    l.config(anchor=anchor)
    l.pack(fill=tk.BOTH, expand=True)
    return l

# basically easy helper to add NW wrapped paragraph, or like, body text
def put_text(box, text, size=11, colour=TEXT):
    # pretty obvious, just takes inheritable properties, and wraps.
    return put_label(box, text, size, colour, wrap=box.w - 20, anchor="nw")

# determines which button to put in a given location
# there's only 2 colors in standard for UI coherency. This is a convenience helper
def put_button(box, text, func, green=False):
    if green:
        btn = big_button(box.frame, text, func)
    else:
        btn = button(box.frame, text, func)
    btn.pack(fill=tk.BOTH, expand=True)
    return btn

# put_button but with custom colors outside of the 2
def put_colour_button(box, text, func, colour):
    # it creates buttons identical to other ones, just custom colour property
    btn = GameButton(
        box.frame,
        text=text,
        command=with_sound(func),
        bg=colour,
        fg=BG,
        activebackground=colour,
        activeforeground=BG,
        font=(FONT, 12),
        relief=tk.RAISED,
        bd=2,
        padx=GAP,
        pady=GAP
    )
    btn.pack(fill=tk.BOTH, expand=True)
    return btn

# puts image in label... helper
def put_image(box, name, zoom=1):
    # calls photo with properties
    pic = load_photo(name, zoom)
    box.frame.photo = pic
    l = tk.Label(box.frame, image=pic, bg=box.frame["bg"])
    l.pack(fill=tk.BOTH, expand=True)
    return l

# entry helper
def put_entry(box, width=12):
    # adding padding ahead of time
    inner = box.pad(GAP)
    e = tk.Entry(inner.frame, width=width, font=(FONT, 12), bg=PANEL, fg=TEXT, insertbackground=TEXT)
    e.pack(fill=tk.BOTH, expand=True)
    return e

# listbox helper
def put_listbox(box):
    inner = box.pad(GAP)
    lb = tk.Listbox(inner.frame, bg=PANEL, fg=TEXT, font=(FONT, 12), selectbackground=PANEL_2)
    lb.pack(fill=tk.BOTH, expand=True)
    return lb

# same idea as put_button but with menu context
def put_menu_button(box, text, image_name, func):
    pic = small_photo(image_name)
    box.frame.photo = pic
    button = GameButton(
        box.frame,
        text=text,
        image=pic,
        compound=tk.TOP,
        command=with_sound(func),
        bg=BUTTON,
        fg=TEXT,
        activebackground=BUTTON_ACTIVE,
        activeforeground=TEXT,
        font=(FONT, 11),
        relief=tk.RAISED,
        bd=2
    )
    button.pack(fill=tk.BOTH, expand=True)
    return button

# same as put_button but for action specific
def put_action_button(box, text, func):
    btn = GameButton(
        box.frame,
        text=text,
        command=with_sound(func),
        anchor="w", # anchored to west
        bg=GREEN_BUTTON,
        fg=TEXT,
        activebackground=GREEN_BUTTON_ACTIVE,
        activeforeground=TEXT,
        font=(FONT, 11),
        relief=tk.RAISED,
        bd=2,
        padx=OUTER, # added because of alignment difference
        pady=GAP
    )
    btn.pack(fill=tk.BOTH, expand=True)
    return btn

# helper for stat box for dashboard
def put_stat_box(box, title):
    inner = panel(box, MONEY_BOX)
    title_box_part, value_box = inner.column([1, 2])
    put_label(title_box_part, title, 9, DIM)
    value = put_label(value_box, "0", 14, TEXT)
    return value

# creates footer
# equal width navigation buttons
def footer(box, items):
    parts = box.row([1] * len(items))
    for i in range(len(items)):
        item = items[i]
        text = item[0]
        command = item[1]
        green = False
        if len(item) == 3:
            green = item[2]
        put_button(parts[i], text, command, green)


# message bar helper. layout jumps around if not built on empty
def message_bar(box):
    inner = panel(box, PANEL)
    wrap = box.w - 20
    return put_label(inner, "", 10, RED, wrap=wrap, anchor="nw")


# draws the fuel/self care gauge
def paint_gauge(canvas, ratio, vertical):
    # prevents weird bug when loading
    w = canvas.winfo_width()
    h = canvas.winfo_height()
    if w < 20 or h < 20:
        return

    # green when high, yellow in middle, red when low
    if ratio > 0.5:
        colour = GREEN
    elif ratio > 0.2:
        colour = ACCENT
    else:
        colour = RED

    canvas.delete("all")
    # track and inner background
    canvas.create_rectangle(2, 2, w - 2, h - 2, fill=BG, outline=DIM)
    canvas.create_rectangle(4, 4, w - 4, h - 4, fill=PANEL, outline="")

    if vertical:
        fill = int((h - 8) * ratio)
        canvas.create_rectangle(4, h - 4 - fill, w - 4, h - 4, fill=colour, outline="")
        for i in range(1, 10):
            y = 4 + (h - 8) * i // 10
            canvas.create_line(4, y, w - 4, y, fill=BG)
    else:
        fill = int((w - 8) * ratio)
        canvas.create_rectangle(4, 4, 4 + fill, h - 4, fill=colour, outline="")
        for i in range(1, 10):
            x = 4 + (w - 8) * i // 10
            canvas.create_line(x, 4, x, h - 4, fill=BG)


# bank/loan/taxes/insurance layout
# basically just money stuff, but it was intended to be generalized
def form_base(screen, image_name, title, amount=True):
    root = screen_box(screen)
    head, rest = root.top(50)
    title_box(head, title)

    left, right = rest.row([3, 7])
    left_inner = panel(left, PANEL)
    image_box, summary_box = left_inner.top(270)
    put_image(image_box, image_name, 4)
    screen.left_info = put_text(summary_box, "", 11, TEXT)

    # need to cut from the bottom up
    message_box, rest = right.bottom(60)
    back_box, rest = rest.bottom(50)
    buttons_box, rest = rest.bottom(50)

    # amount row can be skipped
    entry_box = None
    if amount:
        entry_row, rest = rest.bottom(50)
        entry_label, entry_box = entry_row.row([1, 7])
        put_label(entry_label, "Amount", 12, TEXT)

    info_panel = panel(rest, PANEL)
    screen.info = put_text(info_panel, "", 12, TEXT)

    screen.message = message_bar(message_box)

    return entry_box, buttons_box, back_box


# main app class
class App():
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(TITLE)
        self.root.geometry(str(WIDTH) + "x" + str(HEIGHT))
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        # current screen
        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.current = None
        self.game = None
        self.log = []

        # close button asks first
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.show(MenuFrame)

    def run(self):
        self.root.mainloop()

    def show(self, frame_class, *args):
        # destroy old screen first
        if self.current is not None:
            self.current.destroy()
        # pass app and args to the screen
        self.current = frame_class(self.container, self, *args)
        self.current.pack(fill=tk.BOTH, expand=True)

        # default to game music if screen has none
        music = getattr(frame_class, "music", "game")
        if music is not None:
            sound.play_music(music)

    def new_game(self, race_id, pants_id):
        self.game = Game(race_id, pants_id)
        # need to copy or log and game share the list
        self.log = list(self.game.news)
        self.show(IntroFrame)

    def show_dashboard(self):
        self.show(DashboardFrame)

    # trim log to last 40
    def add_log(self, messages):
        for message in messages:
            self.log.append(message)
        if len(self.log) > 40:
            self.log = self.log[-40:]

    # ask first if a game is running
    def quit(self):
        if self.game is not None and self.game.ending is None:
            if not messagebox.askyesno("Quit", "Quit the game? Unsaved progress will be lost."):
                return
        sound.stop_music()
        self.root.destroy()

# main menu
class MenuFrame(tk.Frame):
    # set music
    music = "menu"

    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, TITLE)

        left, right = rest.row([3, 7])
        left_inner = panel(left, PANEL)
        image_box, caption_box = left_inner.top(300)
        put_image(image_box, "planet_desert", 4)
        put_label(caption_box, "Pluke, 215 in tenture.\n\nThe sand is fine. The food is fine.", 12, ACCENT, wrap=240, anchor="nw")

        # centre the menu vertically
        group = right.pad(GAP).middle(320)
        subtitle_box, rest = group.top(30)
        put_label(subtitle_box, SUBTITLE, 12, TEXT)
        tagline_box, rest = rest.top(50)
        # random tagline
        put_label(tagline_box, random.choice(TAGLINES), 10, RED, wrap=900)

        # 4 options adjusted to be equal
        menu_box, rest = rest.top(4 * 50 + 3 * GAP)
        menu_rows = menu_box.column([1] * 4)
        put_button(menu_rows[0], "New game", self.new_game)
        put_button(menu_rows[1], "Load", self.load_game)
        put_button(menu_rows[2], "Help", self.help)
        put_button(menu_rows[3], "Quit", app.quit)

    def new_game(self):
        self.app.show(ClassFrame)

    def load_game(self):
        self.app.show(LoadFrame)

    def help(self):
        self.app.show(HelpFrame)

# help screen
class HelpFrame(tk.Frame):
    music = None

    def __init__(self, parent, app, back=None):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app

        # default back to menu
        if back is None:
            back = MenuFrame
        self.back = back

        # rules text
        text = (
            "You are on Pluke. Pluke is 215 in the tenture, in the spiral of Kin Dza Dza. There is sun and there is sand. You have a pepelats and a debt. You have thirty days. The guy is in the Etsikh. The Etsikh is a box for prisoners. He says the food is fine. He is lying.\n\n"
            "MARKET\n"
            "Buy low. Sell high. The planet has stock. When you buy, the price goes up. When you sell, the price goes down. Stock comes back a little every day. The market does not care about you.\n\n"
            "TRAVEL\n"
            "Click the planet picture. Or click the Journey button. The pepelats burns fuel. Every travel uses one day. Every wait uses one day. The days do not come back.\n\n"
            "MONEY\n"
            "Money is chatl. The bank keeps savings and gives loans. The guy's loan grows every day. If it gets too high, the Ecilop arrest you. They will say it is a report.\n\n"
            "SELF CARE\n"
            "Self care drops every day. Eat and rest. If it reaches zero, you die. The doctor says it is normal. The doctor is not from here.\n\n"
            "THE GOAL\n"
            "The Gravitsappa is on Chatlan. It costs " + money(GOAL_PRICE) + " chatl. Pay the guy and buy your own ship. Use the Gravitsappa. There is also a secret ending. Five million chatl. The king ending. Do not ask the king what he does. He is you. The locals call matches ktse. Do not say it too loudly."
        )

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "How to live on Pluke")
        buttons, rest = rest.bottom(50)
        body = panel(rest, PANEL)
        put_text(body, text, 11, TEXT)
        put_button(buttons, "Back", self.go_back)

    def go_back(self):
        self.app.show(self.back)

# event screen for intro/travel/explore
class EventFrame(tk.Frame):
    def __init__(self, parent, app, image_name, title, text, buttons):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        # placeholder sound on open
        sound.play("talk")

        root = screen_box(self)
        buttons_box, rest = root.bottom(50)
        left, right = rest.row([3, 7])
        left_inner = panel(left, PANEL)
        put_image(left_inner, image_name, 4)

        title_part, text_part = right.top(60)
        put_label(title_part, title, 24, ACCENT)
        text_panel = panel(text_part, PANEL)
        put_text(text_panel, text, 13, TEXT)

        # equal width green buttons
        button_parts = buttons_box.row([1] * len(buttons))
        for i in range(len(buttons)):
            put_button(button_parts[i], buttons[i][0], buttons[i][1], True)


# race and pants picker
class ClassFrame(tk.Frame):
    music = "menu"

    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.race_id = "potsak"
        self.pants_id = "unranked"
        self.race_buttons = {}
        self.pants_buttons = {}

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, TITLE)

        subtitle, rest = rest.top(60)
        put_label(subtitle, "Choose your class and your starting pants\nUnranked Potsak is the hard mode. Better choices only make it easier.", 12, DIM)

        buttons, rest = rest.bottom(50)
        info, rest = rest.bottom(160)

        left, right = rest.row([1, 1])
        left_inner = panel(left, PANEL)
        race_head, race_list = left_inner.top(40)
        put_label(race_head, "Race", 14, ACCENT)
        race_rows = race_list.column([1] * len(RACE_IDS))
        for i in range(len(RACE_IDS)):
            race_id = RACE_IDS[i]
            func = run_with(self.pick_race, race_id)
            item = put_colour_button(race_rows[i], RACES[race_id]["name"], func, RACE_COLOURS[race_id])
            self.race_buttons[race_id] = item

        right_inner = panel(right, PANEL)
        pants_head, pants_list = right_inner.top(40)
        put_label(pants_head, "Pants", 14, ACCENT)
        pants_rows = pants_list.column([1] * len(PANTS_IDS))
        # same for pants
        for i in range(len(PANTS_IDS)):
            pants_id = PANTS_IDS[i]
            func = run_with(self.pick_pants, pants_id)
            item = put_colour_button(pants_rows[i], PANTS[pants_id]["name"], func, PANTS_COLOURS[pants_id])
            self.pants_buttons[pants_id] = item

        info_inner = panel(info, PANEL)
        # filled in refresh_info
        self.info = put_text(info_inner, "", 11, TEXT)

        footer(buttons, [("Continue", self.start, True), ("Back", self.back)])

        self.refresh_info()

    def pick_race(self, race_id):
        self.race_id = race_id
        self.refresh_info()

    def pick_pants(self, pants_id):
        self.pants_id = pants_id
        self.refresh_info()

    def refresh_info(self):
        # bold the selected one
        for race_id in self.race_buttons:
            if race_id == self.race_id:
                self.race_buttons[race_id].config(relief=tk.SUNKEN, bd=2, font=(FONT, 12, "bold"))
            else:
                self.race_buttons[race_id].config(relief=tk.RAISED, bd=2, font=(FONT, 12))

        for pants_id in self.pants_buttons:
            if pants_id == self.pants_id:
                self.pants_buttons[pants_id].config(relief=tk.SUNKEN, bd=2, font=(FONT, 12, "bold"))
            else:
                self.pants_buttons[pants_id].config(relief=tk.RAISED, bd=2, font=(FONT, 12))

        race = RACES[self.race_id]
        pants = PANTS[self.pants_id]
        cash = START_CASH + race["cash"] + pants["cash"]
        interest = LOAN_INTEREST + race["interest"] + pants["interest"]
        # minimum 20
        if interest < 20:
            interest = 20

        # preview starting cash and interest
        text = (
            race["description"] + "\n"
            + pants["description"] + "\n\n"
            + "Starting chatl: " + money(cash)
            + "   Loan interest: " + str(interest) + " chatl per day"
        )
        self.info.config(text=text)

    def start(self):
        self.app.new_game(self.race_id, self.pants_id)

    def back(self):
        self.app.show(MenuFrame)


# intro screen
class IntroFrame(EventFrame):
    def __init__(self, parent, app):
        player = app.game.player

        # loan text
        text = (
            "A man in a heavy coat stops you at the port. He says he is going to the Etsikh for thirty days. He says the food is fine. You do not believe him. He lends you his pepelats anyway.\n\n"
            "You owe him " + money(player.debt) + " chatl. The debt grows by "
            + str(player.interest) + " every day. Pluke is 215 in the tenture, in the spiral of Kin Dza Dza. You are here. He is in the box. The box is for prisoners.\n\n"
            "You are a " + player.race_name + " in " + player.pants_name + " pants. The pants do not help.\n\n"
            "Buy low and sell high. Pay the guy. A Gravitsappa on Chatlan might take you home. The dealer says it costs half a match. Do not ask about the other half."
        )

        EventFrame.__init__(
            self,
            parent,
            app,
            "character_smuggler",
            "The Loan",
            text,
            [("Take Pepelats", app.show_dashboard)]
        )


# main game dashboard
class DashboardFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.planet_photo = None

        root = screen_box(self)
        left, center, right = root.row([3, 6, 2])

        left_inner = panel(left, PANEL)
        planet_box, rest = left_inner.top(280)
        planet_footer, image_box = planet_box.bottom(70)
        name_box, journey_box = planet_footer.top(32)
        self.planet_image = put_image(image_box, planet_sprite(self.game.planet), 3)
        self.planet_name = put_label(name_box, "", 14, ACCENT)
        self.journey_button = put_button(journey_box, "Journey", self.open_planets)

        # 4 money boxes
        bank_buttons, money_area = rest.bottom(50)
        money_boxes = money_area.column([1] * 4)
        self.money_value = put_stat_box(money_boxes[0], "Money")
        self.bank_value = put_stat_box(money_boxes[1], "Bank")
        self.guy_value = put_stat_box(money_boxes[2], "The Guy")
        self.bankloan_value = put_stat_box(money_boxes[3], "Bank Loan")

        bank_parts = bank_buttons.row([1] * 2)
        put_button(bank_parts[0], "Bank", self.open_bank)
        put_button(bank_parts[1], "Loan", self.open_loan)

        message, rest = center.bottom(60)
        news, rest = rest.bottom(170)
        goal, rest = rest.bottom(50)

        head, rest = rest.top(50)
        title_box(head, TITLE)
        stats, rest = rest.top(45)
        self.stats = put_text(stats, "", 10, TEXT)

        # 3 big buttons
        top_buttons, actions = rest.top(80)
        top_parts = top_buttons.row([1] * 3)
        put_menu_button(top_parts[0], "Market", "planet_terran", self.open_market)
        put_menu_button(top_parts[1], "Supply", "planet_gas", self.open_supply)
        put_menu_button(top_parts[2], "Inventory", "ship_freighter", self.open_inventory)

        # action buttons
        self.action_buttons = {}
        action_list = [
            ("care", "Self care", self.open_care),
            ("taxes", "Taxes owed", self.open_taxes),
            ("insurance", "Insurance", self.open_insurance),
            ("explore", "Explore Pluke", self.open_explore),
            ("ships", "Ship yard", self.open_ships),
            ("save", "Save the game", self.open_save),
            ("wait", "Wait for a day", self.wait)
        ]
        action_rows = actions.column([1] * len(action_list))
        for i in range(len(action_list)):
            key = action_list[i][0]
            text = action_list[i][1]
            func = action_list[i][2]
            self.action_buttons[key] = put_action_button(action_rows[i], text, func)

        self.goal_button = GameButton(
            goal.frame,
            text="Gravitsappa",
            command=with_sound(self.goal),
            bg=ACCENT,
            fg=BG,
            activebackground=ACCENT,
            activeforeground=BG,
            font=(FONT, 12),
            relief=tk.RAISED,
            bd=2
        )
        self.goal_button.pack(fill=tk.BOTH, expand=True)

        self.message = message_bar(message)

        # news box
        news_inner = panel(news, PANEL)
        self.news_box = tk.Text(
            news_inner.frame,
            width=40,
            height=6,
            wrap=tk.WORD,
            bg=PANEL,
            fg=TEXT,
            font=(FONT, 9),
            relief=tk.FLAT,
            bd=0
        )
        self.news_box.pack(fill=tk.BOTH, expand=True)
        self.news_box.bind("<MouseWheel>", self.scroll_news)
        self.news_box.config(state=tk.DISABLED)

        # fuel gauge
        # this is a little janky but it was the best idea I had for a fuel gauge
        quit_box, rest = right.bottom(50)
        help_box, rest = rest.bottom(50)
        fuel_panel = panel(rest, PANEL)
        fuel_head, rest = fuel_panel.top(30)
        put_label(fuel_head, "Fuel", 12, ACCENT, anchor="center")
        refuel_box, rest = rest.bottom(50)
        fuel_cost_box, rest = rest.bottom(20)
        put_label(fuel_cost_box, "3 chatl per unit", 8, DIM, anchor="center")
        fuel_text_box, rest = rest.bottom(25)
        self.fuel_text = put_label(fuel_text_box, "", 10, TEXT, anchor="center")
        canvas_box = rest
        self.fuel_canvas = tk.Canvas(canvas_box.frame, bg=BG, highlightthickness=0)
        self.fuel_canvas.pack(fill=tk.BOTH, expand=True)
        self.fuel_canvas.bind("<Configure>", self.on_fuel_resize)
        put_button(refuel_box, "Refuel", self.refuel)
        put_button(help_box, "Help", self.open_help)
        put_button(quit_box, "Quit", self.quit_game)

        self.refresh()

    def refresh(self):
        planet = PLANETS[self.game.planet]
        player = self.game.player

        # planet
        self.planet_photo = load_photo(planet_sprite(self.game.planet), 3)
        self.planet_image.config(image=self.planet_photo)
        self.planet_name.config(text=planet["name"])
        self.journey_button.config(text="Journey (Leave " + planet["name"] + ")")

        self.stats.config(
            text=(
                "Day " + str(self.game.day) + " of " + str(self.game.max_days)
                + ". Cargo " + str(player.cargo_used()) + " of " + str(player.cargo_capacity)
                + ". The doctor says care is " + str(player.care) + ". Ship: " + player.ship_name + "."
            )
        )

        # last 4 news
        self.news_box.config(state=tk.NORMAL)
        self.news_box.delete("1.0", tk.END)
        for line in self.game.news[-4:]:
            self.news_box.insert(tk.END, line + "\n")
        self.news_box.see(tk.END)
        self.news_box.config(state=tk.DISABLED)

        # money
        self.money_value.config(text=money(player.cash) + " chatl")
        self.bank_value.config(text=money(player.bank) + " chatl")
        self.guy_value.config(text=money(player.debt) + " chatl")
        self.bankloan_value.config(text=money(player.bank_loan) + " chatl")

        self.action_buttons["care"].config(
            text="Self care: " + str(player.care) + ". The doctor says " + care_word(player.care) + "."
        )
        self.action_buttons["taxes"].config(text="Taxes owed: " + money(player.taxes) + ". The tax man is writing.")
        if player.insurance:
            insurance_text = "active. The droid says you are covered"
        else:
            insurance_text = "none. The droid is not here"
        self.action_buttons["insurance"].config(text="Insurance: " + insurance_text)

        self.draw_fuel()
        self.fuel_text.config(text=str(player.fuel) + " / " + str(MAX_FUEL))

        # goal button
        if player.has_gravitsappa:
            self.goal_button.config(text="Use Gravitsappa", state=tk.NORMAL, bg=ACCENT, fg=BG)
        elif self.game.planet == GOAL_PLANET:
            self.goal_button.config(text="Buy Gravitsappa (" + money(GOAL_PRICE) + ")", state=tk.NORMAL, bg=ACCENT, fg=BG)
        else:
            self.goal_button.config(text="Gravitsappa on " + PLANETS[GOAL_PLANET]["name"], state=tk.DISABLED, bg=BUTTON, fg=DIM)

        # default message
        if self.message.cget("text") == "":
            self.message.config(text="The port is quiet. A Potsak is watching. He says the food is fine.", fg=DIM)

    def scroll_news(self, event):
        self.news_box.yview_scroll(int(-event.delta / 120), "units")

    def on_fuel_resize(self, event):
        self.draw_fuel()

    def draw_fuel(self):
        paint_gauge(self.fuel_canvas, self.game.player.fuel / MAX_FUEL, True)

    def report(self, messages):
        self.app.add_log(messages)
        # show ending first
        if self.game.ending is not None:
            self.app.show(EndingFrame)
            return

        if self.game.last_event is not None:
            sprite = self.game.last_event["sprite"]
            title = self.game.last_event["title"]
        else:
            sprite = planet_sprite(self.game.planet)
            title = "Port report"

        text = "\n".join(messages)
        self.app.show(EventFrame, sprite, title, text, [("Continue", self.app.show_dashboard)])

    def wait(self):
        ok, messages = self.game.wait()
        self.report(messages)

    def refuel(self):
        ok, messages = self.game.refuel()
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def goal(self):
        player = self.game.player
        if player.has_gravitsappa:
            ok, messages = self.game.use_gravitsappa()
            self.app.add_log(messages)
            if self.game.ending is not None:
                self.app.show(EndingFrame)
            else:
                self.message.config(text=" ".join(messages), fg=ACCENT)
        else:
            ok, messages = self.game.buy_gravitsappa()
            self.app.add_log(messages)
            if ok:
                self.message.config(text=" ".join(messages), fg=GREEN)
            else:
                self.message.config(text=" ".join(messages), fg=RED)
            self.refresh()

    def open_planets(self):
        self.app.show(PlanetFrame)

    def open_market(self):
        self.app.show(MarketFrame)

    def open_supply(self):
        self.app.show(SupplyFrame)

    def open_inventory(self):
        self.app.show(InventoryFrame)

    def open_bank(self):
        self.app.show(BankFrame)

    def open_loan(self):
        self.app.show(LoanFrame)

    def open_care(self):
        self.app.show(CareFrame)

    def open_taxes(self):
        self.app.show(TaxesFrame)

    def open_insurance(self):
        self.app.show(InsuranceFrame)

    def open_explore(self):
        text = self.game.explore()
        self.app.show(ExploreFrame, text)

    def open_ships(self):
        self.app.show(ShipFrame)

    def open_save(self):
        self.app.show(SaveFrame)

    def open_help(self):
        self.app.show(HelpFrame, DashboardFrame)

    def quit_game(self):
        if messagebox.askyesno("Quit", "Return to the main menu? Unsaved progress will be lost."):
            self.app.show(MenuFrame)


# travel screen
class PlanetFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.selected = self.game.planet
        self.buttons = {}

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Choose a planet")
        subtitle, rest = rest.top(30)
        put_label(subtitle, "Click a planet. Traveling requires fuel!", 11, DIM)

        buttons, rest = rest.bottom(50)
        info, rest = rest.bottom(90)

        # 3x2 grid
        rows = rest.column([1] * 2)
        for r in range(2):
            cells = rows[r].row([1] * 3)
            for c in range(3):
                index = r * 3 + c
                if index < len(PLANET_IDS):
                    planet_id = PLANET_IDS[index]
                    cell = panel(cells[c], PANEL)
                    labels, image_box = cell.bottom(64)
                    name_box, fuel_box = labels.column([1] * 2)
                    pic = load_photo(planet_sprite(planet_id), 2)
                    cells[c].frame.photo = pic
                    planet_button = GameButton(
                        image_box.frame,
                        image=pic,
                        command=run_with(self.select, planet_id),
                        bg=PANEL,
                        activebackground=PANEL_2,
                        relief=tk.RAISED,
                        bd=2
                    )
                    planet_button.pack(fill=tk.BOTH, expand=True)
                    self.buttons[planet_id] = planet_button
                    put_label(name_box, PLANETS[planet_id]["name"], 12, TEXT, anchor="center")
                    put_label(fuel_box, "fuel " + str(PLANETS[planet_id]["fuel"]), 10, DIM, anchor="center")

        info_inner = panel(info, PANEL)
        self.info = put_text(info_inner, "", 11, TEXT)

        footer(buttons, [("Continue", self.cont, True), ("Back", self.back)])

        self.select(self.selected)

    def select(self, planet_id):
        # placeholder sound
        sound.play("talk")
        self.selected = planet_id
        # highlight selected
        for p in self.buttons:
            if p == planet_id:
                self.buttons[p].config(relief=tk.SUNKEN, bd=2, bg=PANEL_2)
            else:
                self.buttons[p].config(relief=tk.RAISED, bd=2, bg=PANEL)

        planet = PLANETS[planet_id]
        text = planet["description"] + " Travel fuel: " + str(planet["fuel"]) + "."
        if planet_id == self.game.planet:
            text += " You are here. The Potsak says it is a good day."
        self.info.config(text=text)

    def cont(self):
        # already here
        if self.selected == self.game.planet:
            self.info.config(text="You are already on " + PLANETS[self.selected]["name"] + ". The pepelats says it knows.")
            return

        ok, messages = self.game.travel(self.selected)
        if not ok:
            self.info.config(text=" ".join(messages))
            return

        self.app.add_log(messages)
        # show ending first
        if self.game.ending is not None:
            self.app.show(EndingFrame)
            return

        if self.game.last_event is not None:
            sprite = self.game.last_event["sprite"]
            title = self.game.last_event["title"]
        else:
            sprite = planet_sprite(self.game.planet)
            title = "Arrival on " + PLANETS[self.game.planet]["name"]

        text = "\n".join(messages)
        self.app.show(EventFrame, sprite, title, text, [("Continue", self.app.show_dashboard)])

    def back(self):
        self.app.show(DashboardFrame)


# market screen
class MarketFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.selected = GOOD_IDS[0]
        self.value_labels = {}
        self.good_buttons = {}

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Market - " + PLANETS[self.game.planet]["name"])

        status, rest = rest.top(30)
        self.cargo_label = put_label(status, "", 11, TEXT)

        message, rest = rest.bottom(60)
        self.message = message_bar(message)

        nav, rest = rest.bottom(50)
        input_box, rest = rest.bottom(50)
        selected, rest = rest.bottom(60)

        table = rest
        table_inner = panel(table, PANEL)
        header, rows = table_inner.top(30)

        # 6 columns
        header_cells = header.row([3, 1, 1, 1, 1, 1])
        headers = ["Good", "On ship", "On planet", "Paid", "Price", "Typical"]
        for i in range(len(headers)):
            put_label(header_cells[i], headers[i], 11, ACCENT, anchor="w" if i == 0 else "e")

        rows_list = rows.column([1] * len(GOOD_IDS))
        for i in range(len(GOOD_IDS)):
            good_id = GOOD_IDS[i]
            cells = rows_list[i].row([3, 1, 1, 1, 1, 1])
            good_button = GameButton(
                cells[0].frame,
                text=GOODS[good_id]["name"],
                command=run_with(self.select, good_id),
                anchor="w",
                bg=BUTTON,
                fg=TEXT,
                activebackground=BUTTON_ACTIVE,
                activeforeground=TEXT,
                font=(FONT, 11),
                relief=tk.RAISED,
                bd=2
            )
            good_button.pack(fill=tk.BOTH, expand=True)
            self.good_buttons[good_id] = good_button

            # value labels
            self.value_labels[good_id] = []
            for c in range(1, 6):
                self.value_labels[good_id].append(put_label(cells[c], "", 11, TEXT, anchor="e"))

        self.selected_label = put_text(selected, "", 11, ACCENT)

        # amount row
        input_parts = input_box.row([2, 2, 3, 3, 3, 3])
        put_label(input_parts[0], "Amount:", 11, TEXT)
        self.entry = put_entry(input_parts[1])
        put_button(input_parts[2], "Buy", self.buy, True)
        put_button(input_parts[3], "Buy MAX", self.buy_max, True)
        put_button(input_parts[4], "Sell", self.sell, True)
        put_button(input_parts[5], "Sell MAX", self.sell_max, True)

        footer(nav, [("Supply", self.open_supply), ("Help", self.open_help), ("Back", self.back)])

        self.select(self.selected)
        self.refresh()

    def select(self, good_id):
        # placeholder sound
        sound.play("talk")
        self.selected = good_id
        # highlight selected
        for g in self.good_buttons:
            if g == good_id:
                self.good_buttons[g].config(relief=tk.SUNKEN, bd=2, bg=PANEL_2)
            else:
                self.good_buttons[g].config(relief=tk.RAISED, bd=2, bg=BUTTON)
        self.selected_label.config(text=GOODS[good_id]["description"])

    def refresh(self):
        planet = self.game.planet
        player = self.game.player

        # cargo and cash
        self.cargo_label.config(
            text=(
                "Cargo " + str(player.cargo_used()) + " of " + str(player.cargo_capacity)
                + ". Cash " + money(player.cash)
                + ". Taxes " + money(player.taxes) + "."
            )
        )

        # table values
        for good_id in GOOD_IDS:
            values = self.value_labels[good_id]
            values[0].config(text=str(player.owned(good_id)))
            values[1].config(text=str(self.game.market.stock[planet][good_id]))

            paid = player.average_paid(good_id)
            if paid > 0:
                values[2].config(text=str(paid))
            else:
                values[2].config(text="-")

            values[3].config(text=str(self.game.price(good_id)))

            low, high = self.game.market.typical(planet, good_id)
            values[4].config(text=str(low) + " to " + str(high))

    def read_amount(self):
        text = self.entry.get().strip()
        if text == "":
            self.message.config(text="Enter an amount first. The trader is waiting.", fg=RED)
            return None
        try:
            amount = int(text)
        except:
            self.message.config(text="Amount must be a whole number. The trader says it slowly.", fg=RED)
            return None
        if amount <= 0:
            self.message.config(text="Amount must be positive. Zero is not an amount. It is a zero.", fg=RED)
            return None
        return amount

    def show_result(self, ok, messages):
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()
        # show ending first
        if self.game.ending is not None:
            self.app.show(EndingFrame)

    def buy(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.buy(self.selected, amount)
        self.show_result(ok, messages)

    def buy_max(self):
        amount = self.game.max_buy(self.selected)
        if amount <= 0:
            self.message.config(text="You cannot afford any of that. The trader says he can wait.", fg=RED)
            return
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(amount))
        ok, messages = self.game.buy(self.selected, amount)
        self.show_result(ok, messages)

    def sell(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.sell(self.selected, amount)
        self.show_result(ok, messages)

    def sell_max(self):
        amount = self.game.max_sell(self.selected)
        if amount <= 0:
            self.message.config(text="You do not own any of that. The trader says that is a shame.", fg=RED)
            return
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(amount))
        ok, messages = self.game.sell(self.selected, amount)
        self.show_result(ok, messages)

    def open_supply(self):
        self.app.show(SupplyFrame)

    def open_help(self):
        self.app.show(HelpFrame, MarketFrame)

    def back(self):
        self.app.show(DashboardFrame)


# supply table
class SupplyFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Supply by planet")
        subtitle, rest = rest.top(30)
        put_label(subtitle, "Supply. 100% is the cap. When a number is low, the price is high. The Potsak will explain this for an hour.", 11, DIM, wrap=900)

        buttons, rest = rest.bottom(50)
        table = rest
        table_inner = panel(table, PANEL)
        header, rows = table_inner.top(30)

        # good, planets and global
        header_cells = header.row([2] + [1] * len(PLANET_IDS) + [1])
        put_label(header_cells[0], "Good", 11, ACCENT)
        for i in range(len(PLANET_IDS)):
            put_label(header_cells[i + 1], PLANETS[PLANET_IDS[i]]["name"], 10, ACCENT, anchor="center")
        put_label(header_cells[len(PLANET_IDS) + 1], "Global", 10, ACCENT, anchor="center")

        rows_list = rows.column([1] * len(GOOD_IDS))
        for r in range(len(GOOD_IDS)):
            good_id = GOOD_IDS[r]
            cells = rows_list[r].row([2] + [1] * len(PLANET_IDS) + [1])
            put_label(cells[0], GOODS[good_id]["name"], 11, TEXT)
            # percent for each planet
            for c in range(len(PLANET_IDS)):
                percent = self.game.market.percent(PLANET_IDS[c], good_id)
                put_label(cells[c + 1], str(percent) + "%", 11, TEXT, anchor="center")
            # global average
            global_percent = self.game.market.global_percent(good_id)
            put_label(cells[len(PLANET_IDS) + 1], str(global_percent) + "%", 11, ACCENT, anchor="center")

        footer(buttons, [
            ("Market", self.open_market),
            ("Help", self.open_help),
            ("Back", self.back)
        ])

    def open_market(self):
        self.app.show(MarketFrame)

    def open_help(self):
        self.app.show(HelpFrame, SupplyFrame)

    def back(self):
        self.app.show(DashboardFrame)


# inventory screen
class InventoryFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.player = self.game.player

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Inventory")
        status, rest = rest.top(30)
        self.cargo_label = put_label(status, "", 11, TEXT)

        buttons, rest = rest.bottom(50)
        table = rest
        table_inner = panel(table, PANEL)
        header, rows = table_inner.top(30)

        # 6 columns
        header_cells = header.row([3, 1, 1, 1, 1, 1])
        headers = ["Good", "Amount", "Paid", "Market", "Value", "Profit"]
        for i in range(len(headers)):
            put_label(header_cells[i], headers[i], 11, ACCENT, anchor="w" if i == 0 else "center")

        # only owned goods
        owned = []
        for good_id in GOOD_IDS:
            if self.player.owned(good_id) > 0:
                owned.append(good_id)

        # empty hold
        if not owned:
            put_label(rows, "The hold is empty. A Potsak looks in and says it is a nice hold. It is empty.", 11, DIM, wrap=900, anchor="nw")
        else:
            rows_list = rows.column([1] * len(owned))
            for r in range(len(owned)):
                good_id = owned[r]
                amount = self.player.owned(good_id)
                paid = self.player.average_paid(good_id)
                price = self.game.price(good_id)
                value = amount * price
                profit = value - amount * paid
                cells = rows_list[r].row([3, 1, 1, 1, 1, 1])
                put_label(cells[0], GOODS[good_id]["name"], 11, TEXT)
                put_label(cells[1], str(amount), 11, TEXT, anchor="center")
                put_label(cells[2], str(paid), 11, TEXT, anchor="center")
                put_label(cells[3], str(price), 11, TEXT, anchor="center")
                put_label(cells[4], str(value), 11, TEXT, anchor="center")
                # profit colour
                if profit >= 0:
                    profit_colour = GREEN
                else:
                    profit_colour = RED
                put_label(cells[5], str(profit), 11, profit_colour, anchor="center")

        # cargo total
        self.cargo_label.config(
            text="Cargo " + str(self.player.cargo_used()) + " of " + str(self.player.cargo_capacity) + "."
        )

        footer(buttons, [
            ("Market", self.open_market),
            ("Help", self.open_help),
            ("Back", self.back)
        ])

    def open_market(self):
        self.app.show(MarketFrame)

    def open_help(self):
        self.app.show(HelpFrame, InventoryFrame)

    def back(self):
        self.app.show(DashboardFrame)


# bank screen
class BankFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        # placeholder sound
        sound.play("talk")

        entry_box, buttons_box, back_box = form_base(self, "character_tycoon", "Bank")
        self.entry = put_entry(entry_box)
        # 4 actions
        footer(buttons_box, [
            ("Deposit", self.deposit, True),
            ("Withdraw", self.withdraw, True),
            ("Borrow", self.borrow, True),
            ("Repay", self.repay, True)
        ])
        put_button(back_box, "Back", self.back)

        self.refresh()

    def refresh(self):
        player = self.game.player
        # banker text
        text = (
            "The banker taps the counter. \"Chatl, chatl!\" He says it twice. He says it is a greeting.\n\n"
            "Money on you: " + money(player.cash) + " chatl. Money in the bank: " + money(player.bank) + " chatl. Bank loan: " + money(player.bank_loan) + " chatl.\n\n"
            "Savings rate: two percent a day. Loan rate: five percent a day. Maximum loan: " + money(BANK_MAX_LOAN) + " chatl. The banker says it is a good deal. The banker has yellow trousers. The banker says the bank is older than the sand. The bank says it is a good bank. The bank says it twice."
        )
        self.info.config(text=text)
        # left info
        self.left_info.config(
            text=(
                "Chatl, chatl!\n\n"
                "Money: " + money(player.cash) + " chatl\n"
                "Bank: " + money(player.bank) + " chatl\n"
                "Bank loan: " + money(player.bank_loan) + " chatl\n\n"
                "Savings: two percent a day\n"
                "Loan: five percent a day"
            )
        )

    def read_amount(self):
        text = self.entry.get().strip()
        if text == "":
            self.message.config(text="Enter an amount. The banker is waiting.", fg=RED)
            return None
        try:
            amount = int(text)
        except:
            self.message.config(text="Amount must be a whole number. The banker writes slowly.", fg=RED)
            return None
        if amount <= 0:
            self.message.config(text="Amount must be positive. Zero is not an amount. It is a zero.", fg=RED)
            return None
        return amount

    def show_result(self, ok, messages):
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def deposit(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.bank_deposit(amount)
        self.show_result(ok, messages)

    def withdraw(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.bank_withdraw(amount)
        self.show_result(ok, messages)

    def borrow(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.bank_borrow(amount)
        self.show_result(ok, messages)

    def repay(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.pay_bank_loan(amount)
        self.show_result(ok, messages)

    def back(self):
        self.app.show(DashboardFrame)


# loan screen
class LoanFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        # placeholder sound
        sound.play("talk")

        entry_box, buttons_box, back_box = form_base(self, "character_smuggler", "Loans")
        self.entry = put_entry(entry_box)
        # 2 actions
        footer(buttons_box, [("Pay guy", self.pay_guy, True), ("Pay bank", self.pay_bank, True)])
        put_button(back_box, "Back", self.back)

        self.refresh()

    def refresh(self):
        player = self.game.player
        # loan text
        if player.debt > 0:
            debt_text = (
                "The guy is in the Etsikh for thirty days. He says the food is fine. "
                "He says the debt is " + money(player.debt) + " chatl. It grows by "
                + str(player.interest) + " every day."
            )
            danger_text = (
                "If it passes " + money(LOAN_LIMIT) + " chatl, the Ecilop arrest you. "
                "They will say it is a report. The Etsikh is a box for prisoners."
            )
            growth_text = str(player.interest) + " a day"
        else:
            debt_text = (
                "The guy is paid. He is still in the Etsikh. He says the food is fine. "
                "He says you are a good one. He says it from the box. You do not believe him."
            )
            danger_text = (
                "The Etsikh is a box for prisoners. The guy is still in it. "
                "He says the food is fine."
            )
            growth_text = "none"

        if player.bank_loan > 0:
            bank_text = (
                "Bank loan: " + money(player.bank_loan) + " chatl. "
                "The bank charges five percent a day. The bank says this is normal."
            )
        else:
            bank_text = (
                "You do not owe the bank anything. The banker says that is a good loan. "
                "He says it with yellow trousers."
            )

        text = (
            debt_text + "\n\n" + danger_text + "\n\n" + bank_text +
            " Money on you: " + money(player.cash) + " chatl. "
            "The guy says he is not a bad guy. He says it from the box. You do not believe him."
        )
        self.info.config(text=text)
        # left info
        self.left_info.config(
            text=(
                "The Guy\n\n"
                "Debt: " + money(player.debt) + " chatl\n"
                "Growth: " + growth_text + "\n"
                "Limit: " + money(LOAN_LIMIT) + " chatl\n\n"
                "Bank loan: " + money(player.bank_loan) + " chatl"
            )
        )

    def read_amount(self):
        text = self.entry.get().strip()
        if text == "":
            self.message.config(text="Enter an amount. The guy is waiting.", fg=RED)
            return None
        try:
            amount = int(text)
        except:
            self.message.config(text="Amount must be a whole number. The guy counts slowly.", fg=RED)
            return None
        if amount <= 0:
            self.message.config(text="Amount must be positive. Zero is not an amount. It is a zero.", fg=RED)
            return None
        return amount

    def show_result(self, ok, messages):
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def pay_guy(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.pay_debt(amount)
        self.show_result(ok, messages)

    def pay_bank(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.pay_bank_loan(amount)
        self.show_result(ok, messages)

    def back(self):
        self.app.show(DashboardFrame)


# self care screen
class CareFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        # placeholder sound
        sound.play("talk")

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Self care")

        # care gauge
        status, rest = rest.top(60)
        status_inner = panel(status, PANEL)
        status_parts = status_inner.row([1, 4])
        put_label(status_parts[0], "Self care", 11, ACCENT)
        self.care_canvas = tk.Canvas(status_parts[1].frame, bg=BG, highlightthickness=0)
        self.care_canvas.pack(fill=tk.BOTH, expand=True)
        self.care_canvas.bind("<Configure>", self.on_care_resize)

        message, rest = rest.bottom(60)
        buttons, rest = rest.bottom(50)
        info = rest
        info_inner = panel(info, PANEL)
        self.info = put_text(info_inner, "", 12, TEXT)

        # 3 actions
        footer(buttons, [
            ("Eat (" + str(EAT_COST) + ")", self.eat, True),
            ("Rest (" + str(REST_COST) + ")", self.rest, True),
            ("Back", self.back)
        ])

        self.message = message_bar(message)

        self.refresh()

    def on_care_resize(self, event):
        self.draw_care()

    def draw_care(self):
        # horizontal
        paint_gauge(self.care_canvas, self.game.player.care / 100, False)

    def refresh(self):
        player = self.game.player
        # care text
        if player.care >= 100:
            care_text = "You are already fine. You do not need to eat or rest. The doctor says save your chatl."
        else:
            care_text = (
                "Eating costs " + str(EAT_COST) + " chatl and restores " + str(EAT_AMOUNT) + ". "
                "Resting costs " + str(REST_COST) + " chatl and restores " + str(REST_AMOUNT) + "."
            )

        text = (
            "Self care: " + str(player.care) + " out of 100. The doctor says you are " + care_word(player.care) + ".\n"
            "It drops by " + str(CARE_DECAY) + " every day. The doctor says that is normal. The doctor is not from here.\n\n"
            + care_text + "\n\n"
            "Money: " + money(player.cash) + " chatl. The sand does not care. The doctor says you should eat anyway. The doctor says you should sleep. You say you are on Pluke. The doctor says that is no excuse. You say there is sand. The doctor says sand is not an excuse either."
        )
        self.info.config(text=text)
        self.draw_care()

    def show_result(self, ok, messages):
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def eat(self):
        ok, messages = self.game.pay_care(EAT_COST, EAT_AMOUNT)
        self.show_result(ok, messages)

    def rest(self):
        ok, messages = self.game.pay_care(REST_COST, REST_AMOUNT)
        self.show_result(ok, messages)

    def back(self):
        self.app.show(DashboardFrame)


# taxes screen
class TaxesFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        # placeholder sound
        sound.play("talk")

        entry_box, buttons_box, back_box = form_base(self, "character_diplomat", "Taxes")
        self.entry = put_entry(entry_box)
        # 2 actions
        footer(buttons_box, [("Pay all", self.pay_all, True), ("Pay amount", self.pay, True)])
        put_button(back_box, "Back", self.back)

        self.refresh()

    def refresh(self):
        player = self.game.player
        # tax text
        if player.taxes > 0:
            owed_text = (
                "Taxes owed: " + money(player.taxes) + " chatl. "
                "The tax collector says it is a small amount. He says it with a straight face."
            )
            warning_text = (
                "Unpaid taxes at the end of thirty days will get you arrested. "
                "The tax collector says it is a report. He says you will like the report. "
                "The tax collector says the report is for your own good. "
                "He says it with a straight face."
            )
        else:
            owed_text = (
                "You owe no taxes. The tax collector says that is a good citizen. "
                "He says it with a straight face."
            )
            warning_text = (
                "The tax collector stamps an empty paper. He says it is important. "
                "It is a paper."
            )

        text = (
            owed_text + "\n"
            "Money on you: " + money(player.cash) + " chatl.\n\n"
            + warning_text
        )
        self.info.config(text=text)
        # left info
        self.left_info.config(
            text=(
                "Taxes owed\n\n"
                + money(player.taxes) + " chatl\n\n"
                "Money on you: " + money(player.cash) + " chatl"
            )
        )

    def read_amount(self):
        text = self.entry.get().strip()
        if text == "":
            self.message.config(text="Enter an amount. The tax collector is waiting.", fg=RED)
            return None
        try:
            amount = int(text)
        except:
            self.message.config(text="Amount must be a whole number. The tax collector writes it down.", fg=RED)
            return None
        if amount <= 0:
            self.message.config(text="Amount must be positive. Zero is not an amount. It is a zero.", fg=RED)
            return None
        return amount

    def show_result(self, ok, messages):
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def pay_all(self):
        amount = self.game.player.taxes
        if amount <= 0:
            self.message.config(text="You do not owe any taxes. The tax collector says that is a good citizen.", fg=RED)
            return
        ok, messages = self.game.pay_taxes(amount)
        self.show_result(ok, messages)

    def pay(self):
        amount = self.read_amount()
        if amount is None:
            return
        ok, messages = self.game.pay_taxes(amount)
        self.show_result(ok, messages)

    def back(self):
        self.app.show(DashboardFrame)

# insurance screen
class InsuranceFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        # placeholder sound
        sound.play("talk")

        # no amount row
        entry_box, buttons_box, back_box = form_base(self, "character_droid", "Ship insurance", False)
        self.buy_button = put_button(buttons_box, "Buy insurance (" + str(INSURANCE_COST) + ")", self.buy, True)
        put_button(back_box, "Back", self.back)

        self.refresh()

    def refresh(self):
        player = self.game.player
        # insurance text
        if player.insurance:
            status = "active"
        else:
            status = "none"

        text = (
            "Insurance: " + status + ". If pirates take cargo, insurance covers the loss once. It costs " + str(INSURANCE_COST) + " chatl.\n\n"
            "The droid says this is a good deal. The droid says the ship is a good ship. The droid says it once. It does not say it again.\n\n"
            "Money on you: " + money(player.cash) + " chatl"
        )
        self.info.config(text=text)
        # left info
        self.left_info.config(
            text=(
                "Insurance\n\n"
                "Status: " + status + "\n"
                "Cost: " + money(INSURANCE_COST) + " chatl\n\n"
                "Money: " + money(player.cash) + " chatl"
            )
        )
        # disable if already insured
        if player.insurance:
            self.buy_button.config(state=tk.DISABLED)
        else:
            self.buy_button.config(state=tk.NORMAL)

    def buy(self):
        ok, messages = self.game.buy_insurance()
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def back(self):
        self.app.show(DashboardFrame)

# this was meant to have more, but ran out of time
# like, it was supposed to provide lore and stuff about the planet
# explore screen
class ExploreFrame(EventFrame):
    def __init__(self, parent, app, text):
        planet = PLANETS[app.game.planet]
        EventFrame.__init__(
            self,
            parent,
            app,
            planet_sprite(app.game.planet),
            "Explore " + planet["name"],
            text,
            [
                ("Read more", self.read_more),
                ("Back", app.show_dashboard)
            ]
        )

    def read_more(self):
        # another roll
        text = self.app.game.explore()
        self.app.show(ExploreFrame, text)


# ship yard
class ShipFrame(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.player = self.game.player
        self.photos = []
        self.buy_buttons = {}

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Ship yard")
        status, rest = rest.top(30)
        self.ship_label = put_text(status, "", 11, TEXT)

        message, rest = rest.bottom(60)
        self.message = message_bar(message)
        back, rest = rest.bottom(50)

        table = rest
        table_inner = panel(table, PANEL)
        header, rows = table_inner.top(30)

        # 5 columns
        header_cells = header.row([2, 4, 1, 1, 2])
        headers = ["", "Ship", "Cargo", "Price", ""]
        for i in range(len(headers)):
            put_label(header_cells[i], headers[i], 11, ACCENT, anchor="w" if i == 1 else "center")

        rows_list = rows.column([1] * len(SHIP_IDS))
        for i in range(len(SHIP_IDS)):
            ship_id = SHIP_IDS[i]
            ship = SHIPS[ship_id]
            cells = rows_list[i].row([2, 4, 1, 1, 2])
            # 2x sprite
            # fixes weird formatting thing
            pic = load_photo(ship["sprite"], 2)
            # keep image
            self.photos.append(pic)
            image_label = tk.Label(cells[0].frame, image=pic, bg=PANEL)
            image_label.pack(fill=tk.BOTH, expand=True)
            put_label(cells[1], ship["name"], 11, TEXT)
            put_label(cells[2], str(ship["cargo"]), 11, TEXT, anchor="center")
            put_label(cells[3], money(ship["price"]), 11, TEXT, anchor="center")
            func = run_with(self.buy, ship_id)
            self.buy_buttons[ship_id] = put_button(cells[4].middle(56), "Buy", func, True)

        put_button(back, "Back", self.back)

        self.refresh()

    def refresh(self):
        # current ship
        text = (
            "Current ship: " + self.player.ship_name
            + ". Cargo: " + str(self.player.cargo_capacity)
            + ". You own it: " + yes_no(self.player.own_ship)
            + ". Money: " + money(self.player.cash)
            + ". The seller says the smell is normal."
        )
        self.ship_label.config(text=text)

        # disable buy if owned
        for ship_id in self.buy_buttons:
            item = self.buy_buttons[ship_id]
            if self.player.own_ship:
                if SHIPS[ship_id]["name"] == self.player.ship_name:
                    item.config(text="Owned", state=tk.DISABLED, bg=GREEN_BUTTON)
                else:
                    item.config(text="Buy", state=tk.DISABLED, bg=BUTTON)
            else:
                item.config(text="Buy", state=tk.NORMAL, bg=GREEN_BUTTON)

        # default message
        if self.player.own_ship and self.message.cget("text") == "":
            self.message.config(text="You already own a ship. The seller says one is enough.", fg=DIM)

    def buy(self, ship_id):
        ok, messages = self.game.buy_ship(ship_id)
        if ok:
            self.message.config(text=" ".join(messages), fg=GREEN)
        else:
            self.message.config(text=" ".join(messages), fg=RED)
        self.refresh()

    def back(self):
        self.app.show(DashboardFrame)


# save screen
class SaveFrame(tk.Frame):
    music = None

    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        self.saves = []

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Save game")
        subtitle, rest = rest.top(30)
        put_label(subtitle, "Existing saves. Click one to reuse its name.", 11, DIM)

        message, rest = rest.bottom(60)
        self.message = message_bar(message)
        buttons, rest = rest.bottom(50)
        entry_box, rest = rest.bottom(50)
        # saves list
        self.listbox = put_listbox(rest)

        # save name
        entry_parts = entry_box.row([2, 8])
        put_label(entry_parts[0], "Save name:", 11, TEXT)
        self.entry = put_entry(entry_parts[1], 28)

        # 2 actions
        footer(buttons, [("Save", self.save, True), ("Back", self.back)])

        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        self.saves = savegame.list_saves()
        for name in self.saves:
            self.listbox.insert(tk.END, name)

    def save(self):
        name = self.entry.get().strip()
        # overwrite check
        if name in self.saves:
            if not messagebox.askyesno("Overwrite", "Overwrite " + name + "?"):
                return
        ok, message = savegame.save_game(self.game, name)
        if ok:
            self.message.config(text=message, fg=GREEN)
            # reload list
            self.refresh()
        else:
            self.message.config(text=message, fg=RED)

    def back(self):
        self.app.show(DashboardFrame)


# load screen
class LoadFrame(tk.Frame):
    music = None

    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.saves = []

        root = screen_box(self)
        head, rest = root.top(50)
        title_box(head, "Load or delete a save")
        subtitle, rest = rest.top(30)
        put_label(subtitle, "Pick a save. The game will remember the sand.", 11, DIM)

        message, rest = rest.bottom(60)
        self.message = message_bar(message)
        buttons, rest = rest.bottom(50)
        # saves list
        self.listbox = put_listbox(rest)

        # the 3 actions
        footer(buttons, [
            ("Load", self.load, True),
            ("Delete", self.delete, True),
            ("Back", self.back)
        ])

        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        self.saves = savegame.list_saves()
        for name in self.saves:
            self.listbox.insert(tk.END, name)

    def selected_name(self):
        selection = self.listbox.curselection()
        # no selection
        if not selection:
            self.message.config(text="Select a save first. The sand is not going anywhere.", fg=RED)
            return None
        return self.saves[selection[0]]

    def load(self):
        name = self.selected_name()
        if name is None:
            return

        game = savegame.load_game(name)
        if game is None:
            self.message.config(text="Could not load that save. The sand kept it.", fg=RED)
            return

        self.app.game = game
        # copy news
        self.app.log = list(game.news)
        # show ending first
        if game.ending is not None:
            self.app.show(EndingFrame)
        else:
            self.app.show(DashboardFrame)

    def delete(self):
        name = self.selected_name()
        if name is None:
            return
        if messagebox.askyesno("Delete", "Delete " + name + "?"):
            savegame.delete_save(name)
            # reload list
            self.refresh()

    def back(self):
        self.app.show(MenuFrame)


class EndingFrame(tk.Frame):
    # sets music to ending
    music = "ending"

    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg=BG)
        self.app = app
        self.game = app.game
        ending = self.game.ending

        # determines ending frame based on ending type
        if ending == "arrested":
            image = "ship_patrol"
            title = "WEEWOO WEEWOO!!"
            colour = RED
        elif ending == "ku":
            image = "planet_desert"
            title = "MAMA, MAMA... KU!"
            colour = ACCENT
        elif ending == "kyu":
            image = "ship_raider"
            title = "KYU!"
            colour = ACCENT
        elif ending == "good":
            image = "ship_yacht"
            title = "GOOD ENDING"
            colour = GREEN
        elif ending == "king":
            image = "planet_terran"
            title = "KING OF PLUKE"
            colour = ACCENT
        elif ending == "bank":
            image = "character_tycoon"
            title = "CHATL CHATL!!"
            colour = RED
        elif ending == "dead":
            image = "planet_desert"
            title = "DEATH IS OUTSIDE "
            colour = RED
        else:
            image = "planet_desert"
            title = "THE END"
            colour = TEXT

        sound.play("talk")

        # maybe mini ramble:
        # the idea was basically a layout like:
        #   ______________
        #  |     |        |
        #  | IMG | TITLE  |
        #  |     |________|
        #  |_____|        |
        #  | NFO |   TXT  |
        #  |_____|________|
        #
        # but I would say it doesn't work with the ending frame
        # so, like, it's implemented, but I'm not happy about it

        root = screen_box(self)
        buttons, rest = root.bottom(50) # 50 inset
        left, right = rest.row([3, 7])  # 30/70 split

        left_inner = panel(left, PANEL)
        image_box, stats_box = left_inner.top(270)
        put_image(image_box, image, 4)
        self.left_info = put_text(stats_box, "", 11, TEXT)

        right_inner = right
        title_part, text_part = right_inner.top(80)
        put_label(title_part, title, 28, colour)
        text_panel = panel(text_part, PANEL)
        put_text(text_panel, self.game.ending_text, 13, TEXT)

        player = self.game.player
        # formatting final stats
        stats = (
            "Day " + str(self.game.day) + " of " + str(self.game.max_days) + "\n\n"
            "Cash: " + money(player.cash) + " chatl\n"
            "Guy: " + money(player.debt) + " chatl\n"
            "Bank loan: " + money(player.bank_loan) + " chatl\n"
            "Taxes: " + money(player.taxes) + " chatl\n\n"
            "Ship: " + player.ship_name + "\n"
            "Gravitsappa: " + yes_no(player.has_gravitsappa)
        )
        self.left_info.config(text=stats)
        # reset footer
        footer(buttons, [
            ("Main menu", self.main_menu),
            ("New game", self.new_game, True)
        ])

    def main_menu(self):
        self.app.show(MenuFrame)

    def new_game(self):
        self.app.show(ClassFrame)
