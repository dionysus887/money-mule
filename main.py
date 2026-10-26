import os 
import random
import sys
import time

# Art stuff (Used ai for the the skyline art and etc)
TITLE_ART = r"""
  ███╗   ███╗██████╗ ███╗   ██╗███████╗██╗   ██╗    ███╗   ███╗██╗   ██╗██╗     ███████╗
  ████╗ ████║██╔══██╗████╗  ██║██╔════╝╚██╗ ██╔╝    ████╗ ████║██║   ██║██║     ██╔════╝
  ██╔████╔██║██║  ██║██╔██╗ ██║█████╗   ╚████╔╝     ██╔████╔██║██║   ██║██║     █████╗  
  ██║╚██╔╝██║██║  ██║██║╚██╗██║██╔══╝    ╚██╔╝      ██║╚██╔╝██║██║   ██║██║     ██╔══╝  
  ██║ ╚═╝ ██║██████╔╝██║ ╚████║███████╗   ██║       ██║ ╚═╝ ██║╚██████╔╝███████╗███████╗
  ╚═╝     ╚═╝╚═════╝ ╚═╝  ╚═══╝╚══════╝   ╚═╝       ╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚══════╝

            "MIAMI, 1983 — EVERY EMPIRE STARTS SOMEWHERE."
"""

SKYLINE_ART = r"""
         /\          /\       /\              ___     
        /  \        /  \     /  \            |   |    
       /    \      /    \   /    \   ______  |   |    
      /      \____/      \_/      \_|      \_|   |____
     |        |  |        |        | |      |     |    |
     |   __   |  |   __   |   __   | |   __ |     |    |
     |  |  |  |  |  |  |  |  |  |  | |  |  ||     |    |
====---------------------------------------------------=====
"""

SPEEDBOAT_ART = r"""
_.-^^---....,,--_
   _-------- - - --'''                 --._
  (_x_x_x_x_x_x_x_x_x_x_x_x_x_x_x_x_x_x_x_\
   `""-._                                   `-.
         `-._                                  `-.
              `-._                                `-.
                  `-._                               `-.
                      `-._------------------------------`
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
"""

CARGO_SHIP_ART = r"""
|    |    |
       _|_  _|_  _|_
     *|   ||   ||   |*
   _____________________
  |                     |  __
  |    MIAMI FREIGHT    | |__|
  |_____________________|______
  \___________________________/
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
"""

DEA_ART = r"""
__..---..__
   .-'           '-.
  /   ____   ____   \
 |   /    \ /    \   |  [DEA PATROL VESSEL]
 |   \    / \    /   |  "FEDERAL INTERCEPTION UNIT"
  \   '----' '----'   /
   '-._________.---'
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
"""

# Game definitions and data

CARGO_MARKET = {
    "cigars": {
        "name": "Habana Cigars",
        "buy_price": 45,
        "base_sell": 95,
        "weight": 1,
        "risk": 1.0,
        "desc": "Hand-rolled premium tobacco from the island.",
    },
    "rum": {
        "name": "Vintage Rum",
        "buy_price": 120,
        "base_sell": 250,
        "weight": 2,
        "risk": 1.2,
        "desc": "Aged Caribbean spirits, highly sought after in clubs.",
    },
    "coffee": {
        "name": "Peruvian Cofee",
        "buy_price": 80,
        "base_sell": 165,
        "weight": 2,
        "risk": 1.1,
        "desc": "Rich dark roast beans, pure stimulant gold.",
    },
    "relics": {
        "name": "Emerald Relics",
        "buy_price": 400,
        "base_sell": 850,
        "weight": 4,
        "risk": 1.6,
        "desc": "Smuggled gemstones of questionable provenance.",
    },
    "textiles": {
        "name": "Silk and Textiles",
        "buy_price": 200,
        "base_sell": 410,
        "weight": 3,
        "risk": 1.3,
        "desc": "High-end European fabrics for local syndicates.",
    },
}

ROUTES_DEF = {
    "speedboat": {
        "name": "Speedboat (Biscayne Bay Run)",
        "time_cost": 1,
        "base_bust": 12,
        "cost": 150,
        "payout_mult": 1.4,
        "desc": "Fast, agile, but watched closely by the Coast Guard.",
        "req_upgrade": None,
    },
    "van": {
        "name": "Cargo Van (Downtown Highway)",
        "time_cost": 1,
        "base_bust": 6,
        "cost": 75,
        "payout_mult": 1.1,
        "desc": "Steady and unremarkable. Lower risk, modest profit.",
        "req_upgrade": None,
    },
    "freighter": {
        "name": "Night Freighter (Open Atlantic)",
        "time_cost": 2,
        "base_bust": 20,
        "cost": 500,
        "payout_mult": 2.2,
        "desc": "Massive cargo capacity, high operating cost, severe risk.",
        "req_upgrade": None,
    },
    "charter": {
        "name": "Private Charter (Bahama Air-Drop)",
        "time_cost": 2,
        "base_bust": 15,
        "cost": 1200,
        "payout_mult": 3.2,
        "desc": "Elite aviation route. Unlocks at Kingpin reputation.",
        "req_upgrade": "private_strip",
    },
}

UPGRADES_DEF = {
    "capacity": {
        "name": "Reinforced Cargo Hold",
        "cost": 800,
        "effect": "Increases max cargo capacity by +15 units.",
        "type": "capacity",
        "value": 15,
        "purchased": False,
    },
    "radio": {
        "name": "Encrypted Comms Radio",
        "cost": 650,
        "effect": "Reduces police alert growth from shipments by 25%",
        "type": "comms",
        "value": 0.25,
        "purchased": False,
    },
    "fast_boat": {
        "name": "Twin-Engine Midnight Interceptor",
        "cost": 2000,
        "effect": "Reduces Speedboat and Freighter bust risk by 10%.",
        "type": "boat",
        "value": 0.10,
        "purchased": False,
    },
    "private_strip": {
        "name": "Private Airstrip and Contacts",
        "cost": 5000,
        "effect": "Unlocks the lucrative Private Charter delivery route.",
        "type": "route",
        "value": "charter",
        "purchased": False,
    },
    "front_club": {
        "name": "Ocean Drive Nightclube (Front)",
        "cost": 7500,
        "effect": (
            "Generates $400 - $800 passive cash and lowers alert each turn."
        ),
        "type": "front",
        "value": 600,
        "purchased": False,
    },
}

ASSOCIATES_DEF = {
    "manny": {
        "name": "Manny (The Fixer)",
        "hire_cost": 1000,
        "salary": 150,
        "perk": "Lowers police alert by 5% every turn.",
        "hired": False,
    },
    "chicho": {
        "name": "Chicho (Muscle & Enforcer)",
        "hire_cost": 1500,
        "salary": 250,
        "perk": "Protects against rival crew attacks and lowers bust losses.",
        "hired": False,
    },
    "el_tiburon": {
        "name": "El Tiburón (Master Smuggler)",
        "hire_cost": 3000,
        "salary": 450,
        "perk": "Boosts all shipment payouts by 20%.",
        "hired": False,
    },
}

MYSTERIOUS_QUOTES = [
    (
        '"The first rule of Miami: You never trust anyone who smiles too'
        ' much, compadre."'
    ),
    (
        '"Money, power, women... in this city, you get the power first, then'
        ' you get the money."'
    ),
    (
        '"Every kilo tells a story. Make sure yours has a happy ending."'
    ),
    (
        '"The DEA is just another department store, chico. Everyone has a'
        ' price."'
    ),
]

# Game state manager

class GameState:
    def __init__(self):
        self.cash = 2000
        self.capacity = 25
        self.reputation = 15
        self.alert = 5.0
        self.turn = 1
        self.max_turns = 30
        self.inventory = {} 
        self.upgrades = list(UPGRADES_DEF.keys())
        self.associates = list(ASSOCIATES_DEF.keys())
        self.history = []
        self.market_fluctuations = {k: 1.0 for k in CARGO_MARKET}
        self.game_over = False
        self.victory_type = None

# Utility Functions

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_divider(char="-", length=70):
    print(char * length)

def print_slow(text, delay=0.01):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def get_int_input(prompt, min_val=None, max_val=None):
    while True:
        try:
            val = int(input(prompt))
            if min_val is not None and val < min_val:
                print(f"[-] Error: Value must be atleast {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"[-] Error: Value cannot exceed {max_val}.")
                continue
            return val
        except ValueError:
            print("[-] Error: Please enter a valid whole number.")

def get_choice(prompt, valid_options):
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid_options:
            return choice
        print(
            f"[-] Invalid selection. Choose from: {', '.join(valid_options)}"
        )

# UI and Screen stuff muehehehehhe

def show_title_screen():
    clear_screen()
    print(TITLE_ART)
    print(SKYLINE_ART)
    print("\n" + "-" * 70)
    print(" PRESS ENTER TO START YOUR ASCENT TO POWER...")
    print("-" * 70)
    input()

def render_status_bar(state):
    print_divider("-")
    print(
        f" CASH: ${state.cash:,}   |   REPUTATION: {state.reputation}"
        f"   |   POLICE ALERT: {state.alert:.1f}%"
    )

    used_cap = sum(
        state.inventory.get(k, 0) * CARGO_MARKET[k]["weight"]
        for k in state.inventory
    )
    print(
      f" CARGO CAPACITY: {used_cap}/{state.capacity} units|   ACTIVE"
      f" ASSOCIATES: {sum(1 for a in ASSOCIATES_DEF if ASSOCIATES_DEF[a]['hired'])}"  
    )
    print_divider("-")

def show_mysterious_dealer_encounter():
    clear_screen()
    print(CARGO_SHIP_ART)
    print("\n[SHADY ENCOUNTER AT PIER 4]")
    quote = random.choice(MYSTERIOUS_QUOTES)
    print_slow(f"\mA man in a sharp white linen suit steps from the shadows.")
    print_slow(f"He exhales a thick plume of smoke from a Cuban cigar.")
    print_slow(f"He looks at you with cold, calculating eyes and says:\n")
    print_slow(f"   {quote}\n")
    print_slow(
        f"He nods approvingly, slips a small tip into your pocket, and vanishes."
    )
    input("\nPress Enter to return to the docks...")

# Market and inventory

def update_market_fluctuations(state):
    for k in CARGO_MARKET:
        state.market_fluctuations[k] = round(random.uniform(0.75, 1.35), 2)

def visit_black_market(state):
    while True:
        clear_screen()
        print_divider("-")
        print(" [1] BLACK MARKET CONTRABAND EXCHANGE")
        print_divider("-")
        print(f" Your Cash: ${state.cash:,}")
        used_cap = sum(
            state.inventory.get(k, 0) * CARGO_MARKET[k]["weight"]
            for k in state.inventory
        )
        print(f" Cargo Capacity: {used_cap}/{state.capacity} units")
        print("\nAvailable Commodities (Market prices flutuate)")

        keys = list(CARGO_MARKET.keys())
        for idx, k in enumerate(keys, 1):
            item = CARGO_MARKET[k]
            mult = state.market_fluctuations[k]
            current_buy = int(item["buy_price"] * mult)
            current_sell = int(item["base_sell"] * mult)
            print(
                f" [{idx}] {item['name']} — Buy: ${current_buy} | Sell:"
                f" ${current_sell} | Wt: {item['weight']} | {item['desc']}"
            )

        print(f" [0] Return to Docks")
        print_divider("-")

        choice = get_int_input(
            "Select commodity to buy/sell (0 to exit): ", 0, len(keys)
        )
        if choice == 0:
            break

        selected_key = keys[choice - 1]
        item = CARGO_MARKET[selected_key]
        mult = state.market_fluctuations[selected_key]
        current_buy = int(item["buy_price"] * mult)

        print(
            f"\nSelected: {item['name']} (Cost: ${current_buy} per unit, Weight:"
            f" {item['weight']} each)"
        )
        print(
            f"You currently own: {state.inventory.get(selected_key, 0)} units."
        )
        print(" [1] Buy Cargo")
        print(" [2] Sell Cargo")
        print(" [3] Cancel")

        action = get_int_input("Choose action: ", 1, 3)

        if action == 1:
            max_afford = state.cash // current_buy if current_buy > 0 else 0
            free_cap = (
                state.capacity
                - sum(
                    state.inventory.get(k, 0) * CARGO_MARKET[k]["weight"]
                    for k in state.inventory
                )
            ) // item["weight"]
            max_buy = min(max_afford, free_cap)

            print(
                f"\nYou can afford up yo {max_afford} units, space allows"
                f" {free_cap} units (Max possible: {max_buy})."
            )
            qty = get_int_input(
                "Enter quantity to purchase (0 to cancel): ",
                0,
                max(0, max_buy),
            )
            if qty > 0:
                total_cost = qty * current_buy
                state.cash -= total_cost
                state.inventory[selected_key] = (
                    state.inventory.get(selected_key, 0) + qty
                )
                print_slow(
                    f"\n[+] Purchased {qty}x {item['name']} for"
                    f" ${total_cost:,}"
                )
                input("\nPress Enter to continue...")

        elif action == 2:
            owned = state.inventory.get(selected_key, 0)
            if owned <= 0:
                print("\n[-] You don't have any of this item to sell.")
                input("\nPress Enter to continue...")
                continue

            current_sell - int(item["base_sell"] * mult)
            qty = get_int_input(
                f"Enter quantity to sell (You Have{owned}: ", 0, owned
            )
            if qty > 0:
                total_revenue = qty * current_sell
                state.cash += total_revenue
                state.inventory[selected_key] -= qty
                if state.inventory[selected_key] <= 0:
                    del state.inventory[selected_key]
                print_slow(
                    f"\n[+] Sold {qty}x {item['name']} locally for"
                    f" ${total_revenue:,}."
                )
                input("\nPress Enter to continue...")

def inspect_inventory(state):
    clear_screen()
    print_divider("-")
    print(" [2] CURRENT INVENTORY & WAREHOUSE")
    print_divider("-")
    used_cap = sum(
        state.inventory.get(k, 0) * CARGO_MARKET[k]["weight"]
        for k in state.inventory
    )  
    print(f" Storage Used: {used_cap} / {state.capacity} units")
    print(f" Total Cash: ${state.cash:,}")
    print(f" Reputation Score: {state.reputation}")
    print(f" Police Alert Level: {state.alert:.1f}%\n")

    if not state.inventory:
        print(" Your warehouse is currently empty.")
    else:
        print(f"{'Commodity':<25} | {'Quantity':<10} | {'Est. Value':<10}")
        print("-" * 55) 
        for k, qty in state.inventory.items():
            if qty > 0:
                item = CARGO_MARKET[k]
                est_val = int(
                    item["base_sell"] * state.market_fluctuations[k] * qty
                )
                print(f"{item['name']:<25} | {qty:<10} | ${est_val:,}")

    print_divider("-")
    input("\nPress Enter to return to the docks...")

# Shipments and routes

def prepare_shipment(state):
    if not state.inventory or sum(state.inventory.values()) == 0:
        print(
            "\n[-] You have no cargo in your inventory to ship! Visit the black"
            " market first."
        )
        input("\nPress Enter to continue...")
        return

    clear_screen()
    print_divider("-")
    print("[3] PREPARE & LAUNCH SHIPMENT")
    print_divider("-")
    print("Select a delivery route:")

    route_keys = list(ROUTES_DEF.keys())
    for idx, r_key in enumerate(route_keys, 1):
        route = ROUTES_DEF[r_key]
        locked = False
        if route["req_upgrade"] and route["req_upgrade"] not in state.upgrades:
            locked = True

        status_str = (
            "[LOCKED - Needs Private Airstrip]"
            if locked
            else f"Cost: ${route['cost']} | Risk: {route['base_bust']}% | Payout: {route['payout_mult']}x"
        )
        print(f" [{idx}] {route['name']}")
        print(f"     {status_str}")
        print(f"     {route['desc']}\n")

    print(" [0] Cancel")
    print_divider("-")

    choice = get_int_input(
        "Choose route number (0 to cancel):", 0, len(route_keys)
    )
    if choice == 0:
        return

    selected_route_key = route_keys[choice -1]
    route = ROUTES_DEF[selected_route_key]

    if (
        route["req_upgrade"]
        and route["req_upgrade"] not in state.upgrades
        and route["req_upgrade"] in UPGRADES_DEF
    ):
        print(
            "\n[-] Route locked! You must purchase the required upgrade first."
        )
        input("\nPress Enter to continue...")
        return

    if state.cash < route["cost"]:
        print(
            f"\n[-] You don't have enough cash for operating expenses (${route['cost']})."           
        )
        input("\nPress Enter to continue...")
        return

    #DEDUCT OPERATING COSTS
    state.cash -= route["cost"]

    # total base value of cargo calculation (very mathsyyyyy)
    total_cargo_value = 0
    total_weight = 0
    for k, qty in state.inventory.items():
        item = CARGO_MARKET[k]
        total_cargo_value += (
            item["base_sell"] * state.market_fluctuations[k] * qty
        )
        total_weight += item["weight"] * qty

    # Apply El Tiburón perk if hired
    payout_mult = route["payout_mult"]
    if ASSOCIATES_DEF["el_tiburon"]["hired"]:
        payout_mult += 0.20

    # Bust probability calculation
    bust_prob = route["base_bust"] + (state.alert * 0.4)
    if "fast_boat" in state.upgrades and selected_route_key in [
        "speedboat",
        "freighter",
    ]:
        bust_prob -= 10.0
    if ASSOCIATES_DEF["chicho"]["hired"]:
        bust_prob -= 5.0
    bust_prob = max(2.0, min(85.0, bust_prob))

    print(f"\nLaunching shipment via {route['name']}...")
    print(
        f"Operating Cost: ${route['cost']} | Estimated Potential Payout:"
        f" ${int(total_cargo_value * payout_mult):,}"
    )
    print(f"Interception Risk: {bust_prob:.1f}%")
    print("\nExecuting transit...")

    # Animation (sugoi baka uwu)
    if selected_route_key == "speedboat":
        print(SPEEDBOAT_ART)
    elif selected_route_key == "freighter":
        print(CARGO_SHIP_ART)
    else:
        print(SKYLINE_ART)

    for _ in range(3):
        sys.stdout.write(".")
        sys.stdout.flush()
        time.sleep(0.6)
    print()

    # Outcome determine
    roll = random.uniform(0, 100)
    if roll < bust_prob:
        # BUSTED!
        print("\n" + "!" * 70)
        print(" [!] DEA INTERCEPTION! FEDERAL PATROL VESSELS HAVE INTERCEPTED YOU!")
        print("!" * 70)
        print(DEA_ART)

        loss_factor = 0.8 if ASSOCIATES_DEF["chicho"]["hired"] else 1.0
        lost_cash = int(state.cash * 0.3 * loss_factor)
        state.cash = max(0, state.cash - lost_cash)
        state.alert = min(100.0, state.alert + 25.0)
        state.reputation = max(0, state.reputation - 5)

        # Clear inventory
        state.inventory.clear()
        print_slow(
          f"\nYou managed to evade immediate arrest, but your entire cargo"
          f" was seized."  
        )
        print_slow(
            f"Bribes and fines cost you ${lost_cash:,}. Police alert increased"
            f"sharply."
        )
        state.history.append(
            f"Turn {state.turn}: BUSTED on {route['name']}! Lost cargo and"
            f" ${lost_cash:,}."
        )

        if state.alert >= 90.0:
            police_raid_event(state)

    else:
        # SUCCESSFUL DELIVERY!
        earned = int(total_cargo_value * payout_mult)
        state.cash += earned
        rep_gain = int(total_weight * 0.5) + random.randint(2, 6)
        state.reputation += rep_gain

        # Radio upgrade reduces alert increase
        alert_increase = route["time_cost"] * 3.5
        if "radio" in state.upgrades:
            alert_increase *= 1.0 - UPGRADES_DEF["radio"]["value"]
        state.alert = max(0.0, state.alert + alert_increase)

        print("\n" + "=" * 70)
        print(" SHIPMENT DELIVERED SUCCESSFULLY!")
        print("-" * 70)
        print_slow(f"\nYour contacts in the city received the goods clean.")
        print_slow(f"Revenue Generated: ${earned:,}")
        print_slow(
            f"Reputation Increased by +{rep_gain} (Current Rep:"
            f" {state.reputation})"
        )

        state.history.append(
            f"Turn {state.turn}: Successful shipment via {route['name']} earning"
            f" ${earned:,}"
        )
        state.inventory.clear()

    state.turn += route["time_cost"]
    input("\nPress Enter to continue...")

# Upgrades and associates voerwyuoyewrnvunyweruvonyewruvynweurv

def upgrade_shop(state):
    while True:
        clear_screen()
        print_divider("-")
        print(" [4] EQUIPMENT & INFRASTRUCTURE UPGRADE SHOP")
        print_divider("-")
        print(f" Your Cash: {state.cash:,}\n")

        keys = list(UPGRADES_DEF.keys())
        available_items = [k for k in keys if k not in state.upgrades]

        if not available_items:
            print(" You have purchased all available upgrades!")
            print_divider("-")
            input("\nPress Enter to return...")
            break

        for idx, k in enumerate(available_items, 1):
            upg = UPGRADES_DEF[k]
            print(f" [{idx}] {upg['name']} - Cost: ${upg['cost']:,}")
            print(f"      {upg['effect']}\n")

        print("  [0] Return to Docks")
        print_divider("-")

        choice = get_int_input(
            "Select upgrade to purchase (0 to exit)L: ", 0, len(available_items)
        )
        if choice == 0:
            break 
        selected_key = available_items[choice - 1]
        upg = UPGRADES_DEF[selected_key]

        if state.cash < upg["cost"]:
            print("\n[-] You don't have enough cash for this upgrade.")
            input("\nPress Enter to continue...")
            continue

        state.cash -= upg["cost"]
        state.upgrades.append(selected_key)

        # Immediate effects
        if upg["type"] == "capacity":
            state.capacity += upg["value"]

        print_slow(
            f"\n[+] Successfully acquired: {upg['name']}! Enjoy your new"
            f" operational advantage."
        )
        state.history.append(
            f"Turn {state.turn}: Purchased upgrade '{upg['name']}' for"
            f" ${upg['cost']:,}"
        )
        input("\nPress Enter to continue...")

def manage_associates(state):
    while True:
        clear_screen()
        print_divider("-")
        print(" [5] ASSOCIATES & CREW MANAGEMENT")
        print_divider("-")
        print(f" Your Cash: ${state.cash:,}\n")

        keys = list(ASSOCIATES_DEF.keys())
        for idx, k in enumerate(keys, 1):
            assoc = ASSOCIATES_DEF[k]
            status = (
                "HIRED [ACTIVE]"
                if assoc["hired"]
                else f"Hire Cost: ${assoc['hire_cost']:,} | Weekly Salary: ${assoc['salary']}"
            )
            print(f" [{idx}] {assoc['name']} - {status}")
            print(f"   Perk: {assoc['perk']}\n")

        print(" [0] Return to Docks")
        print_divider("-")

        choice = get_int_input(
            "Select associate to hire (0 to exit): ", 0, len(keys)
        )
        if choice == 0:
            break

        selected_key = keys[choice -1]
        assoc = ASSOCIATES_DEF[selected_key]

        if assoc["hired"]:
            print(f"\n[-] {assoc['name']} os a;ready on your payroll.")
            input("\nPress Enter to continue...")
            continue

        if state.cash < assoc["hire_cost"]:
            print("\n[-] You don't have enough cash to hire this associate.")
            input("Press Enter to continue...")
            continue

        state.cash -= assoc["hire_cost"]
        assoc["hired"] = True
        print_slow(f"\n[+] {assoc['name']} has joined your organization")
        state.history.append(
            f"Turn {state.turn}: Hired associate {assoc['name']} for"
            f" ${assoc['hire_cost']:,}"
        )
        input("\nPress Enter to continue...")

# Random events to piss you off and the polizia 
# system to again piss you off mueheheheh im such a good ragebaiter

def trigger_random_events(state):
    if ASSOCIATES_DEF["manny"]["hired"]:
        state.alert = max(0.0, state.alert - 5.0)
    if "front_club" in state.upgrades:
        passive_income = UPGRADES_DEF["front_club"]["value"]
        state.cash += passive_income
        state.alert = max(0.0, state.alert - 3.0)

    total_salaries = sum(
        ASSOCIATES_DEF[a]["salary"]
        for a in ASSOCIATES_DEF
        if ASSOCIATES_DEF[a]["hired"]
    )
    if total_salaries > 0:
        state.cash -= total_salaries

    # Random event chance (60% per turn)
    if random.random() > 0.40:
        return

    event_type = random.choice([
        "dockworker",
        "rival_crew",
        "informant",
        "corrupt_official",
        "storm",
        "valuable_buyer",
    ])

    clear_screen()
    print_divider("-")
    print(" [!] DOCKYARD INCIDENT & MARKET EVENT")
    print_divider("-")

    if event_type == "dockworker":
        print_slow(
            "A union dockworker approaches you demanding hush money to keep"
            " your crates off the manifest."
        )
        fee = random.randint(100, 300)
        print(f" Demand: Pay ${fee} or face increased police alert.")
        choice = get_choice("Pay the dockworker? (y/n): ", ["y", "n"])
        if choice == "y" and state.cash >= fee:
            state.cash -= fee
            print_slow(
                "\nYou paid the dockworker. Your operations remain discrete."
            )
        else:
            state.alert = min(100.0, state.alert + 8.0)
            print_slow(
                "\nYou refused. Word spreads quickly through the docks."
            ) 

    elif event_type == "rival_crew":
        print_slow(
            "A rival Miami syndicate ambushes one of your stash points!"
        )
        if ASSOCIATES_DEF["chicho"]["hired"]:
            print_slow(
                "Chicho intercepts the rivals and drives them off with minimal"
                " damage!"
            )
        else:
            damage = random.randint(200, 600)
            state.cash = max(0, state.cash - damage)
            print_slow(f"The rivals smashed up your warehouse. You lost ${damage}.")

    elif event_type == "informant":
        print_slow(
            "An anonymous informant leaks rumors about your operation to local"
            " authorities."
        )
        print_slow(
            "A corrupt port official offers to wipe your alert record clean for a"
            " price."
        )
        fee = int(state.alert * 45 + 200)
        print(f" Official's Fee: ${fee}")
        choice = get_choice(
            "Accept the bribe and clear your alert? (y/n): ", ["y", "n"]
        )
        if choice == "y" and state.cash >= fee:
            state.cash -= fee
            state.alert = 0.0
            print_slow("\nRecord wiped clean. The heat is off.")
        else:
            print_slow("\nYou declined the offer.")

    elif event_type == "storm":
        print_slow(
            "A violent tropical storm batters the Florida coastline, delaying all"
            " maritime trade."
        )
        state.turn += 1
        print_slow(
            "Operations suspended for a day. (Turn advanced without shipments)."
        )

    elif event_type == "valuable_buyer":
        print_slow(
            "A wealthy European art collector arrives looking for high-end"
            " goods on short notice."
        )
        if state.inventory:
            k = list(state.inventory.keys())[0]
            item = CARGO_MARKET[k]
            bonus_revenue = int(item["base_sell"] * 1.8 * state.inventory[k])
            print_slow(
                f"He buys out all your {item['name']} for an inflated price of"
                f" ${bonus_revenue:,}!"
            )
            state.cash += bonus_revenue
            state.inventory.clear()
            state.reputation += 5
        else:
            print_slow("Unfortunately, your warehouse was empty. Opportunity missed. ")

    input("\nPress Enter to return to the docks...")

def lay_low(state):
    clear_screen()
    print_divider("-")
    print(" [6] LAY LOW & LIE IN THE SHADOWS")
    print_divider("-")
    print_slow("You retreat to a secure safehouse in the Everglades.")
    print_slow("You let the Miami heat cool down and keep a low profile...")

    reduction = random.randint(15, 30)
    state.alert = max(0.0, state.alert - reduction)
    state.turn += 1

    print_slow(f"\n[+] Police alert reduced by {reduction}%.")
    print_slow(f"[+] Current Alert: {state.alert:.1f}%")
    state.history.append(
        f"Turn {state.turn}: Laid low. Reduced alert by {reduction}%."
    )
    input("\nPress Enter to continue...")

def police_raid_event(state):
    clear_screen()
    print_divider("-")
    print(" [!] MAJOR FEDERAL RAID - CRISIS AT THE DOCKS")
    print_divider("-")
    print(DEA_ART)
    print_slow(
        "\nFEDERAL AGENTS AND SWAT TEAMS STORM YOUR WAREHOUSE IN A COORDINATED"
        " DAWN RAID!"
    )
    print_slow(
        "Sirens wail across the bay. Your safes are blown open and records"
        " seized."
    )
    fine = int(state.cash * 0.6)
    state.cash = max(0, state.cash - fine)
    state.inventory.clear()
    state.alert = 20.0
    state.reputation = max(0, state.reputation - 10)

    print_slow(f"\nYou escaped through the back mars, but you lost ${fine:,} in cash.")
    print_slow("Your entire inventory was confiscated.")
    state.history.append(
        f"Turn {state.turn}: Major federal raid! Lost ${fine:,} and inventory."
    )
    input("\nPress Enter to continue...")

# Stats and History

def view_empire_stats(state):
    clear_screen()
    print("-")
    print(" [7] EMPIRE STATISTICS & STATUS")
    print_divider("-")
    print(f" Current Turn: {state.turn} / {state.max_turns}")
    print(f" Cash Reserves: ${state.cash:,}")
    print(f" Reputation Score: {state.reputation}")
    print(f" Police Alert Level: {state.alert:.1f}%")
    print(f" Cargo Storage Capacity: {state.capacity}")

    print("\nUpgrades Acquired:")
    for upg_key in state.upgrades:
        if upg_key in UPGRADES_DEF:
            print(f" - {UPGRADES_DEF[upg_key]['name']}")

    print("\nHired Associates:")
    active_assoc = [
        ASSOCIATES_DEF[a]["name"]
        for a in ASSOCIATES_DEF
        if ASSOCIATES_DEF[a]["hired"]
    ]
    if active_assoc:
        for a in active_assoc:
            print(f" - {a}")
    else:
        print(" - None currently on payroll.")

    print_divider("-")
    input("\nPress Enter to return to the docks...")

def view_shipment_history(state):
    clear_screen()
    print_divider("-")
    print(" [8] SHIPMENT & TRANSACTION LOG")
    print_divider("-")
    if not state.history:
        print(" No operations recorded yet.")
    else:
        for entry in state.history[-15:]:
            print(f" • {entry}")

    print_divider("-")
    input("\nPress Enter to return to the docks...")

# ENDINGS & WIN/LOSS SCREENS

def check_endings(state):
    # Bankruptcy ending
    if state.cash <= 0 and not state.inventory:
        state.game_over = True
        state.victory_type = "BANKRUPTCY"
        return True

    # Kingpin ending
    if state.reputation >= 70 and state.cash >= 50000:
        state.game_over = True
        state.victory_type = "KINGPIN"
        return True

    # Building an Empire ending
    if state.cash >= 100000:
        state.game_over = True
        state.victory_type = "EMPIRE"
        return True

    # Turn limit reached
    if state.turn > state.max_turns:
        state.game_over = True
        if state.cash >= 25000:
            state.victory_type = "RETIREMENT"
        else:
            state.victory_type = "FAILURE"
        return True

    return False

def show_ending_screen(state):
    clear_screen()
    print_divider("-")
    print(f" GAME OVER - FINAL OUTCOME: {state.victory_type}")
    print_divider("-")

    if state.victory_type == "KINGPIN":
        print(SKYLINE_ART)
        print_slow(
            "\n[THE KINGPIN OF MIAMI]\n"
            "You own the docks, the clubs, and half the politicians in South"
            " Florida.\n"
            "Your name is whispered with awe and fear from Little Havana to"
            " Key West.\n"
            "You have built a legendary empire that will echo for decades."
        )
    elif state.victory_type == "EMPIRE":
        print(CARGO_SHIP_ART)
        print_slow(
            "\n[BUILDING AN EMPIRE]\n"
            "Through sheer grit. sharp calculation, and ruthless timing, you"
            " accumulated\n"
            " a massive fortune. You rule the shipping lanes and your cargo"
            " never misses."
        )
    elif state.victory_type == "RETIREMENT":
        print(SKYLINE_ART)
        print_slow(
            "\n[THE QUIET EXIT]"
            "You decided to cash out before the federal net closed in"
            " completely.\n"
            "With a suitcase full of clean cash an a passport under a new"
            " name,\n"
            "you board a private flight south to a peaceful retirement."
        )

    elif state.victory_type == "BANKRUPTCY":
        print_slow(
            "\n[BANKRUPTCY]\n"
            "Your pockets are completely empty, your debts have piled up,"
            " and\n"
            "creditors are circling like sharks. Your empire collapsed before"
            " it began."
        )
    else:
        print_slow(
            "\n[THE FALL]\n"
            "Time ran out on your operation. Without enough capital or clout,"
            " your\n"
            "smuggling network dissolved under intense pressure from federal"
            " authorities."
        )

    print_divider("-")
    print(f" Final Statistics:")
    print(f" • Cash Accumulated: ${state.cash:,}")
    print(f" • Final Reputation: {state.reputation}")
    print(f" • Turns Survived: {state.turn - 1} / {state.max_turns}")
    print_divider("-")
    input("\nPress Enter to exit the game...")

# Main game loop

def main():
    show_title_screen()
    state = GameState()

    while not state.game_over:
        if check_endings(state):
            break

        update_market_fluctuations(state)
        trigger_random_events(state)

        if check_endings(state):
            break

        clear_screen()
        render_status_bar(state)

        print("\n [1] Visit the black market")
        print(" [2] Inspect inventory")
        print(" [3] Prepare a shipment")
        print(" [4] Upgrade equipment")
        print(" [5] Manage associates")
        print(" [6] Lay low")
        print(" [7] View empire statistics")
        print(" [8] View shipment history")
        print(" [9] Retire / End game")
        print_divider("-")

        choice = get_int_input("Choose your action (1-9): ", 1, 9)

        if choice == 1:
            visit_black_market(state)
        elif choice == 2:
            inspect_inventory(state)
        elif choice == 3:
            prepare_shipment(state)
        elif choice == 4:
            upgrade_shop(state)
        elif choice == 5:
            manage_associates(state)
        elif choice == 6:
            lay_low(state)
        elif choice == 7:
            view_empire_stats(state)
        elif choice == 8:
            view_shipment_history(state)
        elif choice == 9:
            confirm = get_choice(
                "Are you sure you want to retire and end the game? (y/n): ",
                ["y", "n"]
            )
            if confirm == "y":
                state.game_over = True
                state.victory_type = (
                    "RETIREMENT" if state.cash >= 15000 else "FAILURE"
                )
                break 

        if state.turn % 5 == 0 and random.random() > 0.5:
            show_mysterious_dealer_encounter()
    
    show_ending_screen(state)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[-] Game interrupted. Leaving Miami docks...")
        sys.exit(0)



    
        






