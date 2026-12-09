from dataclasses import dataclass
import re
from .constants import WORLD_PATHS, BATTLE_ITEM_NAMES, XP_THRESHOLDS, COSTUME_DISPLAY_NAMES

@dataclass(frozen=True)
class ParsedSaveData:
    total_candy: int
    current_candy: int
    equipped_costumes: list[str]
    experience_points: int
    robot_ramp_jumps: int
    monster_pail_bashes: int
    suburbs_bobbing_high_score: int
    mall_bobbing_high_score: int
    country_bobbing_high_score: int
    player_position: tuple[float, float, float]
    camera_position: tuple[float, float, float]
    world: str


def extract_save_data(text) -> ParsedSaveData:
    total = extract_int(r"TotalCandyAmount=(\d+);", text)
    candy_matches = list(re.finditer(r"CandyAmount\s*=\s*(\d+);", text))
    candy = int(candy_matches[-1].group(1)) if candy_matches else 0
    costume_match = re.search(r"EquippedCostumes=\[([^\]]*)\];", text)
    costumes = [
        c.strip().replace("Costume_", "")
        for c in costume_match.group(1).split(",")
        if c.strip()
    ] if costume_match else []

    costumes = (costumes + ["None"] * 3)[:3]
        
    xp = extract_int(r"ExperiencePoints\s*=\s*(\d+);", text)
    robot_jumps = extract_int(r"RobotRampJumos=(\d+)", text)
    monster_bashes = extract_int(r"MonsterPailBashes=(\d+)", text)
    suburbsbobbing = extract_int(r"SuburbsBobbingHighScore=(\d+)", text)
    mallbobbing = extract_int(r"MallBobbingHighScore=(\d+)", text)
    countrybobbing = extract_int(r"CountryBobbingHighScore=(\d+)", text)
    player_position = extract_vector3(
        r"PlayerPosition=<([-.\d]+),([-.\d]+),([-.\d]+)>", text)
    camera_position = extract_vector3(
        r"CameraPosition=<([-.\d]+),([-.\d]+),([-.\d]+)>", text)

    match = re.search(r"Level=([^;]+);", text)
    world = next((k for k, v in WORLD_PATHS.items()
                 if v in match.group(1)), "Suburbs") if match else "Suburbs"
    return ParsedSaveData(
        total_candy=total,
        current_candy=candy,
        equipped_costumes=costumes,
        experience_points=xp,
        robot_ramp_jumps=robot_jumps,
        monster_pail_bashes=monster_bashes,
        suburbs_bobbing_high_score=suburbsbobbing,
        mall_bobbing_high_score=mallbobbing,
        country_bobbing_high_score=countrybobbing,
        player_position=player_position,
        camera_position=camera_position,
        world=world,
    )


def extract_int(pattern, text, default=0):
    match = re.search(pattern, text)
    return int(match.group(1)) if match else default


def extract_vector3(pattern, text):
    match = re.search(pattern, text)
    if match:
        return tuple(float(match.group(i)) for i in range(1, 4))
    return (0.0, 0.0, 0.0)


def extract_quests(text):
    """
    Returns a list of completed quest IDs from the QuestAccomplishments=[...] list.
    """
    match = re.search(r"QuestAccomplishments=\[([A-Za-z0-9_,]+)\];", text)
    if match:
        quests_str = match.group(1)
        # Split by comma and remove empty strings
        return [q.strip() for q in quests_str.split(",") if q.strip()]
    return []


def _extract_named_block(text, block_name):
    """
    Extracts the contents of a named {...} block.
    Returns None if the block cannot be found or is incomplete.
    """
    match = re.search(rf"\b{re.escape(block_name)}\s*\{{", text)

    if not match:
        return None

    start = match.end()
    depth = 1

    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1

            if depth == 0:
                return text[start:i]

    return None


def extract_completed_missions(text):
    """
    Returns the completed primary and secondary mission IDs
    from the SaveGameData block.

    Returns:
        (primary_missions, secondary_missions)
    """
    save_game_data = _extract_named_block(text, "SaveGameData")

    if save_game_data is None:
        return [], []

    def extract_list(field_name):
        match = re.search(
            rf"\b{re.escape(field_name)}\s*=\s*\[([^\]]*)\]\s*;",
            save_game_data
        )

        if not match:
            return []

        return [
            mission.strip()
            for mission in match.group(1).split(",")
            if mission.strip()
        ]

    primary = extract_list("CompletedPrimaryMissions")
    secondary = extract_list("CompletedSecondaryMissions")

    return primary, secondary


# Extracts the equipped stamps for Everett, Reynold/Wren, and Lucy from the save data.
def extract_equipped_stamps(text):
    match = re.search(r"\{Everett=[^{}]*\}", text)

    if not match:
        return ["", "", ""]

    entries = dict(
        entry.split("=", 1)
        for entry in match.group()[1:-1].split(";")
        if "=" in entry
    )

    def get_stamp(character):
        value = entries.get(character, "").strip()

        if value.startswith("BattleItem_"):
            stamp = value[len("BattleItem_"):]
            return BATTLE_ITEM_NAMES.get(stamp, stamp)

        return ""

    return [
        get_stamp("Reynold") if "Reynold" in entries else get_stamp("Wren"),
        get_stamp("Everett"),
        get_stamp("Lucy"),
    ]

# ---------------- helpers ----------------

def update_current_candy(text, new_value):
    """Update only the last CandyAmount field without touching other MaxCandyAmount fields."""
    import re
    candy_matches = list(re.finditer(r"CandyAmount\s*=\s*(\d+);", text))
    if not candy_matches:
        insert_point = text.find("EquippedCostumes=")
        new_line = f"CandyAmount={new_value};\n"
        if insert_point != -1:
            return text[:insert_point] + new_line + text[insert_point:]
        else:
            return text.strip() + "\n" + new_line
    last_match = candy_matches[-1]
    start, end = last_match.span(1)
    return text[:start] + str(new_value) + text[end:]


def update_or_add_field(text, field_name, new_value):
    is_vector = field_name in ["PlayerPosition", "CameraPosition"]

    if is_vector and isinstance(new_value, (tuple, list)):
        value_str = f"<{new_value[0]},{new_value[1]},{new_value[2]}>"
        pattern = fr"{field_name}=<[-.\d]+,[-.\d]+,[-.\d]+>"
        replacement = f"{field_name}={value_str}"

    elif isinstance(new_value, (int, float)):
        value_str = str(new_value)
        if not value_str.endswith(";"):
            value_str += ";"
        pattern = fr"{field_name}\s*=\s*-?\d+(?:\.\d+)?;"
        replacement = f"{field_name}={value_str}"

    else:
        value_str = str(new_value)
        if not value_str.endswith(";"):
            value_str += ";"
        pattern = fr"{field_name}\s*=\s*.*?;"
        replacement = f"{field_name}={value_str}"

    if re.search(pattern, text):
        return re.sub(pattern, replacement, text, count=1)

    insert_point = text.find("EquippedCostumes=")
    insert_text = replacement + "\n"

    if insert_point != -1:
        return text[:insert_point] + insert_text + text[insert_point:]

    return text.strip() + "\n" + insert_text


def update_save_data(
    text,
    selected_world,
    new_level,
    xp,
    new_candy,
    new_total,
    player_pos,
    camera_pos,
    costumes,
    robotjumps,
    monsterbashes,
    suburbsbobbing,
    mallbobbing,
    countrybobbing
):
    text = update_or_add_field(text, "Level", get_level_path_from_selected_world(selected_world))
    text = update_or_add_field(text, "ExperiencePoints", xp)
    text = update_current_candy(text, new_candy)
    text = update_or_add_field(text, "TotalCandyAmount", new_total)
    text = update_or_add_field(text, "PlayerPosition", player_pos)
    text = update_or_add_field(text, "CameraPosition", camera_pos)

    display_to_save = {
        display: full_name.replace("Costume_", "", 1)
        for full_name, display in COSTUME_DISPLAY_NAMES.items()
    }

    costume_str = ",".join(
        f"Costume_{display_to_save.get(c, c)}"
        if not c.startswith("Costume_")
        else c
        for c in costumes
        if c and c != "None"
    )
    
    text = re.sub(
        r"EquippedCostumes=\[[^\]]*\];",
        f"EquippedCostumes=[{costume_str}];",
        text
    )

    text = update_or_add_field(text, "RobotRampJumos", robotjumps)
    text = update_or_add_field(text, "MonsterPailBashes", monsterbashes)
    text = update_or_add_field(text, "SuburbsBobbingHighScore", suburbsbobbing)
    text = update_or_add_field(text, "MallBobbingHighScore", mallbobbing)
    text = update_or_add_field(text, "CountryBobbingHighScore", countrybobbing)

    return text


# ---------------- inventory replacements ----------------

def replace_cards(text, cards_entries):
    updated = text
    for card_num, entry in cards_entries.items():
        val = entry.get().strip()
        if not val.isdigit():
            raise ValueError(f"Card {card_num} invalid value {val}")

        pattern = re.compile(
            rf'(TrickyTreatCard_{card_num}=InventoryItem\{{[^}}]*CurrentAmount=)(\d+)(;[^}}]*\}})'
        )
        updated = pattern.sub(rf'\g<1>{val}\g<3>', updated, count=1)
    return updated


def replace_battle(text, battle_entries):
    updated = text
    for item_key, entry in battle_entries.items():
        val = entry.get().strip()
        if not val.isdigit():
            raise ValueError(
                f"{BATTLE_ITEM_NAMES.get(item_key, item_key)} invalid value {val}"
            )

        pattern = re.compile(
            rf'(BattleItem_{item_key}=InventoryItem\{{[^}}]*?CurrentAmount=)(\d+)(;[^}}]*\}})'
        )
        updated = pattern.sub(rf'\g<1>{val}\g<3>', updated, count=1)

    return updated


def replace_quests(text, quest_flags):
    quest_str = ",".join(quest_flags)

    if re.search(r"QuestAccomplishments=\[.*?\];", text):
        return re.sub(
            r"QuestAccomplishments=\[.*?\];",
            f"QuestAccomplishments=[{quest_str}];",
            text
        )

    insert_point = text.find("EquippedCostumes=")
    insert_text = f"QuestAccomplishments=[{quest_str}];\n"

    if insert_point != -1:
        return text[:insert_point] + insert_text + text[insert_point:]

    return text.strip() + "\n" + insert_text

# Replaces the equipped stamps for Everett, Reynold/Wren, and Lucy in the save data.
def replace_equipped_stamps(text, stamps):
    match = re.search(r"\{Everett=[^{}]*\}", text)

    # If the equipped-stamps block isn't found, leave the save unchanged.
    if not match:
        return text

    original = match.group()

    middle_character = (
        "Wren" if re.search(r"\bWren=", original) else "Reynold"
    )

    reverse_names = {
        display: internal
        for internal, display in BATTLE_ITEM_NAMES.items()
    }
    
    stamps = [stamps[1], stamps[0], stamps[2]]
    characters = ["Everett", middle_character, "Lucy"]
    entries = []

    for character, stamp in zip(characters, stamps):
        internal_name = reverse_names.get(stamp, stamp)

        if internal_name and stamp != "None":
            entries.append(f"{character}=BattleItem_{internal_name};")
        else:
            entries.append(f"{character}=;")

    replacement = "{" + "".join(entries) + "}"

    return text[:match.start()] + replacement + text[match.end():]

def calculate_level_from_xp(xp):
    for lvl in sorted(XP_THRESHOLDS, reverse=True):
        if xp >= XP_THRESHOLDS[lvl]:
            return lvl
    return 1

def get_level_path_from_selected_world(selected_world):
    #world_name = AppState.selected_world.get()
    return WORLD_PATHS.get(selected_world, WORLD_PATHS["Suburbs"])


# ---------------- costume inspection ----------------

def _extract_serialized_object(text, start):
    """
    Extract one complete serialized object beginning at an opening brace.
    Returns None if the object is incomplete.
    """
    if start >= len(text) or text[start] != "{":
        return None

    depth = 0

    for index in range(start, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1

            if depth == 0:
                return text[start + 1:index]

    return None


def _get_serialized_field(block, field_name):
    match = re.search(
        rf"\b{re.escape(field_name)}\s*=\s*([^;]*);",
        block
    )
    return match.group(1).strip() if match else None


def extract_costume_data(text):
    """
    Read costume definitions and their pattern/piece inventory entries.

    This function is read-only. It does not modify the save text.

    Returns:
        List of dictionaries containing costume acquisition information.
    """
    if not isinstance(text, str) or not text:
        return []

    inventory = {}

    # Find costume pattern and piece inventory entries.
    inventory_pattern = re.compile(
        r"\b(?P<name>Costume(?:Pattern|Piece)_[A-Za-z0-9_]+)"
        r"\s*=\s*InventoryItem\s*\{"
    )

    for match in inventory_pattern.finditer(text):
        block_start = match.end() - 1
        block = _extract_serialized_object(text, block_start)

        if block is None:
            continue

        amount = _get_serialized_field(block, "CurrentAmount")
        item_type = _get_serialized_field(block, "ItemType")

        inventory[match.group("name")] = {
            "current_amount": int(amount) if amount and amount.isdigit() else None,
            "item_type": item_type,
        }

    costumes = []

    # Find actual costume definitions.
    costume_pattern = re.compile(
        r"\b(?P<name>Costume_[A-Za-z0-9_]+)"
        r"\s*=\s*Costume\s*\{"
    )

    for match in costume_pattern.finditer(text):
        block_start = match.end() - 1
        block = _extract_serialized_object(text, block_start)

        if block is None:
            continue

        acquired = _get_serialized_field(block, "Acquired")
        disabled = _get_serialized_field(block, "Disabled")

        aliases_match = re.search(
            r"\bCostumePieceAliases\s*=\s*\[([^\]]*)\]",
            block
        )

        aliases = []

        if aliases_match:
            aliases = [
                alias.strip()
                for alias in aliases_match.group(1).split(",")
                if alias.strip()
            ]

        components = []

        for alias in aliases:
            item = inventory.get(alias)

            components.append({
                "alias": alias,
                "item_type": item["item_type"] if item else None,
                "current_amount": (
                    item["current_amount"] if item else None
                ),
                "found": item is not None,
            })

        costumes.append({
            "name": match.group("name"),
            "acquired": acquired,
            "disabled": disabled,
            "components": components,
        })

    return costumes
