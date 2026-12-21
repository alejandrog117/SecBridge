import json
import re


def match_source(source, expected_source):
    """Check whether an event matches the configured source."""

    if expected_source is None:
        return True

    return source == expected_source


def match_event_type(event, expected_type):
    """Check whether an event matches the configured log type."""

    if expected_type is None:
        return True

    return event.get("event_type") == expected_type


def match_regex(event, pattern):
    """Check whether an event matches a regular expression."""

    if pattern is None:
        return True

    event_text = json.dumps(event, ensure_ascii=False)

    return re.search(pattern, event_text) is not None


def matches_filters(source, event, filters):
    """Check whether an event matches all configured filters."""

    return (
        match_source(source, filters.get("source"))
        and match_event_type(event, filters.get("event_type"))
        and match_regex(event, filters.get("regex"))
    )
