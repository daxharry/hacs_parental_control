# Parental Control for Home Assistant

<p align="center">
  <img src="icon.png" alt="Parental Control" width="128" height="128">
</p>

Applies a **Schedule helper** to one or more parental control switches: they are **turned off** while the schedule is on, and **turned back on** while it is off. You can select as many switches as you want.

Originally created for **GL.iNet** parental control switches from the [ha-glinet-router](https://github.com/vithurshanselvarajah/ha-glinet-router) integration. Works with any Home Assistant switch.

This HACS integration is installed directly from the repository content, without a GitHub release.

Create the weekly windows under **Settings → Devices & services → Helpers → Schedule**, then add **Parental Control** under **Integrations** and select that helper.

## Created entities

- 🗓️ **Scheduler** *(switch)* — enable or suspend enforcement
- ⏰ **Allowed period** *(binary sensor)* — on while the Schedule helper is on
- 📅 **Weekly schedule** — linked helper at a glance
- ⏭️ **Next change**
- ℹ️ **Status**

## Icon

- HACS and Home Assistant use `custom_components/parental_control/brand/icon.png` and `custom_components/parental_control/brand/logo.png`.
- Root `icon.png` is only used to display this page.
