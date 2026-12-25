# Lumen Aureum plugins

Free plugins for [Lumen Aureum](https://github.com/lumenaureum/lumenaureum), the self-hosted studio app for
photographers. They are not part of Lumen Aureum itself: a studio adds the ones it wants in **Settings, Plugins**.

| Plugin | What it does |
|---|---|
| Print orders (`prints`) | Clients order prints from their download gallery; you review, invoice, and prepare them for any lab. |
| Equipment and packing lists (`equipment`) | What your studio owns (serial numbers, prices, receipts), and a packing list per session type. |
| Crew and call sheets (`crew`) | The people you work with on a shoot, their pay as session expenses, and a call sheet to print. |
| Send sessions to your calendar (`calendar_send`) | Adds each session to your Google, Outlook, iCloud or CalDAV calendar, as "Session" with its day, start time, and length. |

## Adding one to your studio
In Lumen Aureum, open **Settings, Plugins**:
- **Discover** shows this list as a store, signed by Walk Up Web LLC: a card per plugin, each with its own page (what
  it adds, what it can reach, pictures of it), and **Get**. The studio asks for the list only when you press **Browse
  plugins**, and for a plugin's pictures only when Discover or its page is open.
- Without internet access: download the plugin's file (`<name>-<version>.zip`) from this repository's releases on a
  computer that has it, then use **Add a plugin from a file**.

Only plugins signed by Lumen Aureum are accepted. A plugin stays off until you turn it on. A studio that used one of
these when it was built into Lumen Aureum keeps everything it recorded; adding the plugin again brings it all back.

## What is here
- `plugins/<name>.py`: each plugin, written against the plugin interface in Lumen Aureum's `plugins/README.md`.
- `tests/`: their tests. They run on Lumen Aureum's own test harness: `LA_PUBLIC=/path/to/lumenaureum pytest tests`
  (the harness loads these plugins through `CRM_PLUGIN_DIRS`, as a folder of your own would). The `test_core_*.py`
  files run the core's own tests that also cover one of these plugins (marked `needs_plugin` there).
- `catalog.json` and `catalog-2.json`: the sources of the two plugin lists, for Lumen Aureum 1.9 and for 2.0 (titles, descriptions, what the store shows, versions, and where each
  plugin's files are published). The published list adds a serial number, dates, each package's SHA-256 and size,
  each picture's SHA-256, and the signature; its format is in Lumen Aureum's `plugins/README.md`.
- `assets/`: each plugin's icon (`<name>.png`, 256 px square) and pictures of its own pages (`<name>-<n>.png`), named
  in `catalog.json` and published beside the list.

## Contributing
Issues and ideas are welcome. Code contributions are not accepted, and code posted in issues or discussions isn't used
either.

## License
Copyright (C) 2026 Walk Up Web LLC.

These plugins are free software: you can redistribute them and/or modify them under the terms of the GNU Affero
General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your
option) any later version. See [LICENSE](LICENSE).

"Lumen Aureum" and its logo are trademarks of Walk Up Web LLC. The AGPL license covers the code, not the name or logo.
