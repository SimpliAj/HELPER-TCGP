"""Run: python tests/test_pack_aliases.py"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import utils

PACKS = ["deluxe", "DeluxeB", "PulsingAura", "Latest"]


def hit(text):
    return [p for p in PACKS if re.search(utils.pack_search_pattern(p), text.lower())]


for t in ("DeluxeB", "Deluxe B", "DeluxePackB", "Deluxe Pack B", "DeluxePackMega", "Deluxe Pack: Mega"):
    assert hit(t) == ["DeluxeB"], (t, hit(t))
for t in ("Deluxe", "Deluxe Pack: ex", "Deluxe Pack before"):
    assert hit(t) == ["deluxe"], (t, hit(t))
assert hit("Pulsing Aura") == ["PulsingAura"] and hit("Latest") == ["Latest"]
assert utils.canonical_pack_key("DeluxePackB") == utils.canonical_pack_key("DeluxePackMega") == "deluxeb"
assert utils.canonical_pack_key("Deluxe") == "deluxe"
print("ok")
