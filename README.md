# Reddit Content Organizer

A lightweight Python tool that aggregates and organizes public Reddit posts from selected subreddits into a structured feed. Useful for staying on top of freelance opportunities, job boards, and community discussions without manually checking each subreddit.

## Features

- Fetch recent posts from multiple subreddits in one run
- Filter by post flair, keywords, or minimum score
- Export results to JSON or display in terminal
- Configurable via YAML -- no code changes needed
- Read-only -- never posts, votes, or comments

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a Reddit app at [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps) (script type), then copy `.env.example` to `.env` and fill in your credentials.

## Usage

```bash
# Display latest posts in terminal
python main.py

# Export to JSON file
python main.py --output feeds/latest.json

# Filter by keyword
python main.py --keyword "python"

# Specify a different config
python main.py --config my_config.yaml
```

## Configuration

Edit `config.yaml` to add or remove subreddits and adjust filters:

```yaml
subreddits:
  - forhire
  - hiring
  - freelanceDevelopers

filters:
  min_score: 1
  max_age_hours: 48
  keywords: []
```

## License

MIT
