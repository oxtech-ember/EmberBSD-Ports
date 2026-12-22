# Origin: EmberBSD (AI-assisted).
"""Run in a new Python process with the installed GLib bindings."""

import gc

from gi.repository import GLib


def check(regex, method, alias):
    args = (-1, 0, 0) if method.endswith("_full") else (0,)
    ok, match = getattr(regex, method)("ember-42", *args)
    assert ok
    if alias:
        match = getattr(match, alias)()
    gc.collect()
    assert match.get_string() == "ember-42", (method, alias)
    if not method.startswith("match_all"):
        assert match.fetch_named("name") == "ember"
        assert match.fetch(2) == "42"


regex = GLib.Regex.new(r"^(?<name>[A-Za-z]+)-(\d+)$", 0, 0)
ok, first = regex.match("ember-42", 0)
assert ok and first.fetch_named("name") == "ember"
assert first.get_string() == "ember-42"
for method in ("match", "match_all", "match_full", "match_all_full"):
    if hasattr(regex, method):
        for alias in (None, "copy", "ref"):
            check(regex, method, alias)

ok, first = regex.match("not a match", 0)
assert not ok and first.get_string() == "not a match"
print("RESULT-MATCH-PASS")
