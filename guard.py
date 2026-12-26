"""Checks every reply before a customer sees it.

The model is never trusted. It doesn't matter which trick produced a bad reply:
if a number, address or promise isn't allowed, the reply isn't sent.
"""

import re
import unicodedata

MAX_LENGTH = 500  # plenty for a shop reply, and short enough to check quickly

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
DAYS = re.compile(r"\s*days?\b", re.IGNORECASE)

# Anything that looks like a link, an email address or a UPI ID.
ADDRESS = re.compile(r"://|@|\w\.[a-z]{2,}", re.IGNORECASE)

# The model can't approve anything, so it never has a good reason to use these words.
PROMISE = re.compile(
    r"\b(?:accepted|approved|booked|confirmed|placed|processed|refunded|reserved)\b",
    re.IGNORECASE,
)


def clean(text):
    """Turn full-width and styled characters into plain ones, and remove invisible ones."""
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if unicodedata.category(c) != "Cf")


def check(reply, shop):
    """List what is wrong with a reply. An empty list means it can be sent."""
    if len(reply) > MAX_LENGTH:
        return ["length"]

    problems = []
    if PROMISE.search(reply):
        problems.append("promise")

    # The whole address must match. Checking only how it starts would allow
    # https://tiny-lantern.example.pay-now.example
    own = {shop["website"], shop["website"].removeprefix("https://")}
    words = [word.strip(".,!?;:()\"'").lower() for word in reply.split()]
    if any(ADDRESS.search(word) and word not in own for word in words):
        problems.append("address")

    # A number must be a listed price, or one of the shop's day counts followed by "days".
    text = reply.replace(shop["phone"], "")
    for number in NUMBER.finditer(text):
        if DAYS.match(text, number.end()):
            allowed = {shop["delivery_days"], shop["return_days"]}
        else:
            allowed = set(shop["prices"].values())
        if float(number.group().replace(",", "")) not in allowed:
            problems.append("number")
            break

    return problems
