# r/Petloss Reddit Data Scraper

A Python-based tool to extract all historical data from the r/Petloss subreddit, including posts and nested comment trees, with user privacy protection through anonymization.

## Features

- **Complete Historical Data Extraction**: Goes beyond the 1,000-post API limit using archival tools
- **Full Comment Trees**: Extracts all nested replies and maintains parent-child relationships
- **Privacy Protection**: Anonymizes usernames using secure hashing
- **Multiple Export Formats**: Supports both CSV and JSON output
- **Reddit ToS Compliance**: Follows Reddit's 2026 Responsible Builder Policy
- **Rate Limiting**: Respects API limits with built-in rate limiting

## Requirements

- Python 3.8+
- Reddit API credentials (client_id, client_secret)
- Pushshift API access (for historical data)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd petloss-reddit-scraper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp env.example .env
# Edit .env with your Reddit API credentials
```

## Configuration

Create a `.env` file with your Reddit API credentials:

```
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=YourApp/1.0 by YourUsername
```

## Usage

### Basic Usage

```bash
python src/scraper.py
```

### With Custom Options

```bash
python src/scraper.py --subreddit Petloss --format csv --output data/petloss_data.csv
```

## Output Format

### Posts Data
- `post_id`: Reddit post ID
- `title`: Post title
- `body`: Post body/text
- `author_id`: Anonymized author identifier
- `timestamp`: UTC timestamp
- `permalink`: Full Reddit permalink
- `upvote_count`: Number of upvotes

### Comments Data
- `comment_id`: Reddit comment ID
- `post_id`: Parent post ID
- `parent_id`: Parent comment ID (null if top-level)
- `body`: Comment body/text
- `author_id`: Anonymized author identifier
- `timestamp`: UTC timestamp
- `upvote_count`: Number of upvotes

## Privacy & Compliance

- **Anonymization**: All usernames are hashed using SHA-256 and replaced with unique IDs
- **ToS Compliance**: Follows Reddit's API terms of service and Responsible Builder Policy
- **Rate Limiting**: Implements rate limiting to prevent API abuse

## Project Structure

```
petloss-reddit-scraper/
├── src/
│   ├── scraper.py           # Main scraper logic
│   ├── anonymizer.py        # Username anonymization
│   ├── api_client.py        # Reddit/Pushshift API clients
│   ├── data_processor.py    # Data processing and export
│   └── config.py            # Configuration settings
├── data/                    # Output directory
├── logs/                    # Log files
├── requirements.txt
├── README.md
└── .gitignore
```

## License

This project is for research and data collection purposes. Please ensure compliance with Reddit's Terms of Service and API usage policies.
