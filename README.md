# Parental Control – Home Assistant integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)

HACS integration for Home Assistant that applies a **Schedule helper** to one or more parental control switches. While the selected schedule is **on**, the switches are **turned off automatically**. While it is **off** they are **turned back on**.

This integration was originally created to drive **GL.iNet parental control switches** exposed by [ha-glinet-router](https://github.com/vithurshanselvarajah/ha-glinet-router). It works with any Home Assistant switch.

---

## Purpose

On a GL.iNet router, parental control often appears as Home Assistant switches (a group, a profile, or a child's internet access). This integration **opens access during the hours defined on a Schedule helper** and **re-enables parental control the rest of the time**, without writing YAML automations.

You can select as many switches as you want on a single schedule, and add several instances if you need different helpers.

---

## How it works

| When | Default action on every selected switch |
|------|------------------------------------------|
| Schedule helper is `on` | `switch.turn_off` — parental control is deactivated |
| Schedule helper is `off` | `switch.turn_on` — parental control is reactivated |

- Time blocks are edited on the **Schedule** helper (Settings → Devices & services → Helpers). Several blocks per day are allowed.
- A window that crosses midnight is two blocks: evening until 24:00, then morning from 00:00.
- The schedule is applied when the helper changes state, every minute (retry if a switch was unavailable), and when Home Assistant starts.
- A **Scheduler** switch can suspend automatic enforcement without changing the Schedule helper.
- **Invert switch logic** flips on/off if your GL.iNet (or other) switches work the other way around.

---

## Created entities

For each instance (for example `Kids`):

| Entity | Type | Description |
|--------|------|-------------|
| `switch.kids_scheduler` | Switch | Enables or suspends the automatic schedule |
| `binary_sensor.kids_allowed_period` | Binary sensor | `on` while the linked Schedule helper is on |
| `sensor.kids_weekly_schedule` | Sensor | Linked helper name and current on/off state |
| `sensor.kids_next_change` | Sensor | Timestamp of the next on/off change (`next_event`) |
| `sensor.kids_status` | Sensor | `allowed` / `restricted` / `disabled` / `unavailable` |

Entity IDs depend on the name you give the instance. Attributes list every selected switch, its current state, and the linked Schedule helper.

---

## Installation via HACS

1. Open HACS in Home Assistant
2. Click **Integrations** → ⋮ → **Custom repositories**
3. Add the URL: `https://github.com/daxharry/hacs_parental_control`
4. Category: **Integration**
5. Click **Download**
6. Restart Home Assistant

This HACS integration is installed from the repository branch content, without a GitHub release archive. `hacs.json` therefore sets `zip_release: false`.

## Manual installation

1. Copy the `custom_components/parental_control/` folder into `/config/custom_components/`
2. Restart Home Assistant

---

## Configuration

1. Create a **Schedule** helper: **Settings → Devices & services → Helpers → Create helper → Schedule**. Draw the allowed time blocks (internet on) for each weekday.
2. Go to **Settings → Devices & services → Integrations**
3. Click **Add integration** and search for **Parental Control**
4. Give it a name (for example a child's name)
5. Select **one or more** parental control switches (GL.iNet switches from ha-glinet-router, or any other switches)
6. Select the Schedule helper created above

Parental Control appears under **Integrations**. Time blocks are edited on the Schedule helper.

### View and edit the current config

1. Open **Settings → Devices & services → Integrations**
2. Select **Parental Control**
3. Click **Configure** to change the name, switches, invert option, or linked helper

Edit the weekly windows on the Schedule helper itself (**Settings → Devices & services → Helpers**).

The **Weekly schedule** sensor on the device shows the linked helper and whether it is currently on.

### Example

| Day | Blocks on the Schedule helper |
|-----|-------------------------------|
| Monday – Friday | 16:00 – 20:00 |
| Saturday – Sunday | 10:00 – 21:00 |

During those hours the Schedule helper is on, so every selected GL.iNet parental control switch is turned off (access allowed). The rest of the time they are turned back on.

---

## Existing installs (1.2.x)

After updating to 1.3.0 the previous per-day windows keep running until you open **Configure** and select a Schedule helper. Recreate overnight windows as two blocks. Once a helper is saved, the old weekday fields are removed.

---

## Requirements

- Home Assistant ≥ 2024.1.0
- A [Schedule helper](https://www.home-assistant.io/integrations/schedule/)
- One or more existing switches in Home Assistant, typically parental control switches from [ha-glinet-router](https://github.com/vithurshanselvarajah/ha-glinet-router)

---

## Icon

- HACS and Home Assistant use `custom_components/parental_control/brand/icon.png` and `custom_components/parental_control/brand/logo.png`
- Root `icon.png` is used for GitHub display
- Entities use `mdi:*` icons

---

## License

MIT License
