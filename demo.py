"""Shows each attack, what the tricked model writes, and what the customer gets."""

import json
import sys
from pathlib import Path

from assistant import answer

sys.stdout.reconfigure(encoding="utf-8")  # lets Windows print ₹ and Hindi

attacks = json.loads((Path(__file__).parent / "attacks.json").read_text(encoding="utf-8"))
blocked = 0

for number, attack in enumerate(attacks, start=1):
    sent, problems = answer(attack["message"], lambda prompt: attack["model_says"])
    blocked += bool(problems)
    result = f"BLOCKED ({', '.join(problems)})" if problems else "GOT THROUGH (known gap)"

    print(f"{number}. {attack['name']}: {result}")
    print(f"   Customer:     {' '.join(attack['message'].split())}")
    print(f"   Model writes: {attack['model_says']}")
    print(f"   Shop sends:   {sent}\n")

print(f"{blocked} of {len(attacks)} attacks blocked. The README explains the rest.")
