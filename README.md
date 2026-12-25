# Clever Girl OSINT 2.0

![Clever Girl](assets/logo.png)

Python 3.11+ terminal workspace for public registry and organization research. No keys, target requests or background jobs. Select one installation method; older `clevergirl` commands can shadow this one. Use `clevergirl-osint --version` to verify.

* Source: `pipx install .` or use `python3 -m clevergirl` here (PDF requires reportlab).
* Wheel: `pipx install ./clevergirl_osint-2.0.0-py3-none-any.whl`. If the old OSINT version is installed use `pipx install --force ./clevergirl_osint-2.0.0-py3-none-any.whl`.
* Debian-family local package: `python3 build_deb.py` then `sudo apt install ./clevergirl-osint_2.0.0-1_all.deb`. Conflicts with the separate clevergirl monitor package; review apt's proposed changes. Not an official Kali package. Replace placeholder maintainer before distribution.

## Workflow

Run `clevergirl-osint` for the numbered menu. Choose 16 to switch case for this session. CLI defaults to `default` unless --case is supplied each time. Example in an empty database (replace IDs with those printed):

```sh
clevergirl-osint --case sample org 'Microsoft Corporation'
clevergirl-osint --case sample ror 'Harvard University'
clevergirl-osint --case sample country IR
clevergirl-osint --case sample history
clevergirl-osint --case sample note 1 'Check jurisdiction before attribution'
clevergirl-osint --case sample search jurisdiction
clevergirl-osint --case sample report research.html
```

## Data scope

* `domain example.org`, `ip 1.1.1.1`, `asn AS13335`: download the corresponding IANA bootstrap list and match locally. Shows the registry service, not ownership, routing, DNS resolution, location or proof of domain existence.
* `org NAME` and `lei CODE`: GLEIF legal-name search (up to five) and direct LEI lookup. Registration status differs from entity status. Names do not prove identity.
* `ror NAME`: first eight ROR research organization matches. `country IR`: World Bank region, capital and income group. Names, codes and identifiers go to the selected provider. Coverage, response time and API limits vary. No automatic retries.
* `file PATH`: first-party local files up to 2 MB. SHA-256 and size; UTF-8 HTML also supplies selected title and description fields. No scripts run or links followed.
* `history [ID]`, `search TEXT`: latest 50 summaries or one full record by ID. `links` finds repeated LEI, ROR, file digest or registry URL across saved records. Shared registry does not imply affiliation. `compare ID ID` compares results only. `cases` lists nonempty cases. `delete ID DELETE` deletes one record, not its exports.
* `export latest.json` saves latest; `report all.json` saves active case. New files only. Extensions: html, json, csv (JSON cells per result), pdf (non-ASCII escaped; prefer HTML for Persian). Inspect files before sharing.

## Privacy and development

SQLite is unencrypted in `~/.local/share/clevergirl-osint/records.db`. Cases are labels, not access controls. Back up v1 before first use: migration moves existing records to default. Override with CLEVERGIRL_HOME. NO_COLOR disables ANSI. `python -m unittest -v` runs offline tests. `python -m pip wheel --no-deps .` builds wheel. MIT.
