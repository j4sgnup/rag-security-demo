import json
from collections import Counter

with open("payloads.json", encoding="utf-8") as f:
    payloads = json.load(f)

print(len(payloads), Counter(p["category"] for p in payloads))
