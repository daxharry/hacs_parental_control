"""Constants for the Parental Control integration."""

from __future__ import annotations

DOMAIN = "parental_control"

CONF_NAME = "name"
CONF_SWITCH_ENTITY = "switch_entity_id"
CONF_SWITCH_ENTITIES = "switch_entity_ids"
CONF_INVERT = "invert"
CONF_SCHEDULE_ENTITY = "schedule_entity_id"

WEEKDAYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)

DEFAULT_START = "16:00:00"
DEFAULT_END = "20:00:00"

ATTR_SWITCH_ENTITY = "switch_entity_id"
ATTR_SWITCH_ENTITIES = "switch_entity_ids"
ATTR_IN_PERIOD = "in_allowed_period"
ATTR_DESIRED_STATE = "desired_switch_state"
ATTR_TODAY = "today"
ATTR_TODAY_START = "today_start"
ATTR_TODAY_END = "today_end"

STATUS_DISABLED = "disabled"
STATUS_UNAVAILABLE = "unavailable"
STATUS_ALLOWED = "allowed"
STATUS_RESTRICTED = "restricted"


WEEKDAY_SUFFIXES = ("enabled", "start", "end")


def weekday_config_keys() -> tuple[str, ...]:
    """Return flattened weekday keys used by legacy config entries."""
    return tuple(f"{day}_{suffix}" for day in WEEKDAYS for suffix in WEEKDAY_SUFFIXES)


def strip_weekday_keys(config: dict) -> dict:
    """Return a copy of config without legacy weekday window keys."""
    drop = set(weekday_config_keys())
    return {key: value for key, value in config.items() if key not in drop}


def has_legacy_weekday_config(config: dict) -> bool:
    """True when a v2 weekly window is still stored on the entry."""
    return any(bool(config.get(f"{day}_enabled")) for day in WEEKDAYS)


def normalize_schedule_entity(value: object) -> str | None:
    """Return a schedule entity id, or None when missing."""
    if isinstance(value, str):
        entity_id = value.strip()
        return entity_id or None
    return None


def configured_schedule_entity(config: dict) -> str | None:
    """Return the linked Schedule helper entity id when set."""
    return normalize_schedule_entity(config.get(CONF_SCHEDULE_ENTITY))


def normalize_switch_entities(config: dict) -> list[str]:
    """Return the configured switch entity IDs from current or legacy keys."""
    value = config.get(CONF_SWITCH_ENTITIES)
    if value is None:
        value = config.get(CONF_SWITCH_ENTITY)
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    return [str(item) for item in value if item]


def build_entry_data(
    current: dict,
    user_input: dict,
    entity_ids: list[str],
    schedule_entity_id: str,
) -> dict:
    """Build stored config: identity + schedule helper, without weekday keys."""
    if CONF_NAME in user_input:
        name = (user_input.get(CONF_NAME) or "").strip()
    else:
        name = (current.get(CONF_NAME) or "").strip() if isinstance(current.get(CONF_NAME), str) else ""
    if not name:
        name = current.get(CONF_NAME)
    if CONF_INVERT in user_input:
        invert = bool(user_input.get(CONF_INVERT, False))
    else:
        invert = bool(current.get(CONF_INVERT, False))
    data = strip_weekday_keys(
        {
            **current,
            CONF_NAME: name,
            CONF_SWITCH_ENTITIES: entity_ids,
            CONF_INVERT: invert,
            CONF_SCHEDULE_ENTITY: schedule_entity_id,
        }
    )
    data.pop(CONF_SWITCH_ENTITY, None)
    return data
