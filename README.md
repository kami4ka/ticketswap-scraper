# TicketSwap Event Scraper

A Python scraper for extracting event listings from [TicketSwap.com](https://www.ticketswap.com/) using the [ScrapingAnt](https://scrapingant.com/) web scraping API.

## Features

- Scrapes event listings from TicketSwap browse page
- Extracts comprehensive event details:
  - Event ID (UUID or slug)
  - Title
  - Venue name
  - City
  - Date/time
  - Available ticket count
  - Event URL
- Supports multiple time period filters
- Exports data to CSV and JSON formats
- Handles JavaScript-rendered content via ScrapingAnt
- Deduplicates events automatically

## Prerequisites

- Python 3.8+
- ScrapingAnt API key ([Get free API key](https://scrapingant.com/))

> **Note:** The ScrapingAnt free plan has a concurrency limit of 1 thread. For higher throughput, consider upgrading to a paid plan.

## Installation

1. Clone this repository:
```bash
git clone https://github.com/kami4ka/ticketswap-scraper.git
cd ticketswap-scraper
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set your ScrapingAnt API key:
```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

## Usage

### Basic Usage

Scrape events from the browse page:
```bash
python main.py
```

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --period TEXT        Time period filter: today, tomorrow, this-weekend, anytime (default: anytime)
  --multi-period       Scrape multiple time periods for more results
  -o, --output PATH    Output CSV file path (default: output/ticketswap_events.csv)
  --json               Also export to JSON format
  -v, --verbose        Enable verbose output
  --api-key TEXT       ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)
```

### Examples

Scrape with verbose output:
```bash
python main.py --verbose
```

Scrape events happening today:
```bash
python main.py --period today
```

Scrape multiple periods for more events:
```bash
python main.py --multi-period --verbose
```

Export to both CSV and JSON:
```bash
python main.py --json -o output/events.csv
```

## Output Format

### CSV Fields

| Field | Description | Example |
|-------|-------------|---------|
| event_id | Unique event identifier | 22fc0509-b170-4e6c-b406-f6b46177e10c |
| title | Event title | AWAKENINGS NEW YEARS 2025 |
| venue | Venue name | SugarFactory |
| city | City name | Halfweg |
| date | Event date/time | Dec 30, 2025 - Jan 1, 2026 |
| ticket_count | Available tickets | 60, 99+ |
| url | Full event URL | https://www.ticketswap.com/event/... |

### Sample Output

```csv
event_id,title,venue,city,date,ticket_count,url
awakenings-new-year,AWAKENINGS NEW YEARS 2025,SugarFactory,Halfweg,"Dec 30, 2025 – Jan 1, 2026",60,https://www.ticketswap.com/awakenings-new-year
22fc0509-b170-4e6c-b406-f6b46177e10c,FCKNYE Festival 2025,Brussels Expo,Brussels,"Dec 30, 2025 – Jan 1, 2026",19,https://www.ticketswap.com/event/fcknye-festival-2025/22fc0509-b170-4e6c-b406-f6b46177e10c
```

## Project Structure

```
TicketSwapScraper/
├── config.py          # Configuration settings and CSS selectors
├── models.py          # Event and EventCollection data classes
├── utils.py           # Utility functions for parsing
├── scraper.py         # Main scraper class
├── main.py            # CLI entry point
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore patterns
├── output/            # Output directory for scraped data
│   └── .gitkeep
└── README.md          # This file
```

## Pagination Note

TicketSwap uses JavaScript-based "Show more" pagination. Each page load shows approximately 12 events. To get more events, this scraper:

1. Uses the `--multi-period` option to scrape different time periods (today, tomorrow, this-weekend, anytime)
2. Automatically deduplicates events across periods

For comprehensive event collection, use:
```bash
python main.py --multi-period --verbose
```

## License

MIT License

## Disclaimer

This scraper is for educational purposes only. Please respect TicketSwap's terms of service and rate limits when using this tool. Always ensure your scraping activities comply with applicable laws and website policies.
