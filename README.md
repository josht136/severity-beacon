# Severity Beacon Lights

Poll Zabbix for open problems and drive Home Assistant RGB lights from the highest severity. Optional audio, notifications, and desk buttons can suppress lights, audio, or both.

Inspired by [Severity_Beacon](https://github.com/sgevents-sam/Severity_Beacon). This project uses Home Assistant lights in place of a WERMA serial beacon.

**Recommended install:** the Home Assistant Supervisor add-on in [`severity-beacon/`](severity-beacon/). Full steps are in [INSTALL.md](INSTALL.md).

## What you need

- Home Assistant OS or Home Assistant Supervised (the add-on needs Supervisor)
- A light entity that supports `rgb_color`
- A Zabbix frontend the Home Assistant host can reach
- A read-only Zabbix API token

Home Assistant Container and Core cannot install add-ons. Use the [Python poller](INSTALL.md#python-poller) or the [HA REST package](INSTALL.md#home-assistant-rest-package) on those installs.

## Quick start (add-on)

1. In Zabbix, create a read-only API token (**Users → API tokens**).
2. In Home Assistant, open **Settings → Add-ons → Add-on store → ⋮ → Repositories**.
3. Add `https://github.com/josht136/severity-beacon`.
4. Install **Severity Beacon Lights**. The first build can take several minutes.
5. Open **Configuration** (or **Open Web UI**) and set:
   - **Zabbix URL** — your frontend base URL, for example `https://zabbix.example.com`
   - **Zabbix API token**
   - **Light entity** — for example `light.office_strip`
6. Start the add-on. Turn on **Start on boot** and **Auto update**.
7. Open **Open Web UI** to set Base/Recovery colours, per-severity modes, extra lights, audio, and mute buttons.

With no open problems the lights sit on the Base colour (white by default). When problems clear, Recovery plays briefly, then Base returns. The highest unacknowledged, unsuppressed severity wins.

Default alert colours:

| Severity | Default |
|----------|---------|
| None | Base (white) |
| 0 Not classified | Yellow / green pattern |
| 1 Information | Blue, then fade toward green |
| 2 Warning | Steady orange |
| 3 Average | Steady deep orange |
| 4 High | Steady red |
| 5 Disaster | Red / orange fade until cleared |

## Verify

1. Add-on **Log** shows polling and the current severity.
2. **Open Web UI** live status matches Zabbix.
3. Use a severity **Test** button. The configured lights should change for a few seconds, then live polling resumes.
4. Confirm the light entity in Home Assistant (**Developer tools → States**).

## Other ways to run it

| Method | When to use | Guide |
|--------|-------------|--------|
| Supervisor add-on from GitHub | Home Assistant OS / Supervised | [INSTALL.md](INSTALL.md#install-the-add-on-from-github) |
| Local add-on folder | Offline or private copy | [INSTALL.md](INSTALL.md#install-the-add-on-from-a-local-folder) |
| Python poller | No Supervisor, or a host-side process | [README-zabbix-led.md](README-zabbix-led.md) |
| HA REST package | Home Assistant polls Zabbix itself | [INSTALL.md](INSTALL.md#home-assistant-rest-package) |

Run one poller at a time. Two copies will both try to set the same lights.

## Repository layout

| Path | Role |
|------|------|
| [`severity-beacon/`](severity-beacon/) | Supervisor add-on (poller, Ingress UI, Dockerfile) |
| [`severity-beacon/DOCS.md`](severity-beacon/DOCS.md) | Add-on behaviour and option reference |
| [`severity-beacon/CHANGELOG.md`](severity-beacon/CHANGELOG.md) | Add-on version history |
| [`severity_beacon_ha.py`](severity_beacon_ha.py) | Standalone Python poller |
| [`packages/zabbix_severity_beacon.yaml`](packages/zabbix_severity_beacon.yaml) | Optional HA-native REST poll |
| [`ha-automation-zabbix-led.yaml`](ha-automation-zabbix-led.yaml) | Webhook automation used by the simple poller |
| [`KOTI-Desk-Button.pdf`](KOTI-Desk-Button.pdf) | Desk-button behaviour for the office setup |
| [`INSTALL.md`](INSTALL.md) | Install, first-run setup, and troubleshooting |

## Secrets

Keep the Zabbix API token in the add-on configuration, `severity_beacon_ha.env`, or Home Assistant `secrets.yaml`. The env and secrets files are gitignored. Repository examples use placeholders such as `YOUR_TOKEN_HERE`.

## Further reading

- [Install and setup](INSTALL.md)
- [Add-on documentation](severity-beacon/DOCS.md)
- [Simple poller notes](README-zabbix-led.md)
