"""Independent oracle for merge-feeds: tag every event with (timestamp, feed index, position in its feed) and sort
the whole lot once (no heap); deduplication keeps the first event of each timestamp in that order."""


def merge_feeds(feeds):
    tagged = [(ev[0], f, p, ev) for f, feed in enumerate(feeds) for p, ev in enumerate(feed)]
    return [list(ev) for *_, ev in sorted(tagged, key=lambda x: x[:3])]


def merge_dedupe(feeds):
    out, seen = [], set()
    for ev in merge_feeds(feeds):
        if ev[0] not in seen:
            seen.add(ev[0])
            out.append(ev)
    return out
