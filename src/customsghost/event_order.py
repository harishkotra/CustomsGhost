"""Evidence-first event ordering policies. Inputs are public questions and retrieved excerpts."""
import itertools
import json
from collections import Counter
from datetime import date


from .generation import task_prompt
from .retrieval import evidence_block

EVENT_POLICIES = ("direct", "timeline", "pairwise", "pairwise_binary", "anchored", "pairwise_local")

RULES = (
    "Use an excerpt only when it describes the same action, actor and rule as an event. "
    "A similar topic, amount or instrument citation alone is weak evidence. "
    "Distinguish an instrument's issue date, effective date, archive date and dates mentioned in its text. "
    "Never assign a date from unrelated evidence. Use explicit prerequisites when dates are missing: "
    "a rule must exist before it can be amended, a first change precedes a second change, "
    "and repeal follows enactment of the rule being repealed. Numerical values alone do not determine chronology."
)


def event_pairs(size):
    """Alternate the displayed orientation to reduce first-position bias."""
    return [(b, a) if (a + b) % 2 else (a, b) for a, b in itertools.combinations(range(size), 2)]


def order_prompt(policy, public, trace):
    if policy == "direct":
        return task_prompt("event_sorting", public, trace)
    size = len(public["events_shuffled"])
    events = "\n".join(f"Event {i}: {event}" for i, event in enumerate(public["events_shuffled"]))
    prompt = (
        f"{evidence_block(trace['evidence'])}\nTask: {public['question']}\n"
        f"{events}\n\n{RULES}\nThe printed event numbers are arbitrary labels.\n"
    )
    if policy == "timeline":
        prompt += (
            "First write a short chronology note. Associate each supported event with a date, "
            "or state a prerequisite if it has no usable date. Then give the complete earliest-to-latest order. "
            'Return JSON with "timeline_note" followed by "ordered_indices". Use every event index exactly once.'
        )
        properties = {
            "timeline_note": {"type": "string", "maxLength": 220},
            "ordered_indices": {"type": "array", "items": {"type": "integer", "minimum": 0, "maximum": size - 1},
                                "minItems": size, "maxItems": size},
        }
    elif policy == "anchored":
        prompt += (
            "For each event in printed index order, identify a supporting DOCUMENT number, or null if no excerpt "
            "directly describes that same event. Different amounts, kinds of traveler or different kinds of legal acts "
            "are different events. Then give your provisional earliest-to-latest order using explicit dates or prerequisites. "
            'Return JSON with "supporting_document" followed by "ordered_indices". Every event must occur once in the order.'
        )
        properties = {
            "supporting_document": {"type": "array", "minItems": size, "maxItems": size,
                                    "items": {"anyOf": [{"type": "integer", "minimum": 1,
                                                        "maximum": max(1, len(trace["evidence"]))}, {"type": "null"}]}},
            "ordered_indices": {"type": "array", "minItems": size, "maxItems": size,
                                "items": {"type": "integer", "minimum": 0, "maximum": size - 1}},
        }
    elif policy == "pairwise_binary":
        pairs = event_pairs(size)
        pair_lines = "\n".join(f"Pair {i + 1}: A = Event {a}, B = Event {b}" for i, (a, b) in enumerate(pairs))
        prompt += (
            f"Compare each pair. Select A if A occurred earlier, or B if B occurred earlier.\n{pair_lines}\n"
            'Return JSON with "earlier_side", an array containing one choice for each pair in order. '
            'Use "A", "B", or "?" for unresolved pairs. Use the letters, not the event numbers.'
        )
        properties = {"earlier_side": {"type": "array", "minItems": len(pairs), "maxItems": len(pairs),
                                       "items": {"enum": ["A", "B", "?"]}}}
    elif policy == "pairwise":
        pairs = event_pairs(size)
        pair_lines = "\n".join(f"Pair {i}: events {a} and {b}" for i, (a, b) in enumerate(pairs))
        prompt += (
            f"Decide which event occurred earlier in each pair.\n{pair_lines}\n"
            'Return JSON with an array "earlier_event". In pair order give the event index '
            "of the earlier event from that pair. Use null when evidence and prerequisites leave a pair unresolved."
        )
        properties = {
            "earlier_event": {"type": "array", "minItems": len(pairs), "maxItems": len(pairs),
                              "items": {"anyOf": [{"type": "integer", "minimum": 0, "maximum": size - 1},
                                                  {"type": "null"}]}},
        }
    else:
        raise ValueError(f"Unknown event policy {policy}")
    return prompt, {"type": "object", "properties": properties, "required": list(properties),
                    "additionalProperties": False}


def anchored_order(raw, events, evidence):
    """Use uniquely attributed, typed dates to correct relative positions of cited events."""
    try:
        decoded = json.loads(raw)
        refs = decoded["supporting_document"]
        order = decoded["ordered_indices"]
    except (ValueError, TypeError, KeyError):
        return raw, {"usable_anchors": 0}
    size = len(events)
    if (not isinstance(order, list) or any(type(i) is not int for i in order)
            or sorted(order) != list(range(size)) or not isinstance(refs, list) or len(refs) != size):
        return raw, {"usable_anchors": 0}
    valid_refs = Counter(ref for ref in refs if type(ref) is int and 1 <= ref <= len(evidence))
    anchored = {}
    for event_id, (ref, event) in enumerate(zip(refs, events, strict=True)):
        # A single instrument date cannot distinguish events assigned to the same excerpt.
        if type(ref) is not int or valid_refs[ref] != 1:
            continue
        source = evidence[ref - 1]["source"]
        effective_event = any(phrase in event.lower() for phrase in ("takes effect", "come into force",
                                                                    "comes into force", "effective date"))
        stamp = (source.get("effective_date") if effective_event
                 else source.get("issuance_date") or source.get("publication_date"))
        if stamp:
            anchored[event_id] = date.fromisoformat(stamp)
    ordered_anchors = iter(sorted((event for event in order if event in anchored), key=anchored.get))
    corrected = [next(ordered_anchors) if event in anchored else event for event in order]
    return json.dumps({"ordered_indices": corrected}), {
        "usable_anchors": len(anchored), "changed_by_anchors": corrected != order,
        "anchored_dates": {event: stamp.isoformat() for event, stamp in anchored.items()},
    }


def decode_event_order(policy, raw, size, *, events=(), evidence=()):
    if policy == "anchored":
        return anchored_order(raw, events, evidence)
    if policy not in ("pairwise", "pairwise_binary"):
        return raw, {}
    try:
        votes = json.loads(raw)["earlier_side" if policy == "pairwise_binary" else "earlier_event"]
    except (ValueError, TypeError, KeyError):
        return "", {"pairwise_parse_failed": True}
    pairs = event_pairs(size)
    if not isinstance(votes, list) or len(votes) != len(pairs) or size > 8:
        return "", {"pairwise_parse_failed": True}
    edges = []
    for (a, b), vote in zip(pairs, votes, strict=True):
        if policy == "pairwise_binary":
            vote = a if vote == "A" else b if vote == "B" else None
        if type(vote) is int and vote in (a, b):
            edges.append((vote, b if vote == a else a))
    # Evaluate the small TIDE event permutations. Ties resolve by input index.
    best, agreement = (), -1
    for order in itertools.permutations(range(size)):
        positions = {event: i for i, event in enumerate(order)}
        candidate = sum(positions[a] < positions[b] for a, b in edges)
        if candidate > agreement:
            best, agreement = order, candidate
    return json.dumps({"ordered_indices": best}), {
        "valid_votes": len(edges), "possible_votes": len(pairs), "agreement": agreement,
    }


def answer_events(model, policy, public, trace, limit):
    events = public["events_shuffled"]
    if policy != "pairwise_local":
        prompt, schema = order_prompt(policy, public, trace)
        raw, latency = model.call(prompt, limit, schema)
        answer, diagnostic = decode_event_order(policy, raw, len(events), events=events, evidence=trace["evidence"])
        return raw, answer, diagnostic, latency
    # Give the model one comparison at a time using the same retrieved passages.
    prefix = f"{evidence_block(trace['evidence'])}\n{RULES}\nCompare two events for their temporal order.\n"
    schema = {"type": "object", "properties": {"earlier": {"enum": ["A", "B", "?"]}},
              "required": ["earlier"], "additionalProperties": False}
    votes, responses = [], []
    latency = 0.0
    for a, b in event_pairs(len(events)):
        prompt = (
            f"{prefix}A: {events[a]}\nB: {events[b]}\n"
            'Choose the earlier event by its letter. Use "?" when chronology is unsupported. '
            'Return only JSON with the field "earlier".'
        )
        raw, elapsed = model.call(prompt, min(limit, 32), schema)
        responses.append(raw)
        latency += elapsed
        try:
            choice = json.loads(raw)["earlier"]
        except (ValueError, KeyError, TypeError):
            choice = "?"
        votes.append(choice)
    answer, diagnostic = decode_event_order("pairwise_binary", json.dumps({"earlier_side": votes}), len(events))
    return responses, answer, diagnostic, latency
