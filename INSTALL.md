# Install and set up Severity Beacon Lights

This guide covers first-time install, Zabbix and Home Assistant prerequisites, add-on configuration, and the alternative pollers in this repository.

The Supervisor add-on is the full product: multi-light registry, Base/Recovery, per-severity Steady or Pattern modes, audio, notifications, and mute buttons. The Python poller and HA REST package are simpler paths with fewer features.

## Choose an install path

| Path | Home Assistant type | Features |
|------|---------------------|----------|
| [Add-on from GitHub](#install-the-add-on-from-github) | OS or Supervised | Full add-on, updates from this repo |
| [Add-on from a local folder](#install-the-add-on-from-a-local-folder) | OS or Supervised | Full add-on, manual file updates |
| [Python poller](#python-poller) | Any, plus a Python 3 host | Polls Zabbix and sets one light |
| [HA REST package](#home-assistant-rest-package) | Any with packages enabled | HA polls Zabbix; green / orange / red |

Use one path. Stop the Python poller and disable the REST package before you start the add-on.

## Prerequisites

### Home Assistant

- **Add-on:** Home Assistant OS or Supervised, with the Add-on store available.
- **Light:** an entity that supports `rgb_color` (a strip, bulb, or light group). Confirm the entity id under **Developer tools → States**.
- **Network:** the Home Assistant host must reach the Zabbix frontend URL.

Home Assistant Container and Core do not include Supervisor, so they cannot install this add-on.

### Zabbix

- Zabbix with the JSON-RPC API enabled (the default `/api_jsonrpc.php` path). Existing notes in this repo expect Zabbix 7.x.
- A user that can call `problem.get` (and `host.get` if you filter by host group).
- A **read-only API token** for that user.

Create the token in the Zabbix UI:

1. Open **Users → API tokens** (or the user profile → **API tokens**).
2. Create a token. Prefer a dedicated read-only user.
3. Copy the token once. Store it only in the add-on config, `severity_beacon_ha.env`, or HA `secrets.yaml`.

Optional: note a host group id if the lights should follow one group only.

### Optional extras (add-on)

- `media_player.*` and `tts.*` entities for alert speech and button confirmations
- `notify.*` service for High / Disaster
- `button`, `input_button`, `event`, or `binary_sensor` helpers for mute / suppress buttons

Zigbee short, double, and long press are device triggers. Point each gesture at its own helper, then put that helper in the matching list. See [Desk buttons](#desk-buttons).

## Install the add-on from GitHub

Home Assistant discovers an add-on when `config.yaml` sits in a top-level folder of the git repository. This repo uses `severity-beacon/`. `repository.yaml` at the root names the store entry **Severity Beacon Lights**.

1. Open **Settings → Add-ons → Add-on store**.
2. Open the **⋮** menu → **Repositories**.
3. Add:

   ```text
   https://github.com/josht136/severity-beacon
   ```

4. Close the dialog. Find **Severity Beacon Lights** in the store (refresh the store if it does not appear yet).
5. Click **Install**. The first image build can take several minutes.
6. Open the add-on page and complete [First-run configuration](#first-run-configuration).
7. Click **Start**.
8. Turn on **Start on boot** and **Auto update**.

Supervisor reads the `version` field in `severity-beacon/config.yaml`. With **Auto update** on, a higher version installs automatically. Use **Check for updates** on the add-on store menu to refresh immediately.

Do not also install a local-folder copy (`local_severity_beacon`). Two copies will both drive the same lights.

## Install the add-on from a local folder

Use this when the HA host cannot add the GitHub repository, or you are testing unreleased files.

1. Copy the `severity-beacon` directory to `/addons/severity_beacon` on the Home Assistant host.
2. Open **Settings → Add-ons → Add-on store → ⋮ → Check for updates** (this also refreshes local add-ons).
3. Install **Severity Beacon Lights**.
4. Configure and start it as in the GitHub path.

Local copies do not follow the GitHub version. After you replace the files, use **Rebuild** on the add-on page.

## First-run configuration

You can set connection fields on the add-on **Configuration** tab or in **Open Web UI**. Prefer the Web UI for colours, patterns, lights, audio, and buttons.

### Connection

| Field | What to enter |
|-------|----------------|
| Zabbix URL | Frontend base URL, for example `https://zabbix.example.com`. `/api_jsonrpc.php` is appended if missing. |
| Zabbix API token | The read-only token. Leave the field blank later to keep the stored value. |
| Poll interval (seconds) | How often to call `problem.get`. Default `45`. Range 5–3600. |
| Host group ID | Optional. Empty means all hosts. |
| Severities | Comma-separated list. Default `0,1,2,3,4,5`. |
| Brightness | `1`–`255`. Default `255`. |

The default light entity in the add-on schema is `light.koti_office_strip_led`. Change it to your entity before you rely on the lights.

Save, then **Start** or **Restart** the add-on if it is already running. Later Web UI saves hot-reload; a restart is not required for colour and pattern changes.

### Lights

In **Open Web UI → Lights**, add every light or group the beacon may control. Per-severity and per-pattern-step targets pick from this list.

RGB `0,0,0` (or brightness 0) turns those lights off.

### Base and Recovery

- **Base** — idle colour when no matching problems are open (default white).
- **Recovery** — brief colour after alerts clear (default soft cyan-green), then Base.
- **Test recovery** — previews Recovery → Base on the lights.

A new alert during Recovery aborts Recovery and shows the alert.

### Alert severities

For each severity 0–5:

- **Steady** — one colour
- **Pattern** — colour steps with snap or fade, plus a window in seconds (`0` = keep playing until that severity clears or a higher one wins)
- **Test** — saves, previews that severity for about 8 seconds, then resumes live polling

Highest open severity wins. Filters are fixed: `acknowledged=false`, `suppressed=false`.

### Audio and notify (optional)

1. Enable **Audio alerts**.
2. Set a default **media player** and, for speech, a **TTS entity**.
3. Per severity, choose none, media, TTS, or repeating media. **Read Zabbix alert body** speaks **Message - Host - Problem**.
4. Optional: quiet hours (`HH:MM`) skip Info/Warning audio; a recovery chime can play on clear.
5. Optional: a **notify** service and the severities that should fire it (default `4,5`).

Button confirmations need both a media player and a TTS entity. They still speak when alert audio is suppressed.

### Mute and suppress buttons (optional)

In **Open Web UI → Mute buttons**, assign helpers to three lists:

| List | Press |
|------|--------|
| Mute buttons | Full suppress. Lights return to Base and alert audio stops. A higher severity, a clear, or the timeout can release it. |
| Audio only | Alert audio stays off until the same button is pressed again. Lights keep following severity. |
| Lights only | Lights go to Base once, then the beacon stops sending light commands so a scene can hold. Press again to resume. |

Helpers are checked about once a second. Zabbix still uses the poll interval.

You can also call the add-on Ingress API from an automation: `POST /api/mute`, `/api/unmute`, `/api/audio/toggle`, `/api/lights/toggle`.

## Verify the add-on

1. **Settings → Add-ons → Severity Beacon Lights → Log**
   - Startup line includes the poll interval and light list.
   - After a poll, the log shows the current severity.
   - `zabbix_api_token is empty` means the token is missing.
2. **Open Web UI** — the live status line should match Zabbix (clear, or the active severity).
3. Click **Test** on Warning or High. The lights should change, then return to live state.
4. In Home Assistant, open the light entity and confirm `rgb_color` matches the active state.

If the light never changes, confirm the entity supports `rgb_color` and that the add-on has `homeassistant_api: true` (set in `config.yaml`).

## Desk buttons

The office desk-button sheet is [`KOTI-Desk-Button.pdf`](KOTI-Desk-Button.pdf). Typical wiring:

1. Create one HA helper per gesture.
2. Point the device trigger at that helper.
3. Put the helper in the matching Mute / Audio only / Lights only list.
4. Set a media player and TTS entity so each press can speak.

A press is picked up within about a second. Spoken lines include “Lights and audio suppressed.”, “Audio suppressed.”, and “Lights suppressed.”

## Python poller

Use this on a host that can reach both Zabbix and Home Assistant. It needs Python 3 and the standard library only.

```bash
git clone https://github.com/josht136/severity-beacon.git
cd severity-beacon
cp severity_beacon_ha.env.example severity_beacon_ha.env
```

Edit `severity_beacon_ha.env`:

1. Set `ZABBIX_API_TOKEN` to the real token.
2. Set `ZABBIX_URL` and `HA_BASE` for your network.
3. Set `HA_ENTITY` to your light.
4. Choose `HA_MODE`:
   - `webhook` (default) — posts to the existing **Zabbix LED status** automation. No HA long-lived token. Colours collapse to green / orange / red.
   - `api` — calls `light.turn_on` with the full colour scale. Requires `HA_TOKEN` (HA **Profile → Long-lived access tokens**).

Webhook mode needs the automation in [`ha-automation-zabbix-led.yaml`](ha-automation-zabbix-led.yaml) loaded in Home Assistant, with webhook id `zabbix_led_status`.

```bash
python3 severity_beacon_ha.py probe-url   # Zabbix version, no token
python3 severity_beacon_ha.py once        # one poll after the token is set
python3 severity_beacon_ha.py run         # continuous poll
```

Keep `run` in `tmux`, `screen`, or a systemd unit. Example user service:

```ini
[Unit]
Description=Severity Beacon HA poller
After=network-online.target

[Service]
WorkingDirectory=/path/to/severity-beacon
ExecStart=/usr/bin/python3 /path/to/severity-beacon/severity_beacon_ha.py run
Restart=on-failure

[Install]
WantedBy=default.target
```

Details and colour tables: [README-zabbix-led.md](README-zabbix-led.md).

To exercise the webhook path without Zabbix:

```bash
./test-led-colors.sh webhook
```

## Home Assistant REST package

Home Assistant itself polls Zabbix. No add-on and no Python process.

1. Copy the keys from [`secrets.yaml.example`](secrets.yaml.example) into `/config/secrets.yaml` and paste the real token.
2. Copy [`packages/zabbix_severity_beacon.yaml`](packages/zabbix_severity_beacon.yaml) to `/config/packages/zabbix_severity_beacon.yaml`.
3. Point the `rest:` `resource` at your Zabbix `/api_jsonrpc.php` URL if it is not the example host.
4. Ensure `configuration.yaml` includes packages:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

5. **Developer tools → YAML → Check configuration**, then restart Home Assistant.

Entities added: `sensor.zabbix_max_severity`, `sensor.zabbix_led_color`, automation `zabbix_severity_beacon_led`.

This path maps severities to green / orange / red on one light. Change `light.koti_office_strip_led` in the package if your entity id differs.

## Legacy inbound webhook

Cloud Zabbix often cannot reach a private Home Assistant address, so inbound webhooks are for LAN tests.

- Automation: [`ha-automation-zabbix-led.yaml`](ha-automation-zabbix-led.yaml)
- URL: `http://homeassistant.local/api/webhook/zabbix_led_status`
- Optional Zabbix media type: [`zabbix-media-type-ha-led.json`](zabbix-media-type-ha-led.json)

The add-on and the Python poller pull from Zabbix. They do not need this inbound path, except the Python poller in `HA_MODE=webhook`, which posts to the same automation.

## Optional Windows Hyper-V helpers

These scripts start, stop, or snapshot a Hyper-V VM named `HomeAssistant`. They are host helpers for that lab layout. They do not install the add-on.

From elevated PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\Start-HomeAssistant.ps1
.\scripts\start-ha.ps1
.\scripts\stop-ha.ps1
.\scripts\checkpoint-ha.ps1
```

Hyper-V cannot pass through USB Zigbee or Z-Wave sticks. After the VM is up, open `http://homeassistant.local:8123` and continue with the add-on install.

## Updates

| Install | How to update |
|---------|----------------|
| GitHub add-on | Bump is automatic with **Auto update**, or **Update** on the add-on page |
| Local add-on folder | Replace `/addons/severity_beacon`, then **Rebuild** |
| Python poller | `git pull`, then restart the process |
| REST package | Copy the new YAML into `/config/packages`, then reload or restart HA |

Read [`severity-beacon/CHANGELOG.md`](severity-beacon/CHANGELOG.md) before a major add-on upgrade. Version 0.6.0 changed the idle colour default from green to white.

## Troubleshooting

| Symptom | What to check |
|---------|----------------|
| Add-on missing from the store | Repository URL added; store refreshed; `severity-beacon/config.yaml` present on the default branch |
| First install stays on “building” | Wait several minutes; check Supervisor logs if the build fails |
| `zabbix_api_token is empty` | Token set in Configuration or Web UI; blank Web UI field keeps the previous token |
| Zabbix errors in the log | URL reachable from the HA host; token valid; user can call `problem.get` |
| Lights do not change | Correct entity id; entity supports `rgb_color`; add-on started; lights-only suppress is off |
| Ingress blank or 404 | Rebuild after upgrade; use **Open Web UI** on the add-on page |
| Two systems fighting over the lights | Stop the Python poller and disable the REST automation while the add-on runs |
| Button press does nothing | Helper entity id in the right list; helper `last_changed` updates on press; media player + TTS set if you expect speech |
| Python `probe-url` fails | `ZABBIX_URL` in the env file; DNS and TLS from that host |
| Python `once` exits immediately | Token still `YOUR_TOKEN_HERE`, or env file not next to the script |

Add-on logs: **Settings → Add-ons → Severity Beacon Lights → Log**.

## Security

- Store tokens only in add-on options, `severity_beacon_ha.env`, or `/config/secrets.yaml`.
- Prefer a read-only Zabbix API token.
- Prefer add-on or webhook paths so a Home Assistant long-lived token is unnecessary.
- If a long-lived HA token was shared during setup, revoke it under **Profile → Long-lived access tokens**.
- Do not commit `severity_beacon_ha.env`, `secrets.yaml`, or live tokens.

## Next

- Tweak colours and patterns in [severity-beacon/DOCS.md](severity-beacon/DOCS.md)
- Read [README.md](README.md) for the repository overview
