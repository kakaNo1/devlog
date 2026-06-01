# DevLog

A simple CLI dev journal. Log what you worked on with one command. Search by date, keyword, or tag.

## Install

```bash
pip install .
```

## Usage

```bash
# Add a log entry
devlog add "Fixed login page bug" -t bugfix,frontend

# Add entry for a specific date
devlog add "Started refactoring auth" -d 2026-05-30 -t backend

# Show today's entries
devlog today

# List all recent entries
devlog list

# List entries for a specific date
devlog list -d 2026-06-01

# List this week's entries
devlog list -w

# Filter by tag
devlog list -t bugfix

# Search by keyword
devlog search "login"

# Show statistics
devlog stats

# Delete an entry
devlog delete 3
```

Data is stored in `~/.devlog/devlog.db` (SQLite).

## License

MIT