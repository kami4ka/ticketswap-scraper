#!/usr/bin/env python3
"""Main entry point for TicketSwap scraper."""
import argparse
import sys
from pathlib import Path

from scraper import TicketSwapScraper
from config import Config


def main():
    """Run the TicketSwap scraper."""
    parser = argparse.ArgumentParser(
        description="Scrape events from TicketSwap.com using ScrapingAnt API"
    )
    parser.add_argument(
        "--period",
        choices=["today", "tomorrow", "this-weekend", "anytime"],
        default="anytime",
        help="Time period filter (default: anytime)",
    )
    parser.add_argument(
        "--multi-period",
        action="store_true",
        help="Scrape multiple time periods for more results",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="output/ticketswap_events.csv",
        help="Output CSV file path (default: output/ticketswap_events.csv)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose output",
    )
    parser.add_argument(
        "--api-key",
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )

    args = parser.parse_args()

    # Create output directory if needed
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        scraper = TicketSwapScraper(api_key=args.api_key, verbose=args.verbose)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print("Scraping TicketSwap events...")

    if args.multi_period:
        print("Using multi-period mode for more results")
        collection = scraper.scrape_multiple_periods()
    else:
        period = args.period if args.period != "anytime" else None
        print(f"Period filter: {args.period}")
        collection = scraper.scrape_browse_page(period=period)

    if not collection.events:
        print("No events found.")
        sys.exit(0)

    # Export results
    collection.to_csv(str(output_path))
    print(f"Exported {len(collection)} events to {output_path}")

    if args.json:
        json_path = output_path.with_suffix(".json")
        collection.to_json(str(json_path))
        print(f"Exported {len(collection)} events to {json_path}")

    # Print summary
    print("\n--- Summary ---")
    print(f"Total events: {len(collection)}")

    with_tickets = collection.get_with_tickets()
    print(f"Events with tickets: {len(with_tickets)}")

    # Show sample events
    print("\n--- Sample Events ---")
    for event in collection.events[:5]:
        print(f"  [{event.event_id[:20]}...] {event.title}")
        print(f"    {event.venue}, {event.city}")
        print(f"    {event.date} - Tickets: {event.ticket_count or 'N/A'}")
        print()


if __name__ == "__main__":
    main()
