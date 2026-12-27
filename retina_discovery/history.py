"""Append-only research decisions, separate from Matrix's private custody ledger."""

from pathlib import Path
import re

from retina_matrix.scientist.ledger import write_once
from retina_matrix.validation import check, digest, encode, exact, parse, text

FINAL = {"REFUTED", "INDETERMINATE", "SUPPORTED_IN_COMPARISON", "BLOCKED"}


CLOSED = FINAL | {"REPORTED"}
NEXT = {"PROPOSED": {"FROZEN", "EXPLORATORY", "BLOCKED"},
        "FROZEN": FINAL, "EXPLORATORY": {"REPORTED", "BLOCKED"}}


def _validate(events):
    """Validate the whole chain, including studies with abandoned predictions."""
    latest, used, reserved = {}, set(), set()
    previous = None
    for event in events:
        exact(event, "previous id status question revision note inputs targets artifact")
        name, status = event["id"], event["status"]
        check(event["previous"] == previous, "History chain mismatch")
        check(text(name) and re.fullmatch(r"D[0-9]{2,}", name) and
              text(event["question"]) and text(event["note"]), "Missing study metadata")
        check(text(event["artifact"]) and re.fullmatch("[0-9a-f]{64}", event["artifact"]),
              "Missing artifact digest")
        prior = latest.get(name)
        if prior is None:
            check(status == "PROPOSED", "Register the question first")
            rev = event["revision"]
            check(rev is None or (rev in latest and latest[rev]["status"] in CLOSED),
                  "Revision needs a closed predecessor")
            check(not event["inputs"] and not event["targets"], "Record sources at freeze")
        else:
            check(all(event[k] == prior[k] for k in ("revision", "question")),
                  "Revision requires a new study")
            check(status in NEXT.get(prior["status"], ()), "Invalid transition")
        if status in ("FROZEN", "EXPLORATORY"):
            partitions = [event["inputs"]]
            if status == "FROZEN":
                partitions.append(event["targets"])
            else:
                check(event["targets"] == [], "Exploration cannot reserve a target")
            for ids in partitions:
                check(isinstance(ids, list) and ids
                      and all(text(k) and re.fullmatch(r"GSE[1-9][0-9]*", k) for k in ids)
                      and len(set(ids)) == len(ids), "Expected unique canonical GEO series IDs")
            check(reserved.isdisjoint(event["inputs"]), "Input reserved by an open study")
            check(set(event["targets"]).isdisjoint(used | set(event["inputs"])),
                  "Target already exposed")
            used.update(event["inputs"] + event["targets"])
            reserved.update(event["targets"])
        else:
            check(event["inputs"] == event["targets"] == [], "Unexpected partition change")
            # A closed holdout can inform future training, never another unseen test.
            if prior and prior["status"] == "FROZEN":
                reserved.difference_update(prior["targets"])
        previous = digest(event)
        latest[name] = event
    return events


def read_history(folder, *, expected_head=None):
    """Optionally verify the last event against a separately retained digest."""
    files = sorted(Path(folder).glob("*.json"))
    check(all(p.name == f"{i:06d}.json" and not p.is_symlink()
              for i, p in enumerate(files, 1)), "Missing or invalid event")
    events = _validate([parse(p.read_bytes()) for p in files])
    if expected_head is not None:
        check(events and digest(events[-1]) == expected_head, "History head mismatch")
    return events


def append(folder, record):
    """Append one validated event. A simultaneous different write fails closed."""
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=True)
    events = read_history(path)
    event = dict(record, previous=digest(events[-1]) if events else None)
    _validate(events + [event])
    write_once(path / f"{len(events)+1:06d}.json", encode(event) + b"\n")
    return digest(event)
