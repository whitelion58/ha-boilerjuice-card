# BoilerJuice heating-oil price card for Home Assistant

A chart of UK heating-oil prices on your dashboard — daily 1,000 L Kerosene28 price
for the UK + England / Wales / Scotland / N. Ireland, with 1-week to 4-year range
buttons and an ex/inc-VAT toggle. Data comes from BoilerJuice's public price chart.

It also creates `sensor.heating_oil_price` (current UK price, p/L) you can use in tiles
or price-drop automations.

**Heads-up:** UK-only, and it reads an *unofficial* BoilerJuice endpoint (no public API),
so it's for personal use and could break if they change their site. One polite fetch a day.

---

## What's in this bundle

| File | Goes to |
|---|---|
| `fetch.py` | `config/www/heating-oil/fetch.py` — pulls the price history once a day |
| `chart.html` | `config/www/heating-oil/chart.html` — the chart page (served at `/local/...`) |
| `heating_oil.yaml` | `config/packages/heating_oil.yaml` — the sensor + fetch command |

## Install (5 steps)

1. **Copy the two web files** into `config/www/heating-oil/` (create the folders if
   needed): `fetch.py` and `chart.html`. (`www` is served by HA at `/local/`.)

2. **Add the package.** Easiest way — enable packages by adding this to
   `configuration.yaml` (skip if you already have it):
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   then drop `heating_oil.yaml` into a `config/packages/` folder.
   *(Alternatively, paste the `shell_command:` and `command_line:` blocks from
   `heating_oil.yaml` into your existing config.)*

3. **Add the daily fetch automation** (Settings → Automations → ⋮ → Edit in YAML, or
   paste into `automations.yaml`):
   ```yaml
   - alias: Heating Oil - daily price fetch (BoilerJuice)
     trigger:
       - platform: time
         at: "06:30:00"
       - platform: homeassistant
         event: start
     action:
       - delay: "00:00:30"
       - service: shell_command.fetch_heating_oil
       - delay: "00:00:05"
       - service: homeassistant.update_entity
         target:
           entity_id: sensor.heating_oil_price
     mode: single
   ```

4. **Restart Home Assistant** (Developer Tools → YAML → Restart) so the package and
   sensor load. After it restarts, run the fetcher once: Developer Tools → Actions →
   `shell_command.fetch_heating_oil` → Perform action. That writes
   `config/www/heating-oil/data.json`.

5. **Add the card** to any dashboard (Edit dashboard → Add card → Manual):
   ```yaml
   type: iframe
   url: /local/heating-oil/chart.html
   aspect_ratio: 90%
   ```

That's it — the chart should appear with live prices, and refresh itself every morning.

## Troubleshooting

- **Chart says "Price data unavailable"** → the fetcher hasn't run yet. Do step 4's
  "Perform action", then reload the page. Check `config/www/heating-oil/data.json` exists.
- **`shell_command` does nothing** → make sure the line in step 2 is present and HA was
  restarted. The HA container already has `python3`; the script only uses the standard
  library (no extra installs).
- **Buttons hard to read** → the chart is a self-contained dark panel; it should be fine
  on light or dark themes. Hard-refresh the page if it looks cached.
- **Not in the UK** → BoilerJuice is UK heating oil only; the data won't be meaningful
  elsewhere.
