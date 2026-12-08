<p align="center"><img src="assets/banner.svg" alt="inptdesk, campus helpdesk tickets from the terminal" width="820"></p>

<p align="center">
<a href="https://github.com/Anaximandr0s/inptdesk/actions/workflows/ci.yml"><img src="https://github.com/Anaximandr0s/inptdesk/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<img src="https://img.shields.io/badge/python-3.11%2B-3776ab" alt="Python 3.11+">
<img src="https://img.shields.io/badge/runtime%20dependencies-0-2ea44f" alt="No runtime dependencies">
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
</p>

inptdesk is the helpdesk ticket tool of a small student team. It reads, searches and exports campus support tickets such as `INPT-2026-0042`. [Lire en français](README.fr.md).

> Unofficial student project inspired by INPT. It is not affiliated with, or endorsed by, the Institut National des Postes et Télécommunications.

## New here?

You have just joined the team. Read [the challenge rules](docs/CHALLENGE.md), start with [docs/ONBOARDING.md](docs/ONBOARDING.md), keep [docs/WORKFLOW.md](docs/WORKFLOW.md) open, and use the [work cards](docs/cards/) when you are stuck.

## Quickstart

```bash
git clone https://github.com/<your-handle>/inptdesk.git
cd inptdesk
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

inptdesk import examples/tickets.json
inptdesk search wi-fi
```

No local Python? Open the repository in GitHub Codespaces; the dev container sets everything up.

<p align="center"><img src="assets/demo.svg" alt="Terminal session: import, search, parse and export" width="720"></p>

## Commands

| Command | What it does |
|---|---|
| `inptdesk import FILE` | Load tickets from a JSON file. Safe to run twice. |
| `inptdesk search QUERY` | Search ids, titles and bodies. |
| `inptdesk parse ID` | Check and normalise a ticket id. |
| `inptdesk export --name FILE` | Write a Markdown report into the exports folder. |

Settings come from the environment: `INPT_DATA_DIR` (default `.inptdesk`) and `INPT_EXPORT_DIR` (default `exports`). See `.env.example`.

## Architecture

```mermaid
flowchart LR
    json[tickets.json] --> importer
    importer --> store[(local store)]
    store --> search
    store --> exporter
    exporter --> reports[exports/]
    cli --> importer & search & exporter & parser
    importer --> parser
```

| Module | Role |
|---|---|
| `cli.py` | Arguments and output |
| `parser.py` | Ticket identifiers |
| `store.py` | One JSON file on disk |
| `importer.py`, `search.py`, `exporter.py` | One job each |
| `config.py` | Environment variables |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Commits follow Conventional Commits and every change arrives as a pull request. Security problems follow [SECURITY.md](SECURITY.md).

## Hall of Fame

People whose first contribution passed verification. The bot maintains this table.

<!-- HOF:START -->
_No one yet. Be the first._
<!-- HOF:END -->

## License

[MIT](LICENSE)
