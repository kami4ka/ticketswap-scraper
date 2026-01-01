"""Utility functions for TicketSwap scraper."""
import re
from typing import Optional, Tuple
from urllib.parse import urljoin


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.

    Args:
        text: Raw text to clean

    Returns:
        Cleaned text with normalized whitespace
    """
    if not text:
        return ""
    # Remove extra whitespace and normalize
    text = " ".join(text.split())
    return text.strip()


def extract_event_id(url: str) -> str:
    """
    Extract event ID from TicketSwap event URL.

    URL formats:
    - /event/event-name/uuid
    - /concert-tickets/artist-venue-date-ID
    - /event-slug (short URLs)

    Args:
        url: Event URL

    Returns:
        Event ID as string
    """
    if not url:
        return ""

    # Try UUID format: /event/name/uuid
    uuid_match = re.search(r"/event/[^/]+/([a-f0-9-]{36})", url)
    if uuid_match:
        return uuid_match.group(1)

    # Try concert ticket format: /concert-tickets/...-ID
    concert_match = re.search(r"/concert-tickets/[^/]+-([A-Za-z0-9]+)$", url)
    if concert_match:
        return concert_match.group(1)

    # Try short URL format or custom slug
    slug_match = re.search(r"ticketswap\.com/([^/]+)$", url)
    if slug_match:
        return slug_match.group(1)

    # Fallback: use last path segment
    parts = url.rstrip("/").split("/")
    return parts[-1] if parts else ""


def make_absolute_url(path: str, base_url: str) -> str:
    """
    Convert relative path to absolute URL.

    Args:
        path: Relative or absolute path
        base_url: Base URL to join with

    Returns:
        Absolute URL
    """
    if not path:
        return ""
    if path.startswith(("http://", "https://")):
        return path
    return urljoin(base_url, path)


def parse_venue_city(venue_text: str) -> Tuple[str, str]:
    """
    Parse venue string into venue name and city.

    TicketSwap format: "Venue Name, City"
    Example: "Ziggo Dome, Amsterdam"

    Args:
        venue_text: Full venue string

    Returns:
        Tuple of (venue, city)
    """
    if not venue_text:
        return "", ""

    parts = [p.strip() for p in venue_text.split(",", 1)]

    venue = parts[0] if len(parts) > 0 else ""
    city = parts[1] if len(parts) > 1 else ""

    return venue, city


def extract_ticket_count(card_text: str) -> str:
    """
    Extract ticket count from event card text.

    Args:
        card_text: Full text content of event card

    Returns:
        Ticket count string (e.g., "60", "99+", "")
    """
    if not card_text:
        return ""

    # Look for patterns like "60" or "99+"
    match = re.search(r"\b(\d+\+?)\b", card_text)
    if match:
        count = match.group(1)
        # Filter out years and other large numbers
        if count.isdigit() and int(count) > 2020:
            return ""
        return count

    return ""


def build_browse_url(base_url: str, location: str = "anywhere", period: str = None) -> str:
    """
    Build URL for browse page with filters.

    Args:
        base_url: Base TicketSwap URL
        location: Location filter (default: "anywhere" for global results)
        period: Time period filter (today, tomorrow, this-weekend)

    Returns:
        Full browse page URL
    """
    url = f"{base_url}/browse"
    params = []

    # Always include location to avoid geo-based filtering
    params.append(f"location={location}")

    if period:
        params.append(f"period={period}")

    url += "?" + "&".join(params)

    return url
