"""Config flow for Parental Control."""

from __future__ import annotations

from typing import Any

try:
    import probatio as vol
except ImportError:  # Home Assistant < 2026.9 still ships voluptuous
    import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    TextSelector,
)

from .const import (
    CONF_INVERT,
    CONF_NAME,
    CONF_SCHEDULE_ENTITY,
    CONF_SWITCH_ENTITIES,
    DOMAIN,
    build_entry_data,
    configured_schedule_entity,
    normalize_schedule_entity,
    normalize_switch_entities,
)
from .schedule import options_placeholder_summary


def _base_defaults() -> dict[str, Any]:
    return {
        CONF_NAME: "",
        CONF_INVERT: False,
        CONF_SWITCH_ENTITIES: [],
        CONF_SCHEDULE_ENTITY: "",
    }


def _title_from_switches(hass, entity_ids: list[str]) -> str:
    names: list[str] = []
    for entity_id in entity_ids[:3]:
        state = hass.states.get(entity_id)
        names.append(state.name if state else entity_id)
    title = ", ".join(names) if names else "Parental Control"
    if len(entity_ids) > 3:
        title += f" +{len(entity_ids) - 3}"
    return title


def _user_schema(defaults: dict[str, Any]) -> vol.Schema:
    switch_selector = EntitySelector(
        EntitySelectorConfig(domain="switch", multiple=True)
    )
    entity_ids = normalize_switch_entities(defaults)
    fields: dict[Any, Any] = {
        vol.Required(CONF_NAME, default=defaults.get(CONF_NAME) or ""): TextSelector(),
    }
    if entity_ids:
        fields[
            vol.Required(CONF_SWITCH_ENTITIES, default=entity_ids)
        ] = switch_selector
    else:
        fields[vol.Required(CONF_SWITCH_ENTITIES)] = switch_selector
    fields[
        vol.Optional(CONF_INVERT, default=bool(defaults.get(CONF_INVERT, False)))
    ] = BooleanSelector()
    return vol.Schema(fields)


def _schedule_schema(defaults: dict[str, Any]) -> vol.Schema:
    selector = EntitySelector(EntitySelectorConfig(domain="schedule"))
    entity_id = configured_schedule_entity(defaults)
    if entity_id:
        return vol.Schema(
            {vol.Required(CONF_SCHEDULE_ENTITY, default=entity_id): selector}
        )
    return vol.Schema({vol.Required(CONF_SCHEDULE_ENTITY): selector})


def _options_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Identity fields plus the linked Schedule helper."""
    fields: dict[Any, Any] = dict(_user_schema(defaults).schema)
    fields.update(_schedule_schema(defaults).schema)
    return vol.Schema(fields)


class ParentalControlConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Parental Control."""

    VERSION = 3

    def __init__(self) -> None:
        self._data: dict[str, Any] = _base_defaults()

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return ParentalControlOptionsFlow(config_entry)

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}

        if user_input is not None:
            entity_ids = normalize_switch_entities(user_input)
            if not entity_ids:
                errors[CONF_SWITCH_ENTITIES] = "no_switches"
            else:
                name = (user_input.get(CONF_NAME) or "").strip()
                if not name:
                    name = _title_from_switches(self.hass, entity_ids)
                self._data[CONF_NAME] = name
                self._data[CONF_SWITCH_ENTITIES] = entity_ids
                self._data[CONF_INVERT] = bool(user_input.get(CONF_INVERT, False))

                await self.async_set_unique_id(",".join(sorted(entity_ids)))
                self._abort_if_unique_id_configured()
                return await self.async_step_schedule()

        return self.async_show_form(
            step_id="user",
            data_schema=_user_schema(self._data),
            errors=errors,
        )

    async def async_step_schedule(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}

        if user_input is not None:
            schedule_entity_id = normalize_schedule_entity(
                user_input.get(CONF_SCHEDULE_ENTITY)
            )
            if not schedule_entity_id:
                errors[CONF_SCHEDULE_ENTITY] = "no_schedule"
            else:
                data = build_entry_data(
                    self._data,
                    user_input,
                    self._data[CONF_SWITCH_ENTITIES],
                    schedule_entity_id,
                )
                return self.async_create_entry(
                    title=data[CONF_NAME],
                    data=data,
                )

        return self.async_show_form(
            step_id="schedule",
            data_schema=_schedule_schema(self._data),
            errors=errors,
        )


class ParentalControlOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Parental Control."""

    def __init__(self, config_entry: config_entries.ConfigEntry | None = None) -> None:
        self._config_entry = config_entry

    @property
    def _entry(self) -> config_entries.ConfigEntry:
        return getattr(self, "config_entry", None) or self._config_entry

    def _current(self) -> dict[str, Any]:
        current = _base_defaults()
        current.update(dict(self._entry.data))
        current.update(dict(self._entry.options))
        current[CONF_SWITCH_ENTITIES] = normalize_switch_entities(current)
        return current

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        current = self._current()
        errors: dict[str, str] = {}

        if user_input is not None:
            entity_ids = normalize_switch_entities(user_input)
            if not entity_ids:
                errors[CONF_SWITCH_ENTITIES] = "no_switches"
            schedule_entity_id = normalize_schedule_entity(
                user_input.get(CONF_SCHEDULE_ENTITY)
            )
            if not schedule_entity_id:
                errors[CONF_SCHEDULE_ENTITY] = "no_schedule"
            if not errors:
                data = build_entry_data(
                    dict(self._entry.data), user_input, entity_ids, schedule_entity_id
                )
                self.hass.config_entries.async_update_entry(
                    self._entry,
                    title=data[CONF_NAME],
                    data=data,
                )
                return self.async_create_entry(
                    title="",
                    data={CONF_SCHEDULE_ENTITY: schedule_entity_id},
                )
            current = {**current, **user_input}
            current[CONF_SWITCH_ENTITIES] = entity_ids

        return self.async_show_form(
            step_id="init",
            data_schema=_options_schema(current),
            errors=errors,
            description_placeholders={"summary": options_placeholder_summary(current)},
        )
