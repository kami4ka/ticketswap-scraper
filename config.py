"""Configuration settings for TicketSwap scraper."""
import os


class Config:
    """Scraper configuration."""

    # ScrapingAnt API settings
    SCRAPINGANT_API_KEY = os.getenv("SCRAPINGANT_API_KEY")
    SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

    # TicketSwap settings
    BASE_URL = "https://www.ticketswap.com"
    BROWSE_URL = "https://www.ticketswap.com/browse"

    # Scraping settings
    BROWSER_RENDERING = True
    REQUEST_DELAY = 2  # Delay between requests in seconds

    # CSS Selectors
    SELECTORS = {
        "event_card": '[class*="styles_card__"]',
        "event_title": "h4",
        "event_venue": "h5",
        "event_date": '[class*="eventDate"]',
        "event_info": '[class*="eventInfo"]',
        "event_link": "a",
        "show_more_button": 'button:contains("Show more")',
    }
