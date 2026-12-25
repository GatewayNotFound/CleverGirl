<div align="center">

<img src="assets/logo.png" alt="Clever Girl" width="280">

# Clever Girl OSINT

**Public registry research, local file metadata and case reports in one terminal.**

![Version](https://img.shields.io/badge/version-2.0.0-ff4081)
![Python](https://img.shields.io/badge/python-3.11%2B-24212a)
![License](https://img.shields.io/badge/license-MIT-ff4081)

[Quick start](#quick-start) · [Installation](#installation) · [Commands](#command-reference) · [Reports](#reports) · [Privacy](#privacy-and-storage) · [Development](#development)

</div>

Clever Girl is a Python terminal application for looking up public records, keeping notes alongside results and comparing saved snapshots. Each successful lookup records the query, source, UTC timestamp and results in a local SQLite database. Use the numbered menu or run one command at a time.

**Scope:** Domain, IP and ASN searches identify the relevant registry service. They do **not** identify a website owner, resolve DNS, locate a device or contact the submitted host. Organization searches use separate public directories. The application does not infer that a company owns a domain.

## Install the Debian pre-release

For Debian or Kali Linux, open **Releases** in the GitHub repository, select **`v2.0.0`**, then expand **Assets**. Download `clevergirl-osint_2.0.0-1_all.deb`, not the source archive. If the package is not listed, use the [source installation](#quick-start) instead.

> **Experimental:** This is not an official Debian or Kali package. Installation on a clean system has not been verified. The package conflicts with the separate `clevergirl` monitor. Review any proposed removals before confirming.

```bash
cd ~/Downloads
sudo apt install ./clevergirl-osint_2.0.0-1_all.deb
clevergirl-osint --version
clevergirl-osint
```

Use only one installation method. If you installed the Debian package, skip the `pipx` steps and [try the offline example](#try-it-offline-first).

## Quick start

With Python 3.11+ and `pipx` installed, run these commands from the extracted source folder containing `pyproject.toml`:

```bash
pipx install .
clevergirl-osint --version
clevergirl-osint
```

The expected version is `Clever Girl OSINT 2.0.0`. Both `clevergirl-osint` and `clevergirl` are installed. Prefer the longer command if an older tool uses `clevergirl`.

### Try it offline first

From the source folder, create a case by saving a fingerprint of the README, review it and write an HTML report:

```bash
clevergirl-osint --case demo file README.md
clevergirl-osint --case demo history
clevergirl-osint --case demo report demo.html
```

Open `demo.html` in a browser. Use a new filename on subsequent runs: the program never overwrites an existing report. The `file` command reads local files only; nothing is uploaded.

## Installation

Choose **one** method. The application runs without root privileges. Online lookups require HTTPS access and a working system CA certificate store. The current providers do not require an API key for the requests made here.

### A. Source archive with pipx (recommended)

On Debian or Kali Linux:

```bash
sudo apt update
sudo apt install python3 pipx unzip ca-certificates
python3 --version
pipx ensurepath
```

Reopen the terminal, then run the following in the directory containing the downloaded archive:

```bash
unzip CleverGirl-OSINT-2.0.zip
cd CleverGirl-OSINT
pipx install .
clevergirl-osint --help
```

If you cloned a repository instead, change into its root and start at `pipx install .`.

### B. Python wheel

```bash
pipx install ./clevergirl_osint-2.0.0-py3-none-any.whl
```

To replace a previous pipx installation of **the same OSINT package**, back up your database first, then use `pipx install --force ./clevergirl_osint-2.0.0-py3-none-any.whl`.

### C. Virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m clevergirl --version
python -m clevergirl
```

On Debian-family systems, install `python3-venv` if the first command fails. From a source checkout, `python3 -m clevergirl` also works without installation for non-PDF features. PDF output requires ReportLab 3.6 or newer, installed automatically by the Python package.

### D. Local Debian package

Follow the [Debian pre-release instructions](#install-the-debian-pre-release). If you prefer to build the package yourself, see [Development](#development).

### Verify downloaded files

If you have the release files and `SHA256SUMS.txt` in the same directory, run:

```bash
sha256sum --check --ignore-missing SHA256SUMS.txt
```

Check that the file you intend to install appears with `OK`. A checksum detects changes relative to the manifest; it does not authenticate the publisher. Use a trusted copy of the manifest.

## Interactive mode

```text
  ◆  C L E V E R   G I R L   /   OSINT 2.0
  CASE  /  default

  01  Domain / TLD registry          10  Find text in case
  02  Public IP / registry           11  ID and note
  03  AS number / registry           12  Two record IDs
  04  Legal name / GLEIF             13  Latest report filename
  05  Exact LEI / GLEIF              14  Full case filename
  06  Research institution / ROR     15  List cases
  07  Country code / World Bank      16  Switch case
  08  Local file / HTML metadata     17  ID and DELETE
  09  Recent records or ID           18  Repeated identifiers in case

  00  Exit
```

Enter a number at `cg ›`. Option **16** changes the active case for the current session. A new case appears in the case list only after its first saved record. Option **09** accepts a record ID or a blank line to list recent entries. Use **00** for a normal exit.

## Command reference

```text
clevergirl-osint [--case NAME] [ACTION [VALUE ...]]
clevergirl-osint --help
clevergirl-osint --version
```

Case names are case-sensitive and limited to 60 printable characters. Quote names and file paths containing spaces. Every new CLI invocation uses `default` unless `--case` is supplied. The interactive `use` action is not a CLI command.

### Public sources and local files

| Menu | Example | What you get |
| --- | --- | --- |
| 01 | `domain example.org` | Registry service for the top-level domain, not the individual registration |
| 02 | `ip 1.1.1.1` | Matching public IPv4 or IPv6 registry prefix and service |
| 03 | `asn AS13335` | Registry assignment range and service; a bare number also works |
| 04 | `org "Microsoft Corporation"` | Up to five legal-name matches from GLEIF |
| 05 | `lei 5493001KJTIIGC8Y1R12` | Direct lookup of a 20-character Legal Entity Identifier |
| 06 | `ror "Harvard University"` | Up to eight research organization matches, including ROR IDs and countries |
| 07 | `country IR` | World Bank name, code, capital, region and income classification when available |
| 08 | `file "saved page.html"` | Local file size, SHA-256 and selected HTML metadata |

Prefix each example with `clevergirl-osint`. Pass a domain name without a URL scheme, path or port. IP input must be public unicast. Country lookup accepts two or three letters. The local file limit is **2,000,000 bytes**. Only `.html` and `.htm` files are parsed as UTF-8 HTML. The parser reads title, language, description, keywords and selected Open Graph fields. It does not execute scripts, follow links, extract EXIF or parse PDF contents.

### Case operations

| Menu | Example | Behavior |
| --- | --- | --- |
| 09 | `history` or `history 12` | Latest 50 summaries or one complete record by ID |
| 10 | `search "Tehran"` | Case-insensitive text search across saved records; up to 50 matches |
| 11 | `note 12 "Check jurisdiction"` | Replace a record's note, up to 1,000 printable characters |
| 12 | `compare 12 18` | Unified text diff of the two result arrays, excluding notes and timestamps |
| 13 | `export latest.json` | Export the most recently saved record in the active case |
| 14 | `report case.html` | Export every record in the active case, newest first |
| 15 | `cases` | List nonempty case names and record counts across the database |
| 16 | `--case NAME` | Select a case for a command or start the menu in that case |
| 17 | `delete 12 DELETE` | Permanently remove the specified record from this case; confirmation is case-sensitive |
| 18 | `links` | List exact LEI, ROR, SHA-256 or registry-service values shared by multiple records |

IDs are assigned across the database, not by position in the displayed list. Use IDs returned by your own `history` command. Looking at an old record does **not** change which record `export` selects. A note replaces the previous note rather than appending to it.

### Example: document a public organization lookup

```bash
clevergirl-osint --case research org "Microsoft Corporation"
clevergirl-osint --case research history
```

Review the names and jurisdictions. If a result is relevant, use its returned LEI in the next command. Replace the placeholders with actual values:

```bash
clevergirl-osint --case research lei "<LEI>"
clevergirl-osint --case research note "<ID>" "Reviewed the legal name and jurisdiction"
clevergirl-osint --case research links
clevergirl-osint --case research report research.html
```

`links` highlights identical values, not inferred relationships. Two records sharing a registry endpoint need not refer to the same organization. A name match alone does not establish identity. A lapsed LEI registration does not by itself mean the entity has ceased operating.

## Reports

The filename extension selects the format. The parent directory must already exist and be writable.

| Format | Best use | Output details |
| --- | --- | --- |
| `.html` | Human review and Persian text | Standalone dark-themed page with escaped record content |
| `.json` | Reuse in scripts | UTF-8 object for `export`, array for `report` |
| `.csv` | Spreadsheet import | One row per result, JSON-encoded cells; an empty result produces a null result cell |
| `.pdf` | Printable archive | Monospaced records; non-ASCII characters are represented by Unicode escape sequences |

For Persian or other non-Latin text, prefer **HTML or JSON**. Records include `id`, `case`, `utc`, `kind`, `query`, `source`, `results` and `note`. Reports may contain sensitive notes, filenames or queries. Review them before sharing. Report files are not removed when you delete a database entry.

## Sources and interpretation

| Source | What leaves the machine |
| --- | --- |
| [IANA RDAP bootstrap](https://data.iana.org/rdap/) | A request for the DNS, IPv4, IPv6 or ASN directory. The submitted value is matched locally. |
| [GLEIF API](https://www.gleif.org/en/lei-data/gleif-api) | The submitted legal name or LEI |
| [Research Organization Registry](https://ror.readme.io/) | The submitted organization search string |
| [World Bank Country API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898590-country-api-queries) | The submitted country code |
| Local file analysis, history, notes and reports | No network request |

Providers can see ordinary connection metadata, including your public IP address. Do not send confidential terms to public search services. Online requests use a 12-second socket timeout and a 5,000,000-byte response limit. There is no automatic retry. Availability, coverage, API schemas and provider terms may change. An empty response is not proof that an entity does not exist. A successful search with no matches is stored; a failed request is not a new record.

## Privacy and storage

- Default database: `~/.local/share/clevergirl-osint/records.db`.
- Data is **not encrypted** by the application. Cases are organizational labels, not access controls.
- Existing v1 records migrate into the `default` case when the database is opened. Back up the file before upgrading; do not alternate between v1 and v2 on the same database.
- History is retained until deleted. There is no cloud synchronization or background monitoring. The local file command stores the basename and derived results, not a copy of the file.
- `CLEVERGIRL_HOME` selects a different storage directory. `NO_COLOR` disables ANSI styling. Use a private, trusted folder.

```bash
export CLEVERGIRL_HOME="$HOME/.local/share/clevergirl-work"
export NO_COLOR=1
clevergirl-osint
```

For a backup, close all running instances and copy the active storage directory to a private location. To restore, close the program and point `CLEVERGIRL_HOME` at the restored directory containing `records.db`. Do not commit databases, backups or private reports to a public repository.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `command not found` | Run `pipx list`, then `pipx ensurepath` and reopen the shell. In a virtual environment, activate it first. |
| An older program opens | Run `command -v clevergirl-osint` and `clevergirl-osint --version`. Avoid mixing package managers. |
| `No matching record in this case` | Check `cases`, the exact `--case` name, the record ID and `CLEVERGIRL_HOME`. |
| No organization matches | Check legal spelling and provider coverage. If known, try the exact LEI. |
| HTTPS or API error | Check connectivity, system time and CA certificates. For rate limits, wait before retrying. Do not disable TLS verification. |
| `File exists` | Choose a new output name. Existing reports are protected against overwriting. |
| PDF dependency missing | Install the project in a virtual environment or install `python3-reportlab` for the Debian package. |
| Persian appears escaped in PDF | Use HTML for readable multilingual reports. |

**CLI exit status:** `0` for normal completion, including a valid query with no matches; `1` for handled runtime errors; `2` for argument parsing errors; `130` for interruption or end of interactive input.

## Development

```text
CleverGirl-OSINT/
├── assets/logo.png
├── clevergirl/
│   ├── __init__.py
│   ├── __main__.py       # CLI, menu, SQLite migration and case commands
│   ├── sources.py        # Public directory clients and input validation
│   └── files.py          # File metadata and report generation
├── tests/
│   ├── test_cases.py
│   └── test_sources.py
├── build_deb.py          # Local Debian binary package helper
├── pyproject.toml        # Package metadata and console entry points
├── LICENSE
└── README.md
```

From an activated development environment in the project root:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m pip wheel --no-deps . -w dist
```

The offline tests cover directory matching, migration, case isolation, HTML parsing and escaping, comparison, notes, deletion and report creation. They do not guarantee provider availability. Build the local Debian package on a system with `dpkg-deb` using `python3 build_deb.py`. Before public distribution, replace the placeholder maintainer and verify installation, upgrades and removal in a clean environment.

### Contributing and responsible use

Keep changes focused, add offline tests using synthetic data and update the command reference when behavior changes. Do not include private records or credentials in examples or bug reports. For security issues, use a private maintainer contact or the repository's private reporting feature if enabled. Respect applicable laws, provider terms and privacy requirements. Verify important conclusions against primary records.

### Uninstall

Use the method matching your installation:

```bash
# pipx
pipx uninstall clevergirl-osint

# Debian package
sudo apt remove clevergirl-osint

# Activated virtual environment
python -m pip uninstall clevergirl-osint
```

Uninstalling the program does not remove your case database or exported files.

## License

Clever Girl OSINT is distributed under the [MIT License](LICENSE). Third-party data remains subject to its respective provider's terms. This project is independent of Kali Linux, Debian and the listed data providers.
