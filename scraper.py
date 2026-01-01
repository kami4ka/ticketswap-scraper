"""TicketSwap event scraper using ScrapingAnt API."""
import re
import time
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from config import Config
from models import Event, EventCollection
from utils import (
    clean_text,
    extract_event_id,
    make_absolute_url,
    parse_venue_city,
    build_browse_url,
)


class TicketSwapScraper:
    """Scraper for TicketSwap event listings."""

    def __init__(self, api_key: Optional[str] = None, verbose: bool = False):
        """
        Initialize the scraper.

        Args:
            api_key: ScrapingAnt API key (uses env var if not provided)
            verbose: Enable verbose output
        """
        self.api_key = api_key or Config.SCRAPINGANT_API_KEY
        self.verbose = verbose
        self.base_url = Config.BASE_URL

        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key is required. "
                "Set SCRAPINGANT_API_KEY environment variable or pass api_key parameter."
            )

    def _log(self, message: str) -> None:
        """Print message if verbose mode is enabled."""
        if self.verbose:
            print(message)

    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch page content using ScrapingAnt API.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if failed
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": str(Config.BROWSER_RENDERING).lower(),
        }

        self._log(f"Fetching: {url}")

        try:
            response = requests.get(
                Config.SCRAPINGANT_API_URL,
                params=params,
                timeout=120,
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self._log(f"Error fetching {url}: {e}")
            return None

    def _parse_event(self, card: BeautifulSoup) -> Optional[Event]:
        """
        Parse a single event from an event card element.

        Args:
            card: BeautifulSoup element for event card

        Returns:
            Event object or None if parsing failed
        """
        try:
            # Find parent link
            link = card.find_parent("a")
            if not link:
                # Card might be the link itself
                link = card if card.name == "a" else card.find("a")

            if not link:
                return None

            href = link.get("href", "")
            event_url = make_absolute_url(href, self.base_url)
            event_id = extract_event_id(event_url)

            # Get title from h4
            h4 = card.find("h4")
            title = clean_text(h4.get_text()) if h4 else ""

            # Get venue from h5
            h5 = card.find("h5")
            venue_text = clean_text(h5.get_text()) if h5 else ""
            venue, city = parse_venue_city(venue_text)

            # Get date - look for date container or calendar-related text
            date = ""
            date_container = card.find(class_=lambda x: x and "eventDate" in x)
            if date_container:
                date = clean_text(date_container.get_text())
            else:
                # Try to find date near calendar icon
                calendar_icon = card.find("svg", {"aria-label": "CalendarAlt"})
                if calendar_icon:
                    parent = calendar_icon.find_parent("div")
                    if parent:
                        # Get sibling or next element with date text
                        date_elem = parent.find_next_sibling("div") or parent.find_next("div")
                        if date_elem:
                            date = clean_text(date_elem.get_text())

            # Get ticket count - look for patterns in card text
            ticket_count = ""
            card_text = card.get_text()
            # Look for ticket count patterns: standalone numbers or "99+"
            ticket_matches = re.findall(r'\b(\d{1,3}\+?)\b', card_text)
            for match in ticket_matches:
                # Filter out years (2024, 2025, 2026) and single digits that might be dates
                if match.isdigit():
                    num = int(match)
                    if 1 <= num <= 999 and num < 2000:
                        ticket_count = match
                        break
                elif match == "99+":
                    ticket_count = match
                    break

            if not title or not event_id:
                return None

            return Event(
                event_id=event_id,
                title=title,
                venue=venue,
                city=city,
                date=date,
                ticket_count=ticket_count,
                url=event_url,
            )

        except Exception as e:
            self._log(f"Error parsing event: {e}")
            return None

    def _parse_events_from_html(self, html: str) -> List[Event]:
        """
        Parse all events from HTML content.

        Args:
            html: HTML content

        Returns:
            List of Event objects
        """
        soup = BeautifulSoup(html, "lxml")
        events = []

        # Find all event cards - they have class containing "styles_card__"
        cards = soup.find_all(class_=lambda x: x and "styles_card__" in x)
        self._log(f"Found {len(cards)} event cards")

        for card in cards:
            event = self._parse_event(card)
            if event:
                events.append(event)

        return events

    def scrape_browse_page(
        self,
        location: str = None,
        period: str = None,
    ) -> EventCollection:
        """
        Scrape events from the browse page.

        Args:
            location: Location filter (optional)
            period: Time period filter (today, tomorrow, this-weekend)

        Returns:
            EventCollection with scraped events
        """
        url = build_browse_url(self.base_url, location, period)
        html = self._fetch_page(url)

        if not html:
            return EventCollection()

        events = self._parse_events_from_html(html)
        collection = EventCollection()
        collection.add_events(events)

        self._log(f"Extracted {len(collection)} events from browse page")
        return collection

    def scrape_multiple_periods(
        self,
        periods: List[str] = None,
    ) -> EventCollection:
        """
        Scrape events from multiple time periods.

        Since TicketSwap uses JavaScript "Show more" pagination,
        this method fetches different time periods to get more events.

        Args:
            periods: List of period filters (today, tomorrow, this-weekend)

        Returns:
            EventCollection with all scraped events
        """
        if periods is None:
            periods = ["today", "tomorrow", "this-weekend"]

        collection = EventCollection()

        for period in periods:
            self._log(f"Scraping period: {period}")
            url = build_browse_url(self.base_url, period=period)
            html = self._fetch_page(url)

            if html:
                events = self._parse_events_from_html(html)
                added = collection.add_events(events)
                self._log(f"Period '{period}': Found {len(events)} events, added {added} new")

            time.sleep(Config.REQUEST_DELAY)

        # Also scrape the main browse page (anytime)
        self._log("Scraping main browse page (anytime)")
        html = self._fetch_page(Config.BROWSE_URL)
        if html:
            events = self._parse_events_from_html(html)
            added = collection.add_events(events)
            self._log(f"Main page: Found {len(events)} events, added {added} new")

        self._log(f"Total events collected: {len(collection)}")
        return collection

    def scrape_event_page(self, event_url: str) -> Optional[Event]:
        """
        Scrape details from a single event page.

        Args:
            event_url: URL to the event page

        Returns:
            Event object or None if failed
        """
        url = make_absolute_url(event_url, self.base_url)
        html = self._fetch_page(url)

        if not html:
            return None

        soup = BeautifulSoup(html, "lxml")

        try:
            event_id = extract_event_id(url)

            # Get title from page heading
            h1 = soup.find("h1")
            title = clean_text(h1.get_text()) if h1 else ""

            # Try to find venue/location info
            venue = ""
            city = ""

            return Event(
                event_id=event_id,
                title=title,
                venue=venue,
                city=city,
                date="",
                ticket_count="",
                url=url,
            )

        except Exception as e:
            self._log(f"Error parsing event page: {e}")
            return None
