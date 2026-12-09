
import re


def _extract_braced_content(text, opening_brace):
    """Return the content inside a brace pair, respecting nested braces."""
    if opening_brace >= len(text) or text[opening_brace] != "{":
        return None

    depth = 0

    for index in range(opening_brace, len(text)):
        char = text[index]

        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1

            if depth == 0:
                return text[opening_brace + 1:index]

    return None


def _split_top_level(text, delimiter=";"):
    """Split on a delimiter only when outside nested braces."""
    parts = []
    start = 0
    depth = 0

    for index, char in enumerate(text):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        elif char == delimiter and depth == 0:
            parts.append(text[start:index])
            start = index + 1

    parts.append(text[start:])
    return parts


def _parse_fields(content):
    """Parse key=value fields without splitting nested structures."""
    fields = {}

    for part in _split_top_level(content):
        if "=" not in part:
            continue

        key, value = part.split("=", 1)
        fields[key.strip()] = value.strip()

    return fields


def _parse_objectives(value):
    """Parse CurrentObjectives into a dictionary."""
    objectives = {}

    if not value or value == "{}":
        return objectives

    value = value.strip()

    if value.startswith("{") and value.endswith("}"):
        value = value[1:-1]

    for item in _split_top_level(value):
        if "=" not in item:
            continue

        name, resource = item.split("=", 1)

        objectives[name.strip()] = resource.strip()

    return objectives


def _parse_children(value):
    """Recursively parse missions inside ActiveChildren."""
    children = []

    if not value or value == "{}":
        return children

    value = value.strip()

    if value.startswith("{") and value.endswith("}"):
        value = value[1:-1]

    for item in _split_top_level(value):
        match = re.match(r"^([^=]+)=Mission\{", item.strip())

        if not match:
            continue

        child_name = match.group(1).strip()
        opening_brace = item.find("{", match.end() - 1)

        child_content = _extract_braced_content(
            item,
            opening_brace
        )

        if child_content is None:
            continue

        child = _parse_mission(child_content)

        # Keep the child key as a fallback if MissionName is absent.
        if not child.get("name"):
            child["name"] = child_name

        children.append(child)

    return children


def _parse_mission(content):
    """Parse one Mission object."""
    fields = _parse_fields(content)

    return {
        "name": fields.get("MissionName", ""),
        "title_line_code": fields.get("TitleLineCode", ""),
        "description_line_code": fields.get("DescriptionLineCode", ""),
        "contact": fields.get("MissionContactName", ""),
        "status": fields.get("MissionStatus", "Unknown"),
        "completed": fields.get("Completed", "0") == "1",
        "type": fields.get("Type", ""),
        "optional": fields.get("Optional", "0") == "1",
        "objectives": _parse_objectives(
            fields.get("CurrentObjectives", "")
        ),
        "children": _parse_children(
            fields.get("ActiveChildren", "")
        )
    }


def extract_missions(save_text):
    """
    Extract the root Mission hierarchy from the save text.

    Returns a dictionary for the root mission, or None if no
    valid Mission object is found.
    """
    if not save_text:
        return None

    match = re.search(r"Mission\{", save_text)

    if not match:
        return None

    opening_brace = match.end() - 1

    content = _extract_braced_content(
        save_text,
        opening_brace
    )

    if content is None:
        return None

    return _parse_mission(content)
