"""Unit tests for Parental Control schedule helpers (no Home Assistant)."""

from __future__ import annotations

import sys
import types
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components" / "parental_control"
pkg = types.ModuleType("parental_control")
pkg.__path__ = [str(COMPONENT)]
pkg.__package__ = "parental_control"
sys.modules.setdefault("parental_control", pkg)

from parental_control.const import (  # noqa: E402
    CONF_INVERT,
    CONF_NAME,
    CONF_SCHEDULE_ENTITY,
    CONF_SWITCH_ENTITIES,
    CONF_SWITCH_ENTITY,
    build_entry_data,
    configured_schedule_entity,
    has_legacy_weekday_config,
    normalize_schedule_entity,
    strip_weekday_keys,
    weekday_config_keys,
)
from parental_control.schedule import (  # noqa: E402
    desired_target_on,
    is_in_allowed_period,
    is_schedule_on,
    next_change,
    next_event_from_state,
    options_placeholder_summary,
    parse_next_event,
    schedule_entity_available,
    schedule_summary,
    schedule_summary_from_state,
)


def _weekday_config(**overrides) -> dict:
    config = {
        "monday_enabled": False,
        "tuesday_enabled": False,
        "wednesday_enabled": False,
        "thursday_enabled": False,
        "friday_enabled": False,
        "saturday_enabled": False,
        "sunday_enabled": False,
        "monday_start": "16:00:00",
        "monday_end": "20:00:00",
        "tuesday_start": "16:00:00",
        "tuesday_end": "20:00:00",
        "wednesday_start": "16:00:00",
        "wednesday_end": "20:00:00",
        "thursday_start": "16:00:00",
        "thursday_end": "20:00:00",
        "friday_start": "16:00:00",
        "friday_end": "20:00:00",
        "saturday_start": "16:00:00",
        "saturday_end": "20:00:00",
        "sunday_start": "16:00:00",
        "sunday_end": "20:00:00",
    }
    config.update(overrides)
    return config


class ScheduleHelperTests(unittest.TestCase):
    def test_desired_target_on(self) -> None:
        self.assertFalse(desired_target_on(True, False))
        self.assertTrue(desired_target_on(False, False))
        self.assertTrue(desired_target_on(True, True))
        self.assertFalse(desired_target_on(False, True))

    def test_schedule_entity_state(self) -> None:
        self.assertFalse(schedule_entity_available(None))
        self.assertFalse(
            schedule_entity_available(SimpleNamespace(state="unavailable"))
        )
        self.assertFalse(schedule_entity_available(SimpleNamespace(state="unknown")))
        self.assertTrue(schedule_entity_available(SimpleNamespace(state="off")))
        self.assertTrue(is_schedule_on(SimpleNamespace(state="on")))
        self.assertFalse(is_schedule_on(SimpleNamespace(state="off")))
        self.assertFalse(is_schedule_on(None))

    def test_parse_next_event(self) -> None:
        aware = datetime(2026, 12, 25, 16, 0, tzinfo=timezone.utc)
        self.assertEqual(parse_next_event(aware), aware)
        parsed = parse_next_event("2026-12-25T16:00:00+00:00")
        self.assertEqual(parsed, aware)
        self.assertEqual(parse_next_event("2026-12-25T16:00:00Z"), aware)
        self.assertIsNone(parse_next_event(None))
        self.assertIsNone(parse_next_event("not-a-date"))

    def test_next_event_from_state(self) -> None:
        aware = datetime(2026, 12, 25, 20, 0, tzinfo=timezone.utc)
        state = SimpleNamespace(attributes={"next_event": aware})
        self.assertEqual(next_event_from_state(state), aware)
        self.assertIsNone(next_event_from_state(None))

    def test_schedule_summary_from_state(self) -> None:
        state = SimpleNamespace(name="Kids internet", state="on")
        self.assertEqual(schedule_summary_from_state(state), "Kids internet on")
        missing = SimpleNamespace(name="Kids internet", state="unavailable")
        self.assertEqual(
            schedule_summary_from_state(missing, "schedule.kids"),
            "Kids internet unavailable",
        )
        self.assertEqual(
            schedule_summary_from_state(None, "schedule.kids"),
            "schedule.kids unavailable",
        )


class LegacyWeekdayTests(unittest.TestCase):
    def test_afternoon_window(self) -> None:
        config = _weekday_config(monday_enabled=True, monday_start="16:00:00", monday_end="20:00:00")
        inside = datetime(2026, 12, 21, 17, 0)  # Monday
        outside = datetime(2026, 12, 21, 21, 0)
        self.assertTrue(is_in_allowed_period(inside, config))
        self.assertFalse(is_in_allowed_period(outside, config))
        nxt = next_change(inside, config)
        self.assertEqual(nxt, datetime(2026, 12, 21, 20, 0))

    def test_midnight_crossing_window(self) -> None:
        config = _weekday_config(
            monday_enabled=True, monday_start="21:00:00", monday_end="07:00:00"
        )
        evening = datetime(2026, 12, 21, 22, 30)
        morning = datetime(2026, 12, 22, 6, 0)
        afternoon = datetime(2026, 12, 21, 15, 0)
        self.assertTrue(is_in_allowed_period(evening, config))
        self.assertTrue(is_in_allowed_period(morning, config))
        self.assertFalse(is_in_allowed_period(afternoon, config))
        nxt = next_change(evening, config)
        self.assertEqual(nxt, datetime(2026, 12, 22, 7, 0))
        self.assertLess(nxt - evening, timedelta(hours=12))

    def test_strip_weekday_keys(self) -> None:
        config = {
            CONF_NAME: "Kids",
            CONF_SWITCH_ENTITIES: ["switch.a"],
            CONF_INVERT: False,
            CONF_SCHEDULE_ENTITY: "schedule.kids",
            "monday_enabled": True,
            "monday_start": "16:00:00",
            "monday_end": "20:00:00",
        }
        cleaned = strip_weekday_keys(config)
        self.assertEqual(cleaned[CONF_SCHEDULE_ENTITY], "schedule.kids")
        for key in weekday_config_keys():
            self.assertNotIn(key, cleaned)
        self.assertTrue(has_legacy_weekday_config(config))
        self.assertFalse(has_legacy_weekday_config(cleaned))

    def test_options_placeholder_prefers_helper(self) -> None:
        config = _weekday_config(monday_enabled=True)
        config[CONF_SCHEDULE_ENTITY] = "schedule.kids"
        self.assertEqual(options_placeholder_summary(config), "schedule.kids")
        legacy = _weekday_config(friday_enabled=True, friday_start="10:00:00", friday_end="12:00:00")
        self.assertIn("Fri 10:00–12:00", options_placeholder_summary(legacy))
        self.assertIn("Mon off", schedule_summary(legacy))

    def test_build_entry_data_keeps_invert_on_schedule_step(self) -> None:
        current = {
            CONF_NAME: "Kids",
            CONF_SWITCH_ENTITIES: ["switch.a"],
            CONF_INVERT: True,
            CONF_SWITCH_ENTITY: "switch.legacy",
            "monday_enabled": True,
            "monday_start": "16:00:00",
            "monday_end": "20:00:00",
        }
        data = build_entry_data(
            current, {CONF_SCHEDULE_ENTITY: "schedule.kids"}, ["switch.a"], "schedule.kids"
        )
        self.assertTrue(data[CONF_INVERT])
        self.assertEqual(data[CONF_NAME], "Kids")
        self.assertEqual(data[CONF_SCHEDULE_ENTITY], "schedule.kids")
        self.assertNotIn(CONF_SWITCH_ENTITY, data)
        self.assertNotIn("monday_enabled", data)

    def test_build_entry_data_applies_options_invert(self) -> None:
        current = {CONF_NAME: "Kids", CONF_INVERT: True, "monday_enabled": True}
        data = build_entry_data(
            current,
            {CONF_NAME: "Teens", CONF_INVERT: False},
            ["switch.b"],
            "schedule.teens",
        )
        self.assertEqual(data[CONF_NAME], "Teens")
        self.assertFalse(data[CONF_INVERT])
        self.assertEqual(data[CONF_SWITCH_ENTITIES], ["switch.b"])

    def test_configured_schedule_entity(self) -> None:
        self.assertEqual(
            configured_schedule_entity({CONF_SCHEDULE_ENTITY: " schedule.kids "}),
            "schedule.kids",
        )
        self.assertIsNone(configured_schedule_entity({CONF_SCHEDULE_ENTITY: "  "}))
        self.assertIsNone(normalize_schedule_entity(None))
        self.assertIsNone(configured_schedule_entity({}))


if __name__ == "__main__":
    unittest.main()
