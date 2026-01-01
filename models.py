"""Data models for TicketSwap scraper."""
import csv
import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class Event:
    """Represents a TicketSwap event."""

    event_id: str
    title: str
    venue: str
    city: str
    date: str
    ticket_count: str
    url: str

    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return asdict(self)


@dataclass
class EventCollection:
    """Collection of events with utility methods."""

    events: List[Event] = field(default_factory=list)
    _seen_ids: set = field(default_factory=set, repr=False)

    def add_event(self, event: Event) -> bool:
        """
        Add an event to the collection if not already present.

        Args:
            event: Event to add

        Returns:
            True if event was added, False if duplicate
        """
        if event.event_id in self._seen_ids:
            return False
        self._seen_ids.add(event.event_id)
        self.events.append(event)
        return True

    def add_events(self, events: List[Event]) -> int:
        """
        Add multiple events to the collection.

        Args:
            events: List of events to add

        Returns:
            Number of events actually added (excluding duplicates)
        """
        added = 0
        for event in events:
            if self.add_event(event):
                added += 1
        return added

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self):
        return iter(self.events)

    def to_csv(self, filepath: str) -> None:
        """
        Export events to CSV file.

        Args:
            filepath: Path to output CSV file
        """
        if not self.events:
            return

        fieldnames = [
            "event_id",
            "title",
            "venue",
            "city",
            "date",
            "ticket_count",
            "url",
        ]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for event in self.events:
                writer.writerow(event.to_dict())

    def to_json(self, filepath: str) -> None:
        """
        Export events to JSON file.

        Args:
            filepath: Path to output JSON file
        """
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([e.to_dict() for e in self.events], f, indent=2, ensure_ascii=False)

    def get_by_city(self, city: str) -> List[Event]:
        """Get events filtered by city."""
        return [e for e in self.events if city.lower() in e.city.lower()]

    def get_with_tickets(self) -> List[Event]:
        """Get events that have tickets available."""
        return [e for e in self.events if e.ticket_count and e.ticket_count != "0"]
