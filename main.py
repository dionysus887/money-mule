import json
import math
import os
import random
import sys
import pygame

pygame.init()
pygame.font.init()

LOGICAL_WIDTH = 960
LOGICAL_HEIGHT = 540
FPS = 60

is_fullscreen = False
screen = pygame.display.set_mode((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.RESIZABLE)
canvas = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption("MONEY MULE: Miami 1983")
clock = pygame.time.Clock()

# color pallette

RPG_BLACK = (10, 11, 15)
CHARCOAL = (22, 24, 30)
DEEP_BLUE = (14, 24, 42)
PANEL_FILL = (12, 14, 20)
PANEL_HIGHLIGHT = (24, 30, 44)
BORDER_CREAM = (242, 233, 210)
TEXT_CREAM = (242, 233, 210)
TEXT_WHITE = (255, 252, 244)
ANTIQUE_GOLD = (198, 164, 92)
BURGUNDY = (118, 34, 52)
MUTED_TEAL = (48, 116, 120)
TEAL_BRIGHT = (94, 176, 174)
DUSTY_CORAL = (204, 106, 94)
NEON_PINK = (224, 72, 142)
DARK_GREEN = (34, 88, 66)
DANGER_RED = (204, 42, 48)
DIM_INK = (138, 146, 160)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE_PATH = os.path.join(SCRIPT_DIR, "savegame.json")
HAS_CUSTOM_CURSOR = False


# font

def _fallback_font(size, bold=False):
    for name in ("Fixedsys", "Terminal", "Lucida Console", "Courier New"):
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f is not None:
                return f
        except Exception:
            continue
    return pygame.font.Font(None, size)


def load_pinscher_font(size, bold=False):
    for path in [
        os.path.join(SCRIPT_DIR, "SH Pinscher.otf"),
        os.path.join(SCRIPT_DIR, "fonts", "SH Pinscher.otf"),
        os.path.join(SCRIPT_DIR, "assets", "SH Pinscher.otf"),
        os.path.join(os.getcwd(), "SH Pinscher.otf"),
        os.path.join(os.getcwd(), "assets", "SH Pinscher.otf"),
    ]:
        if os.path.exists(path):
            try:
                return pygame.font.Font(path, size)
            except Exception as exc:
                print(f"[FONT ERROR] {path}: {exc}")
    return _fallback_font(size, bold=bold)


FONT_TITLE = load_pinscher_font(34, bold=True)
FONT_HEADING = load_pinscher_font(23, bold=True)
FONT_MAIN = load_pinscher_font(19, bold=False)
FONT_SMALL = load_pinscher_font(15, bold=False)


def render_text(font, text, color):
    return font.render(text, False, color)


def fit_text(font, text, max_width):
    if max_width <= 0:
        return ""
    if font.size(text)[0] <= max_width:
        return text
    ell = "..."
    trimmed = text
    while trimmed and font.size(trimmed + ell)[0] > max_width:
        trimmed = trimmed[:-1]
    return (trimmed + ell) if trimmed else ""


def wrap_text_lines(lines, font, max_width):
    wrapped = []
    for line in lines:
        if not line:
            wrapped.append("")
            continue
        words = line.split(" ")
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if font.size(cand)[0] <= max_width:
                cur = cand
            else:
                if cur:
                    wrapped.append(cur)
                cur = w
        if cur:
            wrapped.append(cur)
    return wrapped


def draw_text_in_rect(rect, text, font=FONT_SMALL, color=TEXT_CREAM, pad_x=10, pad_y=6, align="left", valign="top", line_gap=4, max_lines=None):
    inner = pygame.Rect(rect.x + pad_x, rect.y + pad_y, max(1, rect.width - pad_x * 2), max(1, rect.height - pad_y * 2))
    lines = wrap_text_lines([text], font, inner.width)
    line_h = font.get_linesize()
    max_fit = max(1, (inner.height + line_gap) // max(1, line_h + line_gap))
    if max_lines is not None:
        max_fit = min(max_fit, max_lines)
    if len(lines) > max_fit:
        lines = lines[:max_fit]
        lines[-1] = fit_text(font, lines[-1], inner.width)
    total_h = len(lines) * line_h + max(0, len(lines) - 1) * line_gap
    if valign == "center":
        y = inner.y + (inner.height - total_h) // 2
    elif valign == "bottom":
        y = inner.bottom - total_h
    else:
        y = inner.y
    for line in lines:
        surf = render_text(font, line, color)
        if align == "center":
            x = inner.x + (inner.width - surf.get_width()) // 2
        elif align == "right":
            x = inner.right - surf.get_width()
        else:
            x = inner.x
        canvas.blit(surf, (x, y))
        y += line_h + line_gap


# display and fullscreen

def set_fullscreen(enabled):
    global screen, is_fullscreen
    is_fullscreen = enabled
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN) if enabled else pygame.display.set_mode(
        (LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.RESIZABLE
    )


def toggle_fullscreen():
    set_fullscreen(not is_fullscreen)


def window_to_logical(pos):
    win_w, win_h = screen.get_size()
    if win_w <= 0 or win_h <= 0:
        return (0, 0)
    scale = min(win_w / LOGICAL_WIDTH, win_h / LOGICAL_HEIGHT)
    draw_w, draw_h = int(LOGICAL_WIDTH * scale), int(LOGICAL_HEIGHT * scale)
    ox, oy = (win_w - draw_w) // 2, (win_h - draw_h) // 2
    return (int((pos[0] - ox) / scale), int((pos[1] - oy) / scale))


def present():
    win_w, win_h = screen.get_size()
    screen.fill(RPG_BLACK)
    scale = min(win_w / LOGICAL_WIDTH, win_h / LOGICAL_HEIGHT)
    draw_w, draw_h = max(1, int(LOGICAL_WIDTH * scale)), max(1, int(LOGICAL_HEIGHT * scale))
    ox, oy = (win_w - draw_w) // 2, (win_h - draw_h) // 2
    scaled = pygame.transform.scale(canvas, (draw_w, draw_h))
    screen.blit(scaled, (ox, oy))
    pygame.display.flip()


# assets

ASSET_FILENAMES = [
    "biscayne_emblem.png", "biscayne_leader.png", "casino_splash.png", "casino_table.png",
    "chicho.png", "cigars.png", "coffee.png", "crew_loyalty.png",
    "cursor.png", "dea_bust.jpg", "detective.png", "empire_ending.png",
    "intro_sunset.png", "jessica.png", "kingpin_ending.png", "logo.gif", "main_screen.jpg",
    "manny.png", "map.png", "market_intelligence.png", "meeting_room.png", "meridian_emblem.png",
    "meridian_leader.png", "motel_retirement.png", "night_cargo.jpg", "night_van.gif",
    "notification.png", "palmetto_emblem.png", "palmetto_leader.png", "police_dossier.png",
    "police_heat.png", "prison_ending.png", "problem_alert.png", "relics.png",
    "rival_influence.png", "rum.png", "selection_cursor.png", "shipment_status.png",
    "skyline.png", "speedboat.gif", "textiles.png", "tiburon.png", "tony.png", "warehouse.jpg",
]

SCENE_ASSETS = {
    "skyline.png", "intro_sunset.png", "main_screen.jpg", "warehouse.jpg",
    "meeting_room.png", "casino_splash.png", "casino_table.png", "night_cargo.jpg",
    "night_van.gif", "speedboat.gif", "dea_bust.jpg", "empire_ending.png",
    "kingpin_ending.png", "motel_retirement.png", "prison_ending.png",
}


def _resolve_asset_path(filename):
    for p in [
        os.path.join(SCRIPT_DIR, "assets", filename),
        os.path.join(SCRIPT_DIR, filename),
        os.path.join(os.getcwd(), "assets", filename),
        os.path.join(os.getcwd(), filename),
    ]:
        if os.path.exists(p):
            return p
    return None


def _fit_surface(surf, box_size, nearest=True, opaque_bg=False):
    tw, th = box_size
    sw, sh = surf.get_size()
    if sw <= 0 or sh <= 0:
        return pygame.Surface((tw, th), pygame.SRCALPHA)
    scale = min(tw / sw, th / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    scaled = pygame.transform.scale(surf, (nw, nh)) if nearest else pygame.transform.smoothscale(surf, (nw, nh))
    out = pygame.Surface((tw, th), pygame.SRCALPHA)
    if opaque_bg:
        out.fill((*RPG_BLACK, 255))
    out.blit(scaled, ((tw - nw) // 2, (th - nh) // 2))
    return out


def _fallback_surface(name, size):
    w, h = size
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill((*DEEP_BLUE, 255))
    pygame.draw.rect(s, ANTIQUE_GOLD, s.get_rect(), 2)
    return s


class AnimatedAsset:
    def __init__(self, frames, durations_ms):
        self.frames = frames
        self.durations = durations_ms if durations_ms else [120] * len(frames)
        self.total_ms = max(1, sum(self.durations))

    def frame_at(self, elapsed_ms):
        if len(self.frames) == 1:
            return self.frames[0]
        t = elapsed_ms % self.total_ms
        acc = 0
        for idx, d in enumerate(self.durations):
            acc += d
            if t < acc:
                return self.frames[idx]
        return self.frames[-1]


ASSET_CACHE = {}


def get_asset(filename, size=None, elapsed_ms=0):
    global HAS_CUSTOM_CURSOR
    key = (filename, size)
    if key not in ASSET_CACHE:
        path = _resolve_asset_path(filename)
        frames, durations = [], []
        opaque = filename in SCENE_ASSETS
        if path:
            if filename.lower().endswith(".gif"):
                try:
                    from PIL import Image
                    with Image.open(path) as im:
                        n_frames = getattr(im, "n_frames", 1)
                        for i in range(n_frames):
                            im.seek(i)
                            rgba = im.convert("RGBA")
                            pg_img = pygame.image.fromstring(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
                            if size:
                                pg_img = _fit_surface(pg_img, size, nearest=True, opaque_bg=opaque)
                            frames.append(pg_img)
                            durations.append(int(im.info.get("duration", 110) or 110))
                except Exception:
                    pass
            if not frames:
                try:
                    pg_img = pygame.image.load(path).convert_alpha()
                    if size:
                        pg_img = _fit_surface(pg_img, size, nearest=True, opaque_bg=opaque)
                    frames = [pg_img]
                    durations = [1000]
                except Exception as exc:
                    print(f"[ASSET ERROR] {filename}: {exc}")
        if not frames:
            fb = _fallback_surface(filename, size or (64, 64))
            frames = [fb]
            durations = [1000]
        if filename == "cursor.png" and path:
            HAS_CUSTOM_CURSOR = True
        ASSET_CACHE[key] = AnimatedAsset(frames, durations)
    return ASSET_CACHE[key].frame_at(elapsed_ms)


for _fn in ASSET_FILENAMES:
    get_asset(_fn)
get_asset("cursor.png", (24, 24))
if HAS_CUSTOM_CURSOR:
    pygame.mouse.set_visible(False)

# data defs

FACTIONS_DEF = {
    "Biscayne Outfit": {
        "leader_asset": "biscayne_leader.png",
        "emblem_asset": "biscayne_emblem.png",
        "accent": ANTIQUE_GOLD,
        "bg": BURGUNDY,
        "district": "Bayfront Docks",
        "voice": "Clean manifests, quieter piers, lower dispatch fees.",
        "rivals": {"Meridian Club": -25, "Palmetto Crew": -10},
    },
    "Meridian Club": {
        "leader_asset": "meridian_leader.png",
        "emblem_asset": "meridian_emblem.png",
        "accent": TEXT_CREAM,
        "bg": DEEP_BLUE,
        "district": "Brickell & Casinos",
        "voice": "Offshore ledgers lift net payouts and casino margins.",
        "rivals": {"Biscayne Outfit": -25, "Palmetto Crew": -30},
    },
    "Palmetto Crew": {
        "leader_asset": "palmetto_leader.png",
        "emblem_asset": "palmetto_emblem.png",
        "accent": DUSTY_CORAL,
        "bg": DARK_GREEN,
        "district": "I-95 & Warehouses",
        "voice": "Road blockers trim highway bust risk and tolls.",
        "rivals": {"Biscayne Outfit": -10, "Meridian Club": -30},
    },
}

PROTAGONIST_VOICE = {
    "tony": {
        "name": "Tony",
        "line": "Keep the engines warm and the ledger honest only to us.",
        "event_note": "Tony pushes straight for leverage.",
    },
    "jessica": {
        "name": "Jessica",
        "line": "Let them talk first. Leverage works quieter than noise.",
        "event_note": "Jessica reads the room before signing.",
    },
}

CARGO_MARKET = {
    "cigars": {"name": "Habana Cigars", "buy_price": 50, "base_sell": 92, "weight": 1, "asset": "cigars.png"},
    "rum": {"name": "Vintage Rum", "buy_price": 135, "base_sell": 245, "weight": 2, "asset": "rum.png"},
    "coffee": {"name": "Peruvian Coffee", "buy_price": 85, "base_sell": 155, "weight": 2, "asset": "coffee.png"},
    "relics": {"name": "Emerald Relics", "buy_price": 430, "base_sell": 820, "weight": 4, "asset": "relics.png"},
    "textiles": {"name": "Silk and Textiles", "buy_price": 215, "base_sell": 395, "weight": 3, "asset": "textiles.png"},
}

ROUTES_DEF = {
    "van": {"name": "Cargo Van — Downtown Highway", "time": 1, "bust": 6, "cost": 80, "mult": 1.15, "asset": "night_van.gif", "faction": "Palmetto Crew"},
    "speedboat": {"name": "Speedboat — Biscayne Bay Run", "time": 1, "bust": 12, "cost": 160, "mult": 1.45, "asset": "speedboat.gif", "faction": "Biscayne Outfit"},
    "freighter": {"name": "Night Freighter — Open Atlantic", "time": 2, "bust": 20, "cost": 480, "mult": 2.15, "asset": "night_cargo.jpg", "faction": "Meridian Club"},
}

UPGRADES_DEF = {
    "capacity": {"name": "Reinforced Cargo Hold", "cost": 800, "effect": "+15 Max Cargo Capacity", "purchased": False},
    "radio": {"name": "Encrypted Comms Radio", "cost": 650, "effect": "Reduces police heat gain by 25%", "purchased": False},
    "fast_boat": {"name": "Twin-Engine Midnight Interceptor", "cost": 2000, "effect": "Reduces smuggling bust risk by 10%", "purchased": False},
}

ASSOCIATES_DEF = {
    "manny": {"name": "Manny (The Fixer)", "hire": 1000, "salary": 150, "perk": "-4 heat/turn & slows detective arc.", "asset": "manny.png", "hired": False},
    "chicho": {"name": "Chicho (Muscle)", "hire": 1500, "salary": 250, "perk": "Cuts seizure loss & blocks dock raids.", "asset": "chicho.png", "hired": False},
    "tiburon": {"name": "El Tiburon (Master Smuggler)", "hire": 3000, "salary": 450, "perk": "+20% payout & -6% route bust risk.", "asset": "tiburon.png", "hired": False},
}

DETECTIVE_STAGES = [
    "No active file",
    "Port Inquiry",
    "Manifest Subpoena",
    "Surveillance Van",
    "Federal Warrant",
]

ENDING_SPECS = {
    "KINGPIN": {"bg": "kingpin_ending.png", "title": "ENDING: KINGPIN", "color": NEON_PINK, "story": "Rivals step aside, two syndicates back your piers, and Miami clears a seat for your name."},
    "EMPIRE": {"bg": "empire_ending.png", "title": "ENDING: EMPIRE", "color": ANTIQUE_GOLD, "story": "Wharves, fleets, and quiet politicians all answer to your balance sheet."},
    "SYNDICATE_PARTNER": {"bg": "empire_ending.png", "title": "ENDING: SYNDICATE PARTNER", "color": TEAL_BRIGHT, "story": "You didn't crown yourself king—you locked in a permanent alliance with the bay."},
    "RETIREMENT": {"bg": "motel_retirement.png", "title": "ENDING: RETIREMENT", "color": DUSTY_CORAL, "story": "You cashed out before the warrant landed. Desert neon and no return address."},
    "DEA_BUST": {"bg": "dea_bust.jpg", "title": "ENDING: DEA BUST", "color": DANGER_RED, "story": "Floodlights boxed in the pier. Every crate, ledger, and safe house went into evidence."},
    "PRISON": {"bg": "prison_ending.png", "title": "ENDING: PRISON", "color": TEAL_BRIGHT, "story": "Federal indictments closed the docks before dawn. The detective finally got a signature."},
    "BANKRUPTCY": {"bg": "prison_ending.png", "title": "ENDING: BANKRUPTCY", "color": DANGER_RED, "story": "Empty shelves, unpaid crew tabs, and no credit left in Dade County."},
}


def faction_standing_label(score):
    if score <= -50:
        return "Hostile"
    if score <= -15:
        return "Unfriendly"
    if score < 15:
        return "Neutral"
    if score < 50:
        return "Cooperative"
    return "Allied"


def campaign_phase(turn):
    if turn <= 10:
        return "BUILD"
    if turn <= 20:
        return "COMPETE"
    return "SURVIVE"


# game state, save/load

class GameState:
    def __init__(self):
        self.state = "TITLE"
        self.protagonist = "tony"
        self.selected_lead = "tony"
        self.cash = 2000
        self.capacity = 25
        self.reputation = 15
        self.alert = 5.0
        self.problems = 1
        self.problem_penalty_mult = 0.75
        self.turn = 1
        self.max_turns = 30
        self.inventory = {}
        self.market_fluctuations = {k: 1.0 for k in CARGO_MARKET}
        self.market_disruption = "Normal dock traffic."
        self.factions = {k: 0 for k in FACTIONS_DEF}
        self.detective_stage = 0
        self.detective_stance = "untested"
        self.last_event_turn = -99
        self.story_flags = {"detective_warned": False, "last_event": None, "weekly_salary_paid": 0, "payroll_arrears": 0}
        self.victory_type = None
        self.ending_reason = ""
        self.total_earned = 0
        self.total_shipments = 0
        self.hub_status = "Docks open."
        self.toast_msg = None
        self.toast_timer = 0.0
        self.selected_map_faction = "Biscayne Outfit"

        self.intro_lines = [
            "MIAMI, 1983.",
            "Two grand, a tight warehouse, and three factions watching the bay.",
            "Every deal leaves a receipt and a shadow.",
        ]
        self.intro_line_idx = 0
        self.intro_char_idx = 0
        self.intro_timer = 0
        self.intro_finished = False

        self.active_event = None
        self.transit_asset = "speedboat.gif"
        self.transit_result_msg = ""
        self.transit_reason_msg = ""

        self.casino_bet = 100
        self.bj_active = False
        self.bj_wager = 0
        self.bj_player = []
        self.bj_dealer = []
        self.casino_lines = ["[1] Blackjack   [2] Roulette (R)   [3] Slots", "Adjust wager with [UP/DOWN] or [+/-]."]

        self.meeting_steps = [
            "Manny checks the precinct wire...",
            "Chicho counts the crates in the back...",
            "El Tiburon maps the bay tide...",
            "Terms settled. Heat trimmed.",
        ]
        self.meeting_step_idx = -1
        self.meeting_step_timer = 0
        self.meeting_done = False
        self.meeting_outcome = []

    def notify(self, msg, duration=3.0):
        self.toast_msg = msg
        self.toast_timer = duration

    def payout_multiplier(self):
        base = self.problem_penalty_mult if self.problems > 0 else 1.0
        meridian_bonus = max(-0.10, min(0.18, self.factions["Meridian Club"] * 0.002))
        return round(max(0.55, base + meridian_bonus), 2)

    def route_cost_for(self, route_key):
        rt = ROUTES_DEF[route_key]
        biscayne_factor = 1.0 - max(-0.15, min(0.20, self.factions["Biscayne Outfit"] * 0.0025))
        return max(30, int(round(rt["cost"] * biscayne_factor)))

    def route_bust_chance(self, route_key):
        rt = ROUTES_DEF[route_key]
        palmetto_adj = -max(-8.0, min(10.0, self.factions["Palmetto Crew"] * 0.10))
        fast_adj = -10.0 if UPGRADES_DEF["fast_boat"]["purchased"] else 0.0
        tiburon_adj = -6.0 if ASSOCIATES_DEF["tiburon"]["hired"] else 0.0
        return max(2.0, min(85.0, rt["bust"] + self.alert * 0.28 + palmetto_adj + fast_adj + tiburon_adj))

    def weekly_salaries(self):
        return sum(v["salary"] for v in ASSOCIATES_DEF.values() if v["hired"])

    def hired_crew_keys(self):
        return [k for k, v in ASSOCIATES_DEF.items() if v["hired"]]

    def allied_factions_count(self):
        return sum(1 for v in self.factions.values() if v >= 40)

    def reset_meeting(self):
        self.meeting_step_idx = -1
        self.meeting_step_timer = 0
        self.meeting_done = False
        self.meeting_outcome = []


game = GameState()


def clear_saved_memory():
    if os.path.exists(SAVE_FILE_PATH):
        try:
            os.remove(SAVE_FILE_PATH)
        except Exception as exc:
            print(f"[SAVE ERROR] {exc}")


def save_progress(note=None):
    if game.state == "ENDING" or game.victory_type is not None:
        clear_saved_memory()
        return
    payload = {
        "version": 3,
        "protagonist": game.protagonist,
        "selected_lead": game.selected_lead,
        "cash": game.cash,
        "capacity": game.capacity,
        "reputation": game.reputation,
        "alert": game.alert,
        "problems": game.problems,
        "problem_penalty_mult": game.problem_penalty_mult,
        "turn": game.turn,
        "max_turns": game.max_turns,
        "inventory": game.inventory,
        "market_fluctuations": game.market_fluctuations,
        "market_disruption": game.market_disruption,
        "factions": game.factions,
        "detective_stage": game.detective_stage,
        "detective_stance": game.detective_stance,
        "last_event_turn": game.last_event_turn,
        "story_flags": game.story_flags,
        "total_earned": game.total_earned,
        "total_shipments": game.total_shipments,
        "upgrades_purchased": {k: v["purchased"] for k, v in UPGRADES_DEF.items()},
        "associates_hired": {k: v["hired"] for k, v in ASSOCIATES_DEF.items()},
    }
    try:
        with open(SAVE_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        if note:
            game.hub_status = note
            game.notify(note)
    except Exception as exc:
        print(f"[SAVE ERROR] {exc}")


def load_progress():
    if not os.path.exists(SAVE_FILE_PATH):
        return False
    try:
        with open(SAVE_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("victory_type") is not None:
            clear_saved_memory()
            return False
        game.protagonist = data.get("protagonist", "tony")
        game.selected_lead = data.get("selected_lead", game.protagonist)
        game.cash = int(data.get("cash", 2000))
        game.capacity = int(data.get("capacity", 25))
        game.reputation = int(data.get("reputation", 15))
        game.alert = float(data.get("alert", 5.0))
        game.problems = max(0, min(5, int(data.get("problems", 1))))
        game.problem_penalty_mult = float(data.get("problem_penalty_mult", 0.75))
        game.turn = int(data.get("turn", 1))
        game.max_turns = int(data.get("max_turns", 30))
        game.inventory = {k: int(v) for k, v in data.get("inventory", {}).items() if int(v) > 0}
        for k in CARGO_MARKET:
            game.market_fluctuations[k] = float(data.get("market_fluctuations", {}).get(k, 1.0))
        game.market_disruption = data.get("market_disruption", "Normal dock traffic.")
        for k in FACTIONS_DEF:
            game.factions[k] = int(data.get("factions", {}).get(k, 0))
        game.detective_stage = max(0, min(4, int(data.get("detective_stage", 0))))
        game.detective_stance = data.get("detective_stance", "untested")
        game.last_event_turn = int(data.get("last_event_turn", -99))
        game.story_flags.update(data.get("story_flags", {}))
        game.total_earned = int(data.get("total_earned", 0))
        game.total_shipments = int(data.get("total_shipments", 0))
        for k, upg in UPGRADES_DEF.items():
            upg["purchased"] = bool(data.get("upgrades_purchased", {}).get(k, False))
        for k, assoc in ASSOCIATES_DEF.items():
            assoc["hired"] = bool(data.get("associates_hired", {}).get(k, False))
        return True
    except Exception as exc:
        print(f"[LOAD ERROR] {exc}")
        return False


def start_fresh_run(next_state="CHAR_SELECT"):
    clear_saved_memory()
    for u in UPGRADES_DEF.values():
        u["purchased"] = False
    for a in ASSOCIATES_DEF.values():
        a["hired"] = False
    fresh = GameState()
    fresh.state = next_state
    return fresh


load_progress()


# economy, crew, factions, etcetc

def randomize_market():
    phase = campaign_phase(game.turn)
    disruptions = [
        ("Normal dock traffic.", {"cigars": 1.0, "rum": 1.0, "coffee": 1.0, "relics": 1.0, "textiles": 1.0}),
        ("Customs strike: relics & textiles spike.", {"relics": 1.24, "textiles": 1.18}),
        ("Port curfew: rum & cigars tight.", {"rum": 1.20, "cigars": 1.18}),
        ("Little Havana surplus: coffee dips.", {"coffee": 0.84, "relics": 1.14}),
    ]
    label, bias = random.choice(disruptions) if phase != "BUILD" or game.turn > 3 else disruptions[0]
    game.market_disruption = label
    for k in CARGO_MARKET:
        base_rand = random.uniform(0.88, 1.20)
        game.market_fluctuations[k] = round(base_rand * bias.get(k, 1.0), 2)


def shift_faction(name, delta):
    if name not in game.factions:
        return
    game.factions[name] = max(-100, min(100, game.factions[name] + delta))
    for rival, weight in FACTIONS_DEF[name]["rivals"].items():
        spill = int(round(delta * (weight / 100.0) * 0.4))
        if spill:
            game.factions[rival] = max(-100, min(100, game.factions[rival] + spill))


def apply_turn_crew_and_factions(turns_elapsed):
    if ASSOCIATES_DEF["manny"]["hired"]:
        game.alert = max(0.0, game.alert - 4.0 * turns_elapsed)
    hostile = sum(1 for v in game.factions.values() if v <= -35)
    if hostile:
        game.alert = min(100.0, game.alert + 2.5 * hostile * turns_elapsed)
    if game.alert >= 55 and random.random() < (0.28 if ASSOCIATES_DEF["manny"]["hired"] else 0.50):
        game.detective_stage = min(4, game.detective_stage + 1)


def settle_weekly_expenses():
    sal = game.weekly_salaries()
    paid = 0
    if sal > 0 and game.turn % 3 == 0:
        total_due = sal + game.story_flags.get("payroll_arrears", 0)
        if game.cash >= total_due:
            game.cash -= total_due
            paid = total_due
            game.story_flags["payroll_arrears"] = 0
            game.story_flags["weekly_salary_paid"] = paid
        else:
            paid = game.cash
            game.cash = 0
            game.story_flags["payroll_arrears"] = max(0, total_due - paid)
            game.story_flags["weekly_salary_paid"] = paid
            game.problems = min(5, game.problems + 1)
            game.reputation = max(0, game.reputation - 4)
            game.hub_status = f"Payroll arrears (${game.story_flags['payroll_arrears']})."
    return paid


def enter_ending(ending_type, reason=""):
    game.bj_active = False
    game.victory_type = ending_type
    game.ending_reason = reason or ENDING_SPECS.get(ending_type, ENDING_SPECS["PRISON"])["story"]
    game.state = "ENDING"
    clear_saved_memory()


def check_endings():
    if game.cash <= 0 and not game.inventory and game.story_flags.get("payroll_arrears", 0) > 0:
        enter_ending("BANKRUPTCY", "Crew arrears and empty shelves wiped out your credit.")
        return True
    if game.alert >= 100.0 or game.detective_stage >= 4:
        enter_ending("DEA_BUST", f"Heat hit {game.alert:.0f}% under {DETECTIVE_STAGES[game.detective_stage]}.")
        return True
    if game.cash >= 100000 and game.reputation >= 50:
        enter_ending("EMPIRE", f"${game.cash:,} laundered with {game.reputation} reputation.")
        return True
    if game.reputation >= 70 and game.cash >= 45000 and game.allied_factions_count() >= 1:
        enter_ending("KINGPIN", f"Syndicate backing and {game.reputation} reputation crowned you.")
        return True
    if game.turn > game.max_turns:
        if game.allied_factions_count() >= 2 and game.cash >= 20000:
            enter_ending("SYNDICATE_PARTNER", "Two factions locked in a permanent bay partnership.")
        elif game.cash >= 25000 and game.detective_stage <= 2:
            enter_ending("RETIREMENT", f"Walked out with ${game.cash:,} before the indictment.")
        else:
            enter_ending("PRISON", f"File reached {DETECTIVE_STAGES[game.detective_stage]} at week {game.max_turns}.")
        return True
    return False


def build_detective_event():
    stage = game.detective_stage
    if stage <= 1:
        return {
            "title": "DETECTIVE ON THE PIER",
            "speaker": "detective.png",
            "speaker_name": "Det. Morales",
            "desc": "Two weeks of late manifests. Keep it clean or I pull the harbor log.",
            "choices": [
                ("Pay clerk (-$300, -15% heat)", "pay_clerk", 300),
                ("Stonewall (+8 rep, +18% heat)", "stonewall", 0),
                ("Trade 1 crate (-12% heat)", "tip", 0),
            ],
        }
    if stage == 2:
        return {
            "title": "MANIFEST SUBPOENA",
            "speaker": "detective.png",
            "speaker_name": "Det. Morales",
            "desc": f"Previous stance: {game.detective_stance}. Customs wants names on the bay run.",
            "choices": [
                ("Bribe precinct (-$650, -1 stage)", "bribe_precinct", 650),
                ("Lawyer up (-$400, hold stage)", "lawyer_up", 400),
                ("Burn ledger (+10 rep, +1 stage)", "burn_ledger", 0),
            ],
        }
    return {
        "title": "SURVEILLANCE VAN",
        "speaker": "detective.png",
        "speaker_name": "Det. Morales",
        "desc": "Plates logged outside the warehouse. One more slip triggers a federal raid.",
        "choices": [
            ("Sweep & pay (-$1,200, -2 stages)", "sweep_van", 1200),
            ("Cut rival name (-15 Faction, -1 stage)", "cut_rival", 0),
            ("Run dark (+15 rep, +22% heat)", "stonewall", 0),
        ],
    }


def build_event_pool():
    if game.detective_stage >= 1 and random.random() < 0.42:
        return [build_detective_event()]
    phase = campaign_phase(game.turn)
    pool = [
        {
            "title": "BISCAYNE OUTFIT LEDGER",
            "speaker": "biscayne_leader.png",
            "speaker_name": "Biscayne Outfit",
            "desc": "Co-sign their bay ledger for quieter customs lanes.",
            "choices": [
                ("Sign (-$150, +18 Biscayne)", "biscayne_yes", 150),
                ("Decline (-8 Biscayne)", "biscayne_no", 0),
            ],
        },
        {
            "title": "MERIDIAN CLUB TABLE",
            "speaker": "meridian_leader.png",
            "speaker_name": "Meridian Club",
            "desc": "Route part of your margin through Meridian accounts.",
            "choices": [
                ("Accept (+18 Meridian, +4 rep)", "meridian_yes", 0),
                ("Keep separate (-10 Meridian)", "meridian_no", 0),
            ],
        },
        {
            "title": "PALMETTO CREW TOLL",
            "speaker": "palmetto_leader.png",
            "speaker_name": "Palmetto Crew",
            "desc": "Runners hold the highway exit until you split a cut.",
            "choices": [
                ("Pay (-$220, +16 Palmetto)", "palmetto_yes", 220),
                ("Force lane (-18 Palmetto, +10% heat)", "palmetto_no", 0),
            ],
        },
        {
            "title": "WAREHOUSE LOCKSMITH",
            "speaker": "problem_alert.png",
            "speaker_name": "Dock Alert",
            "desc": "Bolt cutters rattled the back door overnight.",
            "choices": [
                ("Reinforce locks (-$200)", "locks_yes", 200),
                ("Leave as-is (+1 problem)", "locks_no", 0),
            ],
        },
        {
            "title": "STREET BROKER",
            "speaker": "market_intelligence.png",
            "speaker_name": "Broker",
            "desc": "Cash buyer wants your first cargo stack before dawn.",
            "choices": [
                ("Sell first stack", "broker_sell", 0),
                ("Hold for route", "broker_pass", 0),
            ],
        },
    ]
    if phase in ("COMPETE", "SURVIVE"):
        pool.append({
            "title": "CREW PAYROLL FRICTION",
            "speaker": "crew_loyalty.png",
            "speaker_name": "Safehouse",
            "desc": "Your crew asks if this week's cut goes to boats or hush money.",
            "choices": [
                ("Bonus (-$350, -1 problem)", "crew_bonus", 350),
                ("Hold line (+6% heat)", "crew_hold", 0),
            ],
        })
    return pool


def maybe_trigger_event():
    if game.state != "MAIN_HUB":
        return False
    if game.turn - game.last_event_turn < 2:
        return False
    heat_bonus = 0.16 if game.alert >= 55 else (0.08 if game.alert >= 30 else 0.0)
    if random.random() < (0.28 + heat_bonus):
        ev = random.choice(build_event_pool())
        if ev["speaker"] == "detective.png":
            game.story_flags["detective_warned"] = True
            game.detective_stage = max(1, game.detective_stage)
        game.active_event = ev
        game.last_event_turn = game.turn
        game.state = "SPONTANEOUS_EVENT"
        return True
    return False


def can_afford_event_choice(choice):
    _, action, cost = choice
    if cost > 0 and game.cash < cost:
        return False
    if action == "tip" and not any(v > 0 for v in game.inventory.values()):
        return False
    return True


def resolve_event_choice(idx):
    ev = game.active_event
    if not ev or idx < 0 or idx >= len(ev["choices"]):
        game.state = "MAIN_HUB"
        return
    choice = ev["choices"][idx]
    if not can_afford_event_choice(choice):
        game.notify("Can't afford that option.")
        return
    action = choice[1]
    if action == "pay_clerk":
        game.cash -= 300
        game.alert = max(0.0, game.alert - 15.0)
        game.detective_stance = "cooperative"
    elif action == "bribe_precinct":
        game.cash -= 650
        game.detective_stage = max(0, game.detective_stage - 1)
        game.alert = max(0.0, game.alert - 12.0)
        game.detective_stance = "paid off"
    elif action == "lawyer_up":
        game.cash -= 400
        game.alert = max(0.0, game.alert - 5.0)
        game.detective_stance = "lawyered up"
    elif action == "burn_ledger":
        game.reputation = min(100, game.reputation + 10)
        game.detective_stage = min(4, game.detective_stage + 1)
        game.detective_stance = "defiant"
    elif action == "sweep_van":
        game.cash -= 1200
        game.detective_stage = max(0, game.detective_stage - 2)
        game.alert = max(0.0, game.alert - 18.0)
    elif action == "cut_rival":
        rival = max(game.factions, key=lambda k: game.factions[k])
        shift_faction(rival, -15)
        game.detective_stage = max(0, game.detective_stage - 1)
    elif action == "stonewall":
        game.reputation = min(100, game.reputation + 8)
        game.alert = min(100.0, game.alert + 18.0)
        game.detective_stage = min(4, game.detective_stage + 1)
        game.detective_stance = "defiant"
    elif action == "tip":
        for k in list(game.inventory.keys()):
            if game.inventory[k] > 0:
                game.inventory[k] -= 1
                if game.inventory[k] == 0:
                    del game.inventory[k]
                break
        game.alert = max(0.0, game.alert - 12.0)
    elif action == "biscayne_yes":
        game.cash -= 150
        shift_faction("Biscayne Outfit", 18)
    elif action == "biscayne_no":
        shift_faction("Biscayne Outfit", -8)
    elif action == "meridian_yes":
        shift_faction("Meridian Club", 18)
        game.reputation = min(100, game.reputation + 4)
    elif action == "meridian_no":
        shift_faction("Meridian Club", -10)
    elif action == "palmetto_yes":
        game.cash -= 220
        shift_faction("Palmetto Crew", 16)
    elif action == "palmetto_no":
        shift_faction("Palmetto Crew", -18)
        game.alert = min(100.0, game.alert + 10.0)
    elif action == "locks_yes":
        game.cash -= 200
    elif action == "locks_no":
        if ASSOCIATES_DEF["chicho"]["hired"]:
            game.notify("Chicho ran off the bolt cutters.")
        else:
            game.problems = min(5, game.problems + 1)
    elif action == "broker_sell" and game.inventory:
        k = next(iter(game.inventory))
        qty = game.inventory.pop(k)
        payout = int(qty * 130 * game.payout_multiplier())
        game.cash += payout
        game.total_earned += payout
    elif action == "crew_bonus":
        game.cash -= 350
        game.problems = max(0, game.problems - 1)
    elif action == "crew_hold":
        game.alert = min(100.0, game.alert + 6.0)

    game.story_flags["last_event"] = ev["title"]
    game.active_event = None
    game.state = "MAIN_HUB"
    check_endings()
    save_progress()


# casino

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["S", "H", "D", "C"]


def draw_card():
    return (random.choice(RANKS), random.choice(SUITS))


def fmt_cards(cards):
    return " ".join(f"[{r}{s}]" for r, s in cards)


def hand_val(cards):
    total, aces = 0, 0
    for r, _ in cards:
        if r == "A":
            total += 11
            aces += 1
        elif r in ("K", "Q", "J"):
            total += 10
        else:
            total += int(r)
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def start_blackjack():
    wager = min(game.casino_bet, game.cash)
    if wager <= 0:
        game.casino_lines = ["Not enough cash to wager."]
        return
    game.cash -= wager
    game.casino_bet = min(game.casino_bet, game.cash)
    game.bj_active = True
    game.bj_wager = wager
    game.bj_player = [draw_card(), draw_card()]
    game.bj_dealer = [draw_card(), draw_card()]
    if hand_val(game.bj_player) == 21:
        finish_blackjack()
    else:
        game.casino_lines = [
            f"BLACKJACK (${wager:,}) | Dealer: [{game.bj_dealer[0][0]}{game.bj_dealer[0][1]}] [??]",
            f"You: {fmt_cards(game.bj_player)} ({hand_val(game.bj_player)}) — [H] Hit  [S] Stand",
        ]


def finish_blackjack():
    game.bj_active = False
    while hand_val(game.bj_dealer) < 17:
        game.bj_dealer.append(draw_card())
    pv, dv, w = hand_val(game.bj_player), hand_val(game.bj_dealer), game.bj_wager
    if pv > 21:
        res = f"BUST. Lost ${w:,}."
    elif len(game.bj_player) == 2 and pv == 21 and not (len(game.bj_dealer) == 2 and dv == 21):
        win = int(w * 2.5)
        game.cash += win
        res = f"BLACKJACK. Won ${win:,}."
    elif dv > 21 or pv > dv:
        game.cash += w * 2
        res = f"YOU WIN ${w * 2:,}."
    elif pv == dv:
        game.cash += w
        res = f"PUSH. ${w:,} returned."
    else:
        res = f"Dealer wins. Lost ${w:,}."
    game.casino_bet = min(game.casino_bet, game.cash)
    game.casino_lines = [f"Dealer: {fmt_cards(game.bj_dealer)} ({dv}) | You: {fmt_cards(game.bj_player)} ({pv})", res]


def play_roulette(pick=None):
    wager = min(game.casino_bet, game.cash)
    if wager <= 0:
        game.casino_lines = ["Not enough cash to wager."]
        return
    game.cash -= wager
    choice = pick if pick in ("RED", "BLACK") else random.choice(["RED", "BLACK"])
    spin = random.choice(["RED", "BLACK"])
    if choice == spin:
        game.cash += wager * 2
        res = f"ROULETTE: {choice} hit {spin}. Won ${wager * 2:,}."
    else:
        res = f"ROULETTE: {choice} missed {spin}. Lost ${wager:,}."
    game.casino_bet = min(game.casino_bet, game.cash)
    game.casino_lines = [res, "[1] Blackjack  [2] Roulette (R)  [3] Slots"]


def play_slots():
    wager = min(game.casino_bet, game.cash)
    if wager <= 0:
        game.casino_lines = ["Not enough cash to wager."]
        return
    game.cash -= wager
    reels = [random.choice(["7", "BAR", "CHERRY"]) for _ in range(3)]
    if reels == ["7", "7", "7"]:
        win = wager * 4
        game.cash += win
        game.reputation = min(100, game.reputation + 2)
        res = f"TRIPLE 7s. +${win:,} & +2 REP."
    elif len(set(reels)) == 1:
        win = int(wager * 2.5)
        game.cash += win
        res = f"Three of a kind. +${win:,}."
    else:
        res = f"No match. Lost ${wager:,}."
    game.casino_bet = min(game.casino_bet, game.cash)
    game.casino_lines = [f"SLOTS: [ {reels[0]} ] [ {reels[1]} ] [ {reels[2]} ]", res]


# ui stuff

UI_TIME = 0.0
SCREEN_WIPE = 0.0
LAST_STATE = None
CLICK_TARGETS = []


def begin_frame_clicks():
    CLICK_TARGETS.clear()


def register_click(rect, action, enabled=True):
    if enabled:
        CLICK_TARGETS.append((pygame.Rect(rect), action))


def update_ui(dt, state):
    global UI_TIME, SCREEN_WIPE, LAST_STATE
    UI_TIME += dt
    if LAST_STATE is not None and LAST_STATE != state:
        SCREEN_WIPE = 1.0
    LAST_STATE = state
    if SCREEN_WIPE > 0:
        SCREEN_WIPE = max(0.0, SCREEN_WIPE - dt * 7.0)
    if game.toast_timer > 0:
        game.toast_timer = max(0.0, game.toast_timer - dt)
        if game.toast_timer == 0:
            game.toast_msg = None


def get_mouse_pt():
    if not pygame.mouse.get_focused():
        return None
    lx, ly = window_to_logical(pygame.mouse.get_pos())
    return (lx, ly) if 0 <= lx < LOGICAL_WIDTH and 0 <= ly < LOGICAL_HEIGHT else None


def draw_panel(rect, alpha=232, border=BORDER_CREAM, fill=PANEL_FILL):
    s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    s.fill((*fill, alpha))
    canvas.blit(s, rect.topleft)
    pygame.draw.rect(canvas, border, rect, 2)


def draw_rule(x1, y, x2, color=MUTED_TEAL):
    pygame.draw.line(canvas, color, (x1, y), (x2, y), 1)


def draw_selector(x, y, color=ANTIQUE_GOLD):
    shift = int(math.sin(UI_TIME * 6.0) * 1.5)
    if _resolve_asset_path("selection_cursor.png"):
        cur = get_asset("selection_cursor.png", (16, 16), int(UI_TIME * 1000))
        canvas.blit(cur, (x + shift, y - 4))
    else:
        pygame.draw.rect(canvas, color, (x + shift, y, 7, 7))


def draw_menu_btn(rect, label, tag="", hovered=False, disabled=False, accent=ANTIQUE_GOLD, action=None):
    active = hovered and not disabled
    bg = (28, 34, 48) if active else (14, 16, 22)
    bc = accent if active else ((70, 76, 90) if disabled else (225, 214, 190))

    s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    s.fill((*bg, 224))
    canvas.blit(s, rect.topleft)

    pygame.draw.rect(canvas, bc, rect, 2 if active else 1)
    if not disabled:
        pygame.draw.line(canvas, accent if active else (64, 70, 86), (rect.x + 2, rect.y + 2), (rect.right - 3, rect.y + 2), 1)

    tx = rect.x + 12
    if active:
        draw_selector(rect.x + 9, rect.centery - 3, accent)
        tx = rect.x + 28
    tag_w = (FONT_SMALL.size(tag)[0] + 14) if tag else 0
    if label:
        draw_text_in_rect(
            pygame.Rect(tx, rect.y, max(24, rect.right - tag_w - 8 - tx), rect.height),
            label,
            font=FONT_MAIN,
            color=DIM_INK if disabled else (TEXT_WHITE if active else TEXT_CREAM),
            pad_x=0,
            pad_y=0,
            align="left" if tag else "center",
            valign="center",
            max_lines=1,
        )
    if tag:
        draw_text_in_rect(
            pygame.Rect(rect.right - tag_w - 6, rect.y, tag_w, rect.height),
            tag,
            font=FONT_SMALL,
            color=DIM_INK if disabled else accent,
            pad_x=0,
            pad_y=0,
            align="right",
            valign="center",
            max_lines=1,
        )
    if action is not None:
        register_click(rect, action, enabled=not disabled)


def draw_overlay_hud():
    if game.toast_msg:
        tb = pygame.Rect(LOGICAL_WIDTH - 356, 14, 316, 34)
        draw_panel(tb, alpha=250, border=ANTIQUE_GOLD, fill=PANEL_FILL)
        notif = get_asset("notification.png", (18, 18))
        canvas.blit(notif, (tb.x + 8, tb.y + 8))
        draw_text_in_rect(pygame.Rect(tb.x + 30, tb.y, tb.width - 36, tb.height), game.toast_msg, FONT_SMALL, TEXT_CREAM, pad_x=2, pad_y=0, valign="center", max_lines=1)
    if SCREEN_WIPE > 0.05:
        ws = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
        ws.fill((*RPG_BLACK, int(SCREEN_WIPE * 140)))
        canvas.blit(ws, (0, 0))
    if HAS_CUSTOM_CURSOR and pygame.mouse.get_focused():
        lx, ly = window_to_logical(pygame.mouse.get_pos())
        if 0 <= lx < LOGICAL_WIDTH and 0 <= ly < LOGICAL_HEIGHT:
            canvas.blit(get_asset("cursor.png", (24, 24)), (lx, ly))


# action execution

def buy_upgrade(idx):
    k = list(UPGRADES_DEF.keys())[idx]
    u = UPGRADES_DEF[k]
    if not u["purchased"] and game.cash >= u["cost"]:
        game.cash -= u["cost"]
        u["purchased"] = True
        if k == "capacity":
            game.capacity += 15
        game.notify(f"Installed {u['name']}.")
        save_progress()


def hire_associate(idx):
    k = list(ASSOCIATES_DEF.keys())[idx]
    a = ASSOCIATES_DEF[k]
    if not a["hired"] and game.cash >= a["hire"]:
        game.cash -= a["hire"]
        a["hired"] = True
        game.notify(f"Hired {a['name'].split(' ')[0]}.")
        save_progress()


def market_buy(idx):
    k = list(CARGO_MARKET.keys())[idx]
    it = CARGO_MARKET[k]
    cost = int(round(it["buy_price"] * game.market_fluctuations[k]))
    used = sum(game.inventory.get(x, 0) * CARGO_MARKET[x]["weight"] for x in game.inventory)
    if game.cash < cost:
        game.notify("Not enough cash.")
        return
    if used + it["weight"] > game.capacity:
        game.notify("Warehouse full.")
        return
    game.cash -= cost
    game.inventory[k] = game.inventory.get(k, 0) + 1


def market_sell(idx):
    k = list(CARGO_MARKET.keys())[idx]
    if game.inventory.get(k, 0) <= 0:
        game.notify("None in stock.")
        return
    it = CARGO_MARKET[k]
    pay = int(round(it["base_sell"] * game.market_fluctuations[k] * game.payout_multiplier()))
    game.cash += pay
    game.total_earned += pay
    game.inventory[k] -= 1


def launch_route(idx):
    rk = list(ROUTES_DEF.keys())[idx]
    rt = ROUTES_DEF[rk]
    cost = game.route_cost_for(rk)
    if not any(game.inventory.values()):
        game.transit_asset = "warehouse.jpg"
        game.transit_result_msg = "WAREHOUSE EMPTY"
        game.transit_reason_msg = "Buy contraband at the exchange before launching."
        game.state = "TRANSIT"
        return
    if game.cash < cost:
        game.notify(f"Need ${cost} for dispatch.")
        return

    game.cash -= cost
    shift_faction(rt["faction"], 5)
    mult = rt["mult"] * game.payout_multiplier()
    if ASSOCIATES_DEF["tiburon"]["hired"]:
        mult += 0.20

    val = sum(CARGO_MARKET[k]["base_sell"] * game.market_fluctuations[k] * q for k, q in game.inventory.items())
    bust_chance = game.route_bust_chance(rk)
    if random.uniform(0, 100) < bust_chance:
        loss_mult = 0.16 if ASSOCIATES_DEF["chicho"]["hired"] else 0.30
        lost = int(game.cash * loss_mult)
        game.cash = max(0, game.cash - lost)
        game.alert = min(100.0, game.alert + 20.0)
        game.detective_stage = min(4, game.detective_stage + 1)
        game.inventory.clear()
        game.transit_asset = "dea_bust.jpg"
        game.transit_result_msg = "DEA BUST — SHIPMENT SEIZED"
        game.transit_reason_msg = f"Bust risk {bust_chance:.0f}% triggered a raid. Lost ${lost:,}."
    else:
        earned = int(round(val * mult))
        game.cash += earned
        game.total_earned += earned
        game.total_shipments += 1
        game.reputation = min(100, game.reputation + 5)
        gain = rt["time"] * 3.0 * (0.75 if UPGRADES_DEF["radio"]["purchased"] else 1.0)
        game.alert = min(100.0, game.alert + gain)
        game.inventory.clear()
        game.transit_asset = rt["asset"]
        game.transit_result_msg = f"DELIVERED — +${earned:,}"
        game.transit_reason_msg = f"Paid ${cost} ({rt['faction']}). Payout {mult:.2f}x."

    game.turn += rt["time"]
    apply_turn_crew_and_factions(rt["time"])
    paid = settle_weekly_expenses()
    if paid:
        game.transit_reason_msg += f"  |  Crew paid: ${paid}."
    randomize_market()
    check_endings()
    game.state = "TRANSIT"


def lay_low():
    drop = random.randint(15, 25) + (4 if ASSOCIATES_DEF["manny"]["hired"] else 0)
    game.alert = max(0.0, game.alert - drop)
    game.turn += 1
    apply_turn_crew_and_factions(1)
    paid = settle_weekly_expenses()
    randomize_market()
    game.hub_status = f"Laid low (-{drop}% heat); salaries ${paid}."
    if not check_endings() and not maybe_trigger_event():
        save_progress()


def execute_action(action):
    global game
    if action == "TITLE_START":
        if os.path.exists(SAVE_FILE_PATH) and load_progress():
            game.state = "MAIN_HUB"
        else:
            game = start_fresh_run("CHAR_SELECT")
    elif action == "TITLE_NEW":
        game = start_fresh_run("CHAR_SELECT")
    elif action == "PICK_TONY":
        if game.selected_lead == "tony":
            game.protagonist, game.state = "tony", "INTRO"
        else:
            game.selected_lead = "tony"
    elif action == "PICK_JESSICA":
        if game.selected_lead == "jessica":
            game.protagonist, game.state = "jessica", "INTRO"
        else:
            game.selected_lead = "jessica"
    elif action == "INTRO_NEXT":
        if not game.intro_finished:
            game.intro_finished = True
            game.intro_line_idx = len(game.intro_lines) - 1
            game.intro_char_idx = len(game.intro_lines[-1])
        else:
            game.state = "MAIN_HUB"
            randomize_market()
            save_progress()
    elif action == "BACK_HUB":
        game.bj_active = False
        game.state = "MAIN_HUB"
        save_progress()
    elif action.startswith("GOTO:"):
        target = action.split(":", 1)[1]
        if target == "CASINO_SPLASH":
            game.casino_bet = min(100, max(0, game.cash))
            game.bj_active = False
        elif target == "CREW_MEETING":
            game.reset_meeting()
        game.state = target
    elif action == "LAY_LOW":
        lay_low()
    elif action == "SAVE":
        save_progress("Saved to savegame.json.")
    elif action == "EXIT_RUN":
        enter_ending("RETIREMENT" if game.cash >= 15000 else "PRISON")
    elif action.startswith("BUY_UPG:"):
        buy_upgrade(int(action.split(":", 1)[1]))
    elif action.startswith("HIRE_CREW:"):
        hire_associate(int(action.split(":", 1)[1]))
    elif action.startswith("MKT_BUY:"):
        market_buy(int(action.split(":", 1)[1]))
    elif action.startswith("MKT_SELL:"):
        market_sell(int(action.split(":", 1)[1]))
    elif action.startswith("ROUTE:"):
        launch_route(int(action.split(":", 1)[1]))
    elif action.startswith("EVENT:"):
        resolve_event_choice(int(action.split(":", 1)[1]))
    elif action == "CASINO_ENTER":
        game.state = "CASINO_TABLE"
    elif action == "BJ_START":
        start_blackjack()
    elif action == "BJ_HIT":
        game.bj_player.append(draw_card())
        if hand_val(game.bj_player) >= 21:
            finish_blackjack()
        else:
            game.casino_lines = [
                f"BLACKJACK (${game.bj_wager:,}) | Dealer: [{game.bj_dealer[0][0]}{game.bj_dealer[0][1]}] [??]",
                f"You: {fmt_cards(game.bj_player)} ({hand_val(game.bj_player)}) — [H] Hit  [S] Stand",
            ]
    elif action == "BJ_STAND":
        finish_blackjack()
    elif action == "ROULETTE":
        play_roulette()
    elif action == "SLOTS":
        play_slots()
    elif action == "BET_UP":
        game.casino_bet = min(game.cash, game.casino_bet + 50)
    elif action == "BET_DN":
        game.casino_bet = max(0, min(game.cash, game.casino_bet - 50))
    elif action == "MEETING_ADVANCE":
        hired = game.hired_crew_keys()
        if not hired or (game.problems <= 0 and not game.meeting_done) or game.meeting_done:
            game.state = "MAIN_HUB"
            save_progress()
        elif game.meeting_step_idx == -1:
            game.meeting_step_idx = 0
            game.meeting_step_timer = 0
    elif action.startswith("MAP_SEL:"):
        game.selected_map_faction = action.split(":", 1)[1]
    elif action == "TRANSIT_NEXT":
        if game.victory_type:
            enter_ending(game.victory_type, game.ending_reason)
        elif not maybe_trigger_event():
            game.state = "MAIN_HUB"
            save_progress()
    elif action == "RESTART":
        clear_saved_memory()
        game = start_fresh_run("TITLE")
    elif action == "QUIT":
        clear_saved_memory()
        pygame.quit()
        sys.exit()


# screens

def draw_title():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("skyline.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    veil = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
    veil.fill((*RPG_BLACK, 110))
    canvas.blit(veil, (0, 0))

    logo = get_asset("logo.gif", (420, 170), int(UI_TIME * 1000))
    canvas.blit(logo, logo.get_rect(center=(LOGICAL_WIDTH // 2, 162)))
    sub = render_text(FONT_HEADING, "MIAMI 1983", ANTIQUE_GOLD)
    canvas.blit(sub, sub.get_rect(center=(LOGICAL_WIDTH // 2, 266)))

    mp = get_mouse_pt()
    has_save = os.path.exists(SAVE_FILE_PATH)
    box = pygame.Rect(LOGICAL_WIDTH // 2 - 160, 344, 320, 48)
    draw_menu_btn(
        box,
        "CONTINUE  [ENTER]" if has_save else "START RUN  [ENTER]",
        "",
        mp is not None and box.collidepoint(mp),
        accent=ANTIQUE_GOLD,
        action="TITLE_START",
    )
    if has_save:
        nb = pygame.Rect(LOGICAL_WIDTH // 2 - 120, 404, 240, 38)
        draw_menu_btn(nb, "NEW RUN  [N]", "", mp is not None and nb.collidepoint(mp), accent=NEON_PINK, action="TITLE_NEW")


def draw_char_select():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("skyline.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    veil = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
    veil.fill((*RPG_BLACK, 165))
    canvas.blit(veil, (0, 0))
    mp = get_mouse_pt()

    top_bar = pygame.Rect(44, 20, 872, 60)
    draw_panel(top_bar)
    draw_text_in_rect(top_bar, "CHOOSE LEAD  —  [1/2] or Click   [ENTER] Confirm", FONT_HEADING, ANTIQUE_GOLD, pad_x=20, pad_y=0, valign="center", max_lines=1)

    specs = [
        ("tony", "TONY", "Street instincts, sharp tongue, fast moves.", pygame.Rect(44, 102, 424, 388), "PICK_TONY"),
        ("jessica", "JESSICA", "Calculated leverage, calm poise, sharp books.", pygame.Rect(492, 102, 424, 388), "PICK_JESSICA"),
    ]
    for key, title, desc, r, act in specs:
        sel = game.selected_lead == key
        hov = mp is not None and r.collidepoint(mp)
        draw_panel(r, border=ANTIQUE_GOLD if sel else (TEAL_BRIGHT if hov else DIM_INK), fill=PANEL_HIGHLIGHT if sel else PANEL_FILL)
        port_rect = pygame.Rect(r.x + 20, r.y + 24, 124, 124)
        canvas.blit(get_asset(f"{key}.png", (124, 124)), port_rect.topleft)
        pygame.draw.rect(canvas, ANTIQUE_GOLD if sel else DIM_INK, port_rect, 1)

        info_rect = pygame.Rect(r.x + 156, r.y + 24, r.width - 176, 152)
        draw_text_in_rect(pygame.Rect(info_rect.x, info_rect.y, info_rect.width, 30), title, FONT_HEADING, TEXT_WHITE if sel else TEXT_CREAM, pad_x=0, pad_y=0, max_lines=1)
        draw_text_in_rect(pygame.Rect(info_rect.x, info_rect.y + 34, info_rect.width, 54), desc, FONT_SMALL, TEXT_CREAM, pad_x=0, pad_y=0, max_lines=2)
        draw_text_in_rect(pygame.Rect(info_rect.x, info_rect.y + 92, info_rect.width, 64), PROTAGONIST_VOICE[key]["line"], FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, max_lines=3)

        draw_rule(r.x + 20, r.y + 202, r.right - 20)
        draw_text_in_rect(
            pygame.Rect(r.x + 20, r.y + 220, r.width - 40, 44),
            "[SELECTED — ENTER]" if sel else "Click to select",
            FONT_MAIN,
            ANTIQUE_GOLD if sel else DIM_INK,
            pad_x=0,
            pad_y=0,
            valign="center",
            max_lines=1,
        )
        register_click(r, act)


def draw_intro():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("intro_sunset.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    if not game.intro_finished:
        game.intro_timer += 1
        if game.intro_timer >= 2:
            game.intro_timer = 0
            game.intro_char_idx += 1
            if game.intro_char_idx > len(game.intro_lines[game.intro_line_idx]):
                game.intro_char_idx = 0
                game.intro_line_idx += 1
                if game.intro_line_idx >= len(game.intro_lines):
                    game.intro_finished = True

    
    text_area = pygame.Rect(88, 224, 784, 210)
    for i in range(min(game.intro_line_idx + 1, len(game.intro_lines))):
        txt = game.intro_lines[i] if i < game.intro_line_idx else game.intro_lines[i][: game.intro_char_idx]
        line_rect = pygame.Rect(text_area.x, text_area.y + i * 38, text_area.width, 32)
        draw_text_in_rect(line_rect, txt, FONT_MAIN, ANTIQUE_GOLD if i == 0 else TEXT_CREAM, pad_x=0, pad_y=0, max_lines=1)

    mp = get_mouse_pt()
    btn = pygame.Rect(text_area.right - 200, 428, 196, 36)
    draw_menu_btn(btn, "Continue [ENTER]", "", mp is not None and btn.collidepoint(mp), accent=ANTIQUE_GOLD, action="INTRO_NEXT")


def draw_main_hub():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("main_screen.jpg", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    mp = get_mouse_pt()
    used_cap = sum(game.inventory.get(k, 0) * CARGO_MARKET[k]["weight"] for k in game.inventory)

    hud = pygame.Rect(40, 16, 880, 74)
    draw_panel(hud, border=BORDER_CREAM)
    canvas.blit(get_asset("police_heat.png", (22, 22)), (hud.x + 14, hud.y + 12))
    top_line = (
        f"WK {game.turn}/{game.max_turns} [{campaign_phase(game.turn)}]  |  {game.protagonist.upper()}  |  "
        f"${game.cash:,}  |  REP {game.reputation}  |  HEAT {game.alert:.0f}%  |  CARGO {used_cap}/{game.capacity}"
    )
    draw_text_in_rect(pygame.Rect(hud.x + 44, hud.y + 8, hud.width - 56, 28), top_line, FONT_SMALL, TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)
    canvas.blit(get_asset("problem_alert.png", (22, 22)), (hud.x + 14, hud.y + 43))
    prob_line = (
        f"PROBLEMS {game.problems}/5 ({int(game.payout_multiplier() * 100)}%)  |  "
        f"DET: {DETECTIVE_STAGES[game.detective_stage]}  |  PAY ${game.weekly_salaries()}/WK  |  {game.hub_status}"
    )
    draw_text_in_rect(pygame.Rect(hud.x + 44, hud.y + 38, hud.width - 56, 28), prob_line, FONT_SMALL, DUSTY_CORAL if game.problems or game.detective_stage >= 2 else TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)

    panel = pygame.Rect(40, 102, 880, 418)
    draw_panel(panel)
    left = [
        ("[1] Black Market Exchange", "TRADE", "GOTO:MARKET", TEAL_BRIGHT),
        ("[2] Warehouse & Inventory", "CARGO", "GOTO:INVENTORY", TEAL_BRIGHT),
        ("[3] Launch Shipment", "RUN", "GOTO:SHIPMENT", TEAL_BRIGHT),
        ("[4] Equipment & Upgrades", "GEAR", "GOTO:UPGRADES", TEAL_BRIGHT),
        ("[5] Associates & Crew", "CREW", "GOTO:ASSOCIATES", TEAL_BRIGHT),
        ("[6] Lay Low", "QUIET", "LAY_LOW", TEAL_BRIGHT),
    ]
    right = [
        ("[7] Empire Stats & Lead", "STATS", "GOTO:STATS", ANTIQUE_GOLD),
        ("[8] Tangier's Casino", "CASINO", "GOTO:CASINO_SPLASH", NEON_PINK),
        ("[9] Crew Meeting", "MEET", "GOTO:CREW_MEETING", ANTIQUE_GOLD),
        ("[M] Tactical Map", "MAP", "GOTO:MAP_VIEW", ANTIQUE_GOLD),
        ("[F5] Save Progress", "SAVE", "SAVE", ANTIQUE_GOLD),
        ("[ESC] Retire / Exit", "EXIT", "EXIT_RUN", DUSTY_CORAL),
    ]
    for i, (lbl, tag, act, acc) in enumerate(left):
        r = pygame.Rect(60, 122 + i * 56, 412, 46)
        draw_menu_btn(r, lbl, tag, mp is not None and r.collidepoint(mp), accent=acc, action=act)
    for i, (lbl, tag, act, acc) in enumerate(right):
        r = pygame.Rect(488, 122 + i * 56, 412, 46)
        draw_menu_btn(r, lbl, tag, mp is not None and r.collidepoint(mp), accent=acc, action=act)


def draw_warehouse_shell():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("warehouse.jpg", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    box = pygame.Rect(52, 36, 856, 468)
    draw_panel(box)
    mp = get_mouse_pt()
    back_r = pygame.Rect(box.right - 134, box.bottom - 42, 112, 32)
    draw_menu_btn(back_r, "Back [B]", "", mp is not None and back_r.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")
    return box


def draw_market():
    box = draw_warehouse_shell()
    mp = get_mouse_pt()
    mult = game.payout_multiplier()
    canvas.blit(get_asset("market_intelligence.png", (24, 24)), (box.x + 22, box.y + 16))
    draw_text_in_rect(pygame.Rect(box.x + 54, box.y + 14, box.width - 76, 30), f"BLACK MARKET  —  ${game.cash:,}  ({mult:.2f}x)", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 22, box.y + 44, box.width - 44, 22), game.market_disruption, FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 22, box.y + 68, box.right - 22)

    inner_w = box.width - 44
    sell_w, buy_w, gap = 122, 122, 10
    row_w = inner_w - sell_w - buy_w - gap * 2

    for i, k in enumerate(CARGO_MARKET):
        it = CARGO_MARKET[k]
        fm = game.market_fluctuations[k]
        buy_p = int(round(it["buy_price"] * fm))
        sell_p = int(round(it["base_sell"] * fm * mult))
        owned = game.inventory.get(k, 0)
        y = box.y + 78 + i * 60
        row = pygame.Rect(box.x + 22, y, row_w, 50)
        draw_panel(row, alpha=230, border=DIM_INK)
        canvas.blit(get_asset(it["asset"], (30, 30)), (row.x + 10, row.y + 10))
        lbl = f"[{i+1}] {it['name']}  |  Own {owned}  |  WT {it['weight']}"
        draw_text_in_rect(pygame.Rect(row.x + 48, row.y, row.width - 56, row.height), lbl, FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)

        buy_r = pygame.Rect(row.right + gap, y, buy_w, 50)
        sell_r = pygame.Rect(buy_r.right + gap, y, sell_w, 50)
        draw_menu_btn(buy_r, f"Buy ${buy_p}", "", mp is not None and buy_r.collidepoint(mp), game.cash < buy_p, TEAL_BRIGHT, f"MKT_BUY:{i}")
        draw_menu_btn(sell_r, f"Sell ${sell_p}", "", mp is not None and sell_r.collidepoint(mp), owned <= 0, ANTIQUE_GOLD, f"MKT_SELL:{i}")

    draw_text_in_rect(pygame.Rect(box.x + 22, box.bottom - 42, 560, 32), "[1-5] Buy 1   [6-0] Sell 1   [B] Back", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)


def draw_inventory():
    box = draw_warehouse_shell()
    used = sum(game.inventory.get(k, 0) * CARGO_MARKET[k]["weight"] for k in game.inventory)
    canvas.blit(get_asset("shipment_status.png", (24, 24)), (box.x + 22, box.y + 18))
    draw_text_in_rect(pygame.Rect(box.x + 54, box.y + 14, box.width - 76, 32), f"WAREHOUSE  —  {used}/{game.capacity} UNITS   |   PROBLEMS {game.problems}/5", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 22, box.y + 56, box.right - 22)
    y = box.y + 76
    if not any(game.inventory.values()):
        draw_text_in_rect(pygame.Rect(box.x + 24, y, box.width - 48, 32), "No crates on the floor.", FONT_MAIN, DIM_INK, pad_x=0, pad_y=0, valign="center", max_lines=1)
    else:
        for k, qty in game.inventory.items():
            if qty <= 0:
                continue
            it = CARGO_MARKET[k]
            est = int(round(it["base_sell"] * game.market_fluctuations[k] * game.payout_multiplier() * qty))
            canvas.blit(get_asset(it["asset"], (30, 30)), (box.x + 24, y))
            draw_text_in_rect(pygame.Rect(box.x + 66, y, box.width - 96, 36), f"{it['name']}: {qty}u   (Est. ${est:,})", FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)
            y += 50
    draw_text_in_rect(pygame.Rect(box.x + 24, box.bottom - 42, 480, 32), f"Payroll Arrears: ${game.story_flags.get('payroll_arrears', 0):,}", FONT_SMALL, DUSTY_CORAL, pad_x=0, pad_y=0, valign="center", max_lines=1)


def draw_shipment():
    box = draw_warehouse_shell()
    mp = get_mouse_pt()
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 14, box.width - 48, 32), "LAUNCH SHIPMENT — SELECT ROUTE", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 24, box.y + 54, box.right - 24)
    for i, rk in enumerate(ROUTES_DEF):
        rt = ROUTES_DEF[rk]
        r = pygame.Rect(box.x + 24, box.y + 74 + i * 108, box.width - 48, 88)
        cost = game.route_cost_for(rk)
        risk = game.route_bust_chance(rk)
        can = game.cash >= cost
        hov = mp is not None and r.collidepoint(mp) and can
        draw_menu_btn(r, "", "", hovered=hov, disabled=not can, action=f"ROUTE:{i}")
        tx = r.x + 28 if hov else r.x + 14
        draw_text_in_rect(pygame.Rect(tx, r.y + 12, r.width - (tx - r.x) - 16, 30), f"[{i+1}] {rt['name']}", FONT_MAIN, TEXT_WHITE if hov else TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)
        meta = f"Cost: ${cost}   |   Risk: {risk:.0f}%   |   Time: {rt['time']} wk   |   Mult: {rt['mult']}x   |   {rt['faction']}"
        draw_text_in_rect(pygame.Rect(tx, r.y + 46, r.width - (tx - r.x) - 16, 26), meta, FONT_SMALL, TEAL_BRIGHT if can else DIM_INK, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.bottom - 42, 480, 32), "[1-3] Dispatch   [B] Back", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)


def draw_upgrades():
    box = draw_warehouse_shell()
    mp = get_mouse_pt()
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 14, box.width - 48, 32), "EQUIPMENT & UPGRADES", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 24, box.y + 54, box.right - 24)
    for i, k in enumerate(UPGRADES_DEF):
        u = UPGRADES_DEF[k]
        r = pygame.Rect(box.x + 24, box.y + 76 + i * 106, box.width - 48, 86)
        dis = u["purchased"] or game.cash < u["cost"]
        hov = mp is not None and r.collidepoint(mp) and not dis
        tag = "OWNED" if u["purchased"] else f"${u['cost']:,}"
        draw_menu_btn(r, f"[{i+1}] {u['name']}", tag, hov, dis, action=f"BUY_UPG:{i}")
        tx = r.x + 28 if hov else r.x + 14
        draw_text_in_rect(pygame.Rect(tx, r.y + 48, r.width - (tx - r.x) - 120, 26), u["effect"], FONT_SMALL, DUSTY_CORAL, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.bottom - 42, 480, 32), "[1-3] Buy   [B] Back", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)


def draw_associates():
    box = draw_warehouse_shell()
    mp = get_mouse_pt()
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 14, box.width - 48, 32), "ASSOCIATES & CREW", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 24, box.y + 54, box.right - 24)
    for i, k in enumerate(ASSOCIATES_DEF):
        a = ASSOCIATES_DEF[k]
        r = pygame.Rect(box.x + 24, box.y + 74 + i * 112, box.width - 48, 94)
        dis = a["hired"] or game.cash < a["hire"]
        draw_menu_btn(r, "", "", mp is not None and r.collidepoint(mp) and not dis, dis, action=f"HIRE_CREW:{i}")
        canvas.blit(get_asset(a["asset"], (70, 70)), (r.x + 14, r.y + 12))
        status = "HIRED" if a["hired"] else f"Hire ${a['hire']:,} | ${a['salary']}/wk"
        draw_text_in_rect(pygame.Rect(r.x + 100, r.y + 14, r.width - 116, 30), f"[{i+1}] {a['name']} — {status}", FONT_MAIN, TEAL_BRIGHT if a["hired"] else TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)
        draw_text_in_rect(pygame.Rect(r.x + 100, r.y + 48, r.width - 116, 30), a["perk"], FONT_SMALL, DUSTY_CORAL, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.bottom - 42, 480, 32), "[1-3] Hire   [B] Back", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)


def draw_casino_splash():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("casino_splash.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    mp = get_mouse_pt()
    box = pygame.Rect(160, 448, 460, 54)
    back = pygame.Rect(634, 448, 166, 54)
    draw_menu_btn(box, "Enter Tables  [ENTER]", "", mp is not None and box.collidepoint(mp), accent=ANTIQUE_GOLD, action="CASINO_ENTER")
    draw_menu_btn(back, "Leave  [B]", "", mp is not None and back.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")


def draw_casino_table():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("casino_table.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    mp = get_mouse_pt()
    box = pygame.Rect(68, 66, 824, 412)
    draw_panel(box)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 14, box.width - 48, 34), f"TANGIER'S  —  CASH ${game.cash:,}   |   WAGER ${game.casino_bet:,}", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 24, box.y + 54, box.right - 24)
    for i, line in enumerate(game.casino_lines[:5]):
        draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 74 + i * 44, box.width - 48, 38), line, FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)

    if game.bj_active:
        r_hit = pygame.Rect(92, 342, 180, 44)
        r_std = pygame.Rect(286, 342, 180, 44)
        draw_menu_btn(r_hit, "Hit [H]", "", mp is not None and r_hit.collidepoint(mp), accent=TEAL_BRIGHT, action="BJ_HIT")
        draw_menu_btn(r_std, "Stand [S]", "", mp is not None and r_std.collidepoint(mp), accent=ANTIQUE_GOLD, action="BJ_STAND")
    else:
        btns = [
            (pygame.Rect(92, 342, 175, 44), "[1] Blackjack", "BJ_START", NEON_PINK),
            (pygame.Rect(279, 342, 175, 44), "[2] Roulette", "ROULETTE", TEAL_BRIGHT),
            (pygame.Rect(466, 342, 175, 44), "[3] Slots", "SLOTS", ANTIQUE_GOLD),
            (pygame.Rect(653, 342, 96, 44), "-$50", "BET_DN", DIM_INK),
            (pygame.Rect(757, 342, 96, 44), "+$50", "BET_UP", DIM_INK),
        ]
        for r, lbl, act, acc in btns:
            draw_menu_btn(r, lbl, "", mp is not None and r.collidepoint(mp), accent=acc, action=act)
    r_leave = pygame.Rect(box.right - 134, box.bottom - 42, 112, 32)
    draw_menu_btn(r_leave, "Leave [B]", "", mp is not None and r_leave.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")


def draw_crew_meeting():
    canvas.fill(RPG_BLACK)
    canvas.blit(get_asset("meeting_room.png", (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    mp = get_mouse_pt()
    box = pygame.Rect(74, 76, 812, 392)
    draw_panel(box)
    canvas.blit(get_asset("crew_loyalty.png", (24, 24)), (box.x + 22, box.y + 18))
    draw_text_in_rect(pygame.Rect(box.x + 56, box.y + 14, box.width - 78, 34), f"CREW MEETING  —  PROBLEMS {game.problems}/5", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 22, box.y + 56, box.right - 22)
    hired = game.hired_crew_keys()
    body = pygame.Rect(box.x + 24, box.y + 76, box.width - 48, 230)
    if not hired:
        draw_text_in_rect(body, "No associates hired yet.", FONT_MAIN, DUSTY_CORAL, pad_x=0, pad_y=0, max_lines=2)
    elif game.meeting_step_idx == -1 and not game.meeting_done:
        draw_text_in_rect(body, "Press [ENTER] or click Run to hold the meeting.", FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, max_lines=2)
    elif not game.meeting_done:
        draw_text_in_rect(body, game.meeting_steps[game.meeting_step_idx], FONT_MAIN, TEXT_WHITE, pad_x=0, pad_y=0, max_lines=2)
        game.meeting_step_timer += 1
        if game.meeting_step_timer >= int(FPS * 0.45):
            game.meeting_step_timer = 0
            game.meeting_step_idx += 1
            if game.meeting_step_idx >= len(game.meeting_steps):
                cleared = min(game.problems, 1 + len(hired))
                game.problems = max(0, game.problems - cleared)
                game.alert = max(0.0, game.alert - 4.0 * len(hired))
                game.meeting_done = True
                game.meeting_outcome = [f"Cleared {cleared} problem(s). Heat trimmed."]
    else:
        draw_text_in_rect(body, "\n".join(game.meeting_outcome), FONT_MAIN, TEAL_BRIGHT, pad_x=0, pad_y=0, max_lines=4)
    r_act = pygame.Rect(box.x + 24, box.bottom - 46, 220, 34)
    r_back = pygame.Rect(box.right - 146, box.bottom - 46, 122, 34)
    draw_menu_btn(r_act, "Run / Done [ENTER]", "", mp is not None and r_act.collidepoint(mp), accent=ANTIQUE_GOLD, action="MEETING_ADVANCE")
    draw_menu_btn(r_back, "Back [B]", "", mp is not None and r_back.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")


def draw_event():
    canvas.fill(RPG_BLACK)
    mp = get_mouse_pt()
    box = pygame.Rect(88, 70, 784, 400)
    draw_panel(box, border=DUSTY_CORAL)
    ev = game.active_event
    if not ev:
        return
    canvas.blit(get_asset(ev["speaker"], (92, 92)), (box.x + 24, box.y + 24))
    draw_text_in_rect(pygame.Rect(box.x + 134, box.y + 20, box.width - 158, 34), ev["title"], FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 134, box.y + 54, box.width - 158, 24), f"{ev['speaker_name']}  —  {PROTAGONIST_VOICE[game.protagonist]['event_note']}", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(box.x + 134, box.y + 84, box.width - 158, 86), ev["desc"], FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, max_lines=3)
    for i, choice in enumerate(ev["choices"]):
        r = pygame.Rect(box.x + 24, box.y + 186 + i * 54, box.width - 48, 44)
        can = can_afford_event_choice(choice)
        draw_menu_btn(r, f"[{i+1}] {choice[0]}", "" if can else "LOCKED", mp is not None and r.collidepoint(mp), not can, DUSTY_CORAL, f"EVENT:{i}")


def draw_stats():
    canvas.fill(RPG_BLACK)
    mp = get_mouse_pt()
    box = pygame.Rect(42, 26, 876, 488)
    draw_panel(box)
    canvas.blit(get_asset(f"{game.protagonist}.png", (104, 104)), (box.x + 24, box.y + 20))
    draw_text_in_rect(pygame.Rect(box.x + 142, box.y + 20, box.width - 260, 36), f"EMPIRE STATS  —  {game.protagonist.upper()}", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    canvas.blit(get_asset("police_dossier.png", (72, 72)), (box.right - 98, box.y + 22))
    lines = [
        f"Cash: ${game.cash:,}   |   Earned: ${game.total_earned:,}   |   Runs: {game.total_shipments}",
        f"Rep: {game.reputation}/100   |   Heat: {game.alert:.1f}%   |   Detective: {DETECTIVE_STAGES[game.detective_stage]}",
        f"Upgrades: {', '.join(u['name'] for u in UPGRADES_DEF.values() if u['purchased']) or 'None'}",
        f"Crew: {', '.join(a['name'] for a in ASSOCIATES_DEF.values() if a['hired']) or 'Solo'}",
    ]
    for i, l in enumerate(lines):
        draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 142 + i * 30, box.width - 48, 26), l, FONT_SMALL, TEXT_CREAM, pad_x=0, pad_y=0, valign="center", max_lines=1)
    fx = box.x + 24
    for fname, fdef in FACTIONS_DEF.items():
        score = game.factions[fname]
        fbox = pygame.Rect(fx, box.y + 272, 270, 156)
        draw_panel(fbox, border=fdef["accent"], fill=fdef["bg"])
        canvas.blit(get_asset(fdef["emblem_asset"], (38, 38)), (fbox.x + 10, fbox.y + 10))
        canvas.blit(get_asset(fdef["leader_asset"], (38, 38)), (fbox.x + 54, fbox.y + 10))
        draw_text_in_rect(pygame.Rect(fbox.x + 98, fbox.y + 10, fbox.width - 108, 38), fname, FONT_SMALL, TEXT_WHITE, pad_x=0, pad_y=0, valign="center", max_lines=2)
        draw_text_in_rect(pygame.Rect(fbox.x + 10, fbox.y + 56, fbox.width - 20, 22), f"{faction_standing_label(score)} ({score:+d})", FONT_SMALL, fdef["accent"], pad_x=0, pad_y=0, valign="center", max_lines=1)
        draw_text_in_rect(pygame.Rect(fbox.x + 10, fbox.y + 82, fbox.width - 20, 64), fdef["voice"], FONT_SMALL, TEXT_CREAM, pad_x=0, pad_y=0, max_lines=3)
        fx += 282
    back_r = pygame.Rect(box.right - 134, box.bottom - 42, 112, 32)
    draw_menu_btn(back_r, "Back [B]", "", mp is not None and back_r.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")


def draw_map_view():
    canvas.fill(RPG_BLACK)
    mp = get_mouse_pt()
    box = pygame.Rect(44, 26, 872, 488)
    draw_panel(box)
    canvas.blit(get_asset("map.png", (596, 396)), (box.x + 18, box.y + 54))
    draw_text_in_rect(pygame.Rect(box.x + 18, box.y + 14, box.width - 36, 34), f"TACTICAL MAP  —  {campaign_phase(game.turn)} (WK {game.turn}/{game.max_turns})", FONT_HEADING, ANTIQUE_GOLD, pad_x=0, pad_y=0, valign="center", max_lines=1)
    rx = box.x + 630
    for idx, (fname, fdef) in enumerate(FACTIONS_DEF.items()):
        r = pygame.Rect(rx, box.y + 54 + idx * 124, 224, 112)
        sel = game.selected_map_faction == fname
        draw_panel(r, border=ANTIQUE_GOLD if sel else fdef["accent"], fill=PANEL_HIGHLIGHT if sel else PANEL_FILL)
        canvas.blit(get_asset(fdef["emblem_asset"], (34, 34)), (r.x + 10, r.y + 10))
        draw_text_in_rect(pygame.Rect(r.x + 50, r.y + 10, r.width - 60, 36), fname, FONT_SMALL, TEXT_WHITE, pad_x=0, pad_y=0, valign="center", max_lines=2)
        canvas.blit(get_asset("rival_influence.png", (18, 18)), (r.x + 10, r.y + 54))
        score = game.factions[fname]
        draw_text_in_rect(pygame.Rect(r.x + 34, r.y + 52, r.width - 44, 22), f"{faction_standing_label(score)} ({score:+d})", FONT_SMALL, fdef["accent"], pad_x=0, pad_y=0, valign="center", max_lines=1)
        draw_text_in_rect(pygame.Rect(r.x + 10, r.y + 78, r.width - 20, 24), fdef["district"], FONT_SMALL, DIM_INK, pad_x=0, pad_y=0, valign="center", max_lines=1)
        register_click(r, f"MAP_SEL:{fname}")

    f_sel = game.selected_map_faction
    info = f"{f_sel} ({FACTIONS_DEF[f_sel]['district']}): {FACTIONS_DEF[f_sel]['voice']}  |  Det: {DETECTIVE_STAGES[game.detective_stage]}"
    draw_text_in_rect(pygame.Rect(box.x + 18, box.bottom - 42, 710, 32), info, FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)
    back_r = pygame.Rect(box.right - 134, box.bottom - 42, 112, 32)
    draw_menu_btn(back_r, "Back [M]", "", mp is not None and back_r.collidepoint(mp), accent=TEAL_BRIGHT, action="BACK_HUB")


def draw_transit():
    canvas.fill(RPG_BLACK)
    bg = get_asset(game.transit_asset, (LOGICAL_WIDTH, LOGICAL_HEIGHT), int(UI_TIME * 1000))
    canvas.blit(bg, (0, 0))
    veil = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA)
    veil.fill((*RPG_BLACK, 115))
    canvas.blit(veil, (0, 0))

    mp = get_mouse_pt()
    box = pygame.Rect(92, 168, 776, 206)
    is_bust = "BUST" in game.transit_result_msg or "EMPTY" in game.transit_result_msg
    draw_panel(box, alpha=250, border=DANGER_RED if is_bust else ANTIQUE_GOLD, fill=PANEL_FILL)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 18, box.width - 48, 34), game.transit_result_msg, FONT_HEADING, TEXT_WHITE, pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_rule(box.x + 24, box.y + 56, box.right - 24)
    draw_text_in_rect(pygame.Rect(box.x + 24, box.y + 70, box.width - 48, 78), game.transit_reason_msg, FONT_MAIN, TEAL_BRIGHT if not is_bust else DUSTY_CORAL, pad_x=0, pad_y=0, max_lines=3)
    btn = pygame.Rect(box.right - 216, box.bottom - 48, 192, 36)
    draw_menu_btn(btn, "Continue [ENTER]", "", mp is not None and btn.collidepoint(mp), accent=ANTIQUE_GOLD, action="TRANSIT_NEXT")


def draw_ending():
    canvas.fill(RPG_BLACK)
    spec = ENDING_SPECS.get(game.victory_type, ENDING_SPECS["PRISON"])
    canvas.blit(get_asset(spec["bg"], (LOGICAL_WIDTH, LOGICAL_HEIGHT)), (0, 0))
    mp = get_mouse_pt()

    
    frame = pygame.Rect(114, 188, 732, 260)
    draw_text_in_rect(pygame.Rect(frame.x + 24, frame.y + 18, frame.width - 48, 36), spec["title"], FONT_HEADING, spec["color"], pad_x=0, pad_y=0, valign="center", max_lines=1)
    draw_text_in_rect(pygame.Rect(frame.x + 24, frame.y + 62, frame.width - 48, 74), game.ending_reason or spec["story"], FONT_MAIN, TEXT_CREAM, pad_x=0, pad_y=0, max_lines=3)
    draw_text_in_rect(pygame.Rect(frame.x + 24, frame.y + 146, frame.width - 48, 28), f"Cash ${game.cash:,}  |  Rep {game.reputation}  |  Runs {game.total_shipments}  |  Det: {DETECTIVE_STAGES[game.detective_stage]}", FONT_SMALL, TEAL_BRIGHT, pad_x=0, pad_y=0, valign="center", max_lines=1)

    r_btn = pygame.Rect(frame.x + 24, frame.bottom - 52, 180, 38)
    q_btn = pygame.Rect(frame.x + 218, frame.bottom - 52, 148, 38)
    draw_menu_btn(r_btn, "Restart [ENTER]", "", mp is not None and r_btn.collidepoint(mp), accent=ANTIQUE_GOLD, action="RESTART")
    draw_menu_btn(q_btn, "Quit [ESC]", "", mp is not None and q_btn.collidepoint(mp), accent=DUSTY_CORAL, action="QUIT")



# main loop

running = True
while running:
    dt = clock.tick(FPS) / 1000.0
    update_ui(dt, game.state)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if game.state not in ("TITLE", "ENDING") and game.victory_type is None:
                save_progress()
            else:
                clear_saved_memory()
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            lx, ly = window_to_logical(event.pos)
            for rect, act in reversed(CLICK_TARGETS):
                if rect.collidepoint((lx, ly)):
                    execute_action(act)
                    break

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT)):
                toggle_fullscreen()
                continue
            if event.key == pygame.K_F5 and game.state not in ("TITLE", "ENDING") and game.victory_type is None:
                execute_action("SAVE")
                continue
            if event.key == pygame.K_ESCAPE:
                if is_fullscreen:
                    toggle_fullscreen()
                elif game.state in ("TITLE", "ENDING"):
                    execute_action("QUIT")
                else:
                    execute_action("EXIT_RUN")
                continue

            if event.key == pygame.K_b and not (game.state == "CASINO_TABLE" and game.bj_active):
                if game.state in ("MARKET", "INVENTORY", "SHIPMENT", "UPGRADES", "ASSOCIATES", "STATS", "CASINO_SPLASH", "CASINO_TABLE", "CREW_MEETING"):
                    execute_action("BACK_HUB")
                    continue

            if event.key == pygame.K_m and game.state in ("MAIN_HUB", "MAP_VIEW"):
                game.state = "MAP_VIEW" if game.state == "MAIN_HUB" else "MAIN_HUB"
                continue

            if game.state == "TITLE":
                if event.key == pygame.K_RETURN:
                    execute_action("TITLE_START")
                elif event.key == pygame.K_n:
                    execute_action("TITLE_NEW")

            elif game.state == "CHAR_SELECT":
                if event.key in (pygame.K_LEFT, pygame.K_1):
                    game.selected_lead = "tony"
                elif event.key in (pygame.K_RIGHT, pygame.K_2):
                    game.selected_lead = "jessica"
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    game.protagonist, game.state = game.selected_lead, "INTRO"

            elif game.state == "INTRO":
                if event.key == pygame.K_RETURN:
                    execute_action("INTRO_NEXT")

            elif game.state == "MAIN_HUB":
                mapping = {
                    pygame.K_1: "GOTO:MARKET", pygame.K_2: "GOTO:INVENTORY", pygame.K_3: "GOTO:SHIPMENT",
                    pygame.K_4: "GOTO:UPGRADES", pygame.K_5: "GOTO:ASSOCIATES", pygame.K_7: "GOTO:STATS",
                    pygame.K_6: "LAY_LOW", pygame.K_8: "GOTO:CASINO_SPLASH", pygame.K_9: "GOTO:CREW_MEETING",
                }
                if event.key in mapping:
                    execute_action(mapping[event.key])

            elif game.state == "CASINO_SPLASH" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                execute_action("CASINO_ENTER")

            elif game.state == "CASINO_TABLE":
                if event.key in (pygame.K_UP, pygame.K_EQUALS, pygame.K_PLUS) and not game.bj_active:
                    execute_action("BET_UP")
                elif event.key in (pygame.K_DOWN, pygame.K_MINUS) and not game.bj_active:
                    execute_action("BET_DN")
                elif game.bj_active:
                    if event.key == pygame.K_h:
                        execute_action("BJ_HIT")
                    elif event.key == pygame.K_s:
                        execute_action("BJ_STAND")
                else:
                    if event.key == pygame.K_1:
                        execute_action("BJ_START")
                    elif event.key == pygame.K_2:
                        play_roulette()
                    elif event.key == pygame.K_r:
                        play_roulette("RED")
                    elif event.key == pygame.K_3:
                        execute_action("SLOTS")

            elif game.state == "CREW_MEETING" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                execute_action("MEETING_ADVANCE")

            elif game.state == "SPONTANEOUS_EVENT" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                execute_action(f"EVENT:{event.key - pygame.K_1}")

            elif game.state == "UPGRADES" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                buy_upgrade(event.key - pygame.K_1)

            elif game.state == "ASSOCIATES" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                hire_associate(event.key - pygame.K_1)

            elif game.state == "MARKET":
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    market_buy(event.key - pygame.K_1)
                sell_map = {pygame.K_6: 0, pygame.K_7: 1, pygame.K_8: 2, pygame.K_9: 3, pygame.K_0: 4}
                if event.key in sell_map:
                    market_sell(sell_map[event.key])

            elif game.state == "SHIPMENT" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                launch_route(event.key - pygame.K_1)

            elif game.state == "TRANSIT" and event.key == pygame.K_RETURN:
                execute_action("TRANSIT_NEXT")

            elif game.state == "ENDING":
                clear_saved_memory()
                if event.key == pygame.K_ESCAPE:
                    execute_action("QUIT")
                elif event.key == pygame.K_RETURN:
                    execute_action("RESTART")

    begin_frame_clicks()
    draw_dispatch = {
        "TITLE": draw_title, "CHAR_SELECT": draw_char_select, "INTRO": draw_intro,
        "MAIN_HUB": draw_main_hub, "MARKET": draw_market, "INVENTORY": draw_inventory,
        "SHIPMENT": draw_shipment, "UPGRADES": draw_upgrades, "ASSOCIATES": draw_associates,
        "CASINO_SPLASH": draw_casino_splash, "CASINO_TABLE": draw_casino_table,
        "CREW_MEETING": draw_crew_meeting, "SPONTANEOUS_EVENT": draw_event,
        "STATS": draw_stats, "MAP_VIEW": draw_map_view, "TRANSIT": draw_transit, "ENDING": draw_ending,
    }
    draw_dispatch[game.state]()
    draw_overlay_hud()
    present()