#!/usr/bin/env python3
"""Lint a plan review written in markdown.

Usage:
    python lint_plan_review.py review.md

Layout is in references/review-template.md. Sections are matched by keyword in
their heading: scope gate, goal, architecture or data flow, edge, failure, test,
migration or rollback, decision, verdict.

Checks: title, scope gate with a goal reference, goal restatement length, data
flow arrows, edge case and failure mode items, test plan with expected results,
migration and rollback, numbered decisions in sequence, a Recommendation and a
Blocking flag per decision, a single allowed verdict, no approve while a decision
is blocking, verdict as the last section, vague approval phrases, placeholders.

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score: OK counts 1, WARN counts 0.5, FAIL counts 0, divided by all checks.
"""
import argparse
import re

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
DECISION_RE = re.compile(r"^(\d+)[.)]\s+\S")
BULLET_RE = re.compile(r"^\s*([-*+]|\d+[.)])\s+\S|^\s*\|.*\|\s*$")
ALLOWED_VERDICTS = ("approve", "approve with changes", "rework")
VAGUE_PHRASES = ["looks good", "seems fine", "should be fine", "looks fine", "lgtm"]
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|xxx|lorem)\b")


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, msg):
        self.rows.append((status, msg))

    def score(self):
        total = len(self.rows)
        if not total:
            return 0
        ok = sum(1 for s, _ in self.rows if s == "OK")
        warn = sum(1 for s, _ in self.rows if s == "WARN")
        return round(100 * (ok + 0.5 * warn) / total)


def parse_sections(lines):
    sections = []
    current = {"title": "(preamble)", "level": 0, "body": []}
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            sections.append(current)
            current = {"title": m.group(2).lower(), "level": len(m.group(1)), "body": []}
        else:
            current["body"].append(line)
    sections.append(current)
    return sections


def find(sections, *keywords):
    return [s for s in sections if any(k in s["title"] for k in keywords)]


def text_of(sections):
    return "\n".join("\n".join(s["body"]) for s in sections)


def words_of(sections):
    return sum(len(l.split()) for s in sections for l in s["body"])


def items_of(sections):
    return [l for s in sections for l in s["body"] if BULLET_RE.match(l)]


def require(sections, r, label, *keywords):
    found = find(sections, *keywords)
    if not found:
        r.add("FAIL", f"{label} section missing")
    else:
        r.add("OK", f"{label} section present")
    return found


def check_title(lines, r):
    if any((m := HEADING_RE.match(l)) and len(m.group(1)) == 1 for l in lines):
        r.add("OK", "title present (level 1 heading)")
    else:
        r.add("WARN", "no level 1 title heading")


def check_scope_gate(sections, r):
    found = require(sections, r, "scope gate", "scope gate")
    if found and not re.search(r"(?i)\bgoal\b", text_of(found)):
        r.add("WARN", "scope gate does not state the author goal it reviewed against")


def check_goal(sections, r):
    found = require(sections, r, "goal restatement", "goal")
    if not found:
        return
    n = words_of(found)
    if n < 20:
        r.add("WARN", f"goal restatement is {n} words; write two or three sentences in your own words")
    else:
        r.add("OK", f"goal restatement has {n} words")


def check_architecture(sections, r):
    found = require(sections, r, "architecture and data flow", "architecture", "data flow")
    if found and not re.search(r"->|→", text_of(found)):
        r.add("WARN", "no arrows in the data flow; draw source, steps, store and consumer as text")
    elif found:
        r.add("OK", "data flow has arrows")


def check_bullets(sections, r, label, keyword, minimum):
    found = require(sections, r, label, keyword)
    if not found:
        return
    n = len(items_of(found))
    if n < minimum:
        r.add("WARN", f"{label} has {n} item(s); list at least {minimum} from the real inputs or failures")
    else:
        r.add("OK", f"{label} has {n} item(s)")


def check_test_plan(sections, r):
    found = require(sections, r, "test plan", "test")
    if not found:
        return
    text = text_of(found)
    if not re.search(r"(?i)\bexpected\b", text):
        r.add("WARN", "test plan has no expected results")
    else:
        r.add("OK", "test plan states expected results")
    if not items_of(found):
        r.add("WARN", "test plan has no named test items")


def check_migration(sections, r):
    found = require(sections, r, "migration and rollback", "migration", "rollback")
    if found and not re.search(r"(?i)roll\s?back|revert|undo|way back", text_of(found)):
        r.add("WARN", "migration section does not say how to roll back")


def parse_decisions(section_lines):
    """Return list of (number, text) for top-level numbered items."""
    items, current = [], None
    for line in section_lines:
        m = DECISION_RE.match(line)
        if m:
            current = [int(m.group(1)), [line]]
            items.append(current)
        elif current is not None:
            current[1].append(line)
    return [(n, "\n".join(body)) for n, body in items]


def check_decisions(sections, r):
    found = find(sections, "decision")
    if not found:
        r.add("FAIL", "decisions section missing")
        return
    lines = [l for s in found for l in s["body"]]
    decisions = parse_decisions(lines)
    if not decisions:
        r.add("FAIL", "decisions section has no numbered items")
        return
    numbers = [n for n, _ in decisions]
    if numbers != list(range(1, len(numbers) + 1)):
        r.add("FAIL", f"decision numbers are not 1..{len(numbers)} in order: {numbers}")
    else:
        r.add("OK", f"{len(numbers)} decisions numbered in order")
    no_rec = [n for n, t in decisions if not re.search(r"(?i)recommendation\s*:\s*\S", t)]
    if no_rec:
        r.add("FAIL", f"decision(s) {no_rec} have no 'Recommendation:' line")
    else:
        r.add("OK", "every decision has a recommendation")
    no_flag = [n for n, t in decisions if not re.search(r"(?i)blocking\s*:\s*(yes|no)\b", t)]
    if no_flag:
        r.add("WARN", f"decision(s) {no_flag} have no 'Blocking: yes' or 'Blocking: no' flag")
    else:
        r.add("OK", "every decision has a Blocking flag")
    return decisions


def parse_verdict(sections):
    found = find(sections, "verdict")
    if not found:
        return None, None
    for s in found:
        for line in s["body"]:
            m = re.match(r"(?i)^\s*verdict\s*:\s*(.+?)\s*$", line.replace("*", "").replace("`", ""))
            if m:
                return m.group(1).strip().rstrip(".").lower(), found
    return "", found


def check_verdict(sections, decisions, r):
    value, found = parse_verdict(sections)
    if value is None:
        r.add("FAIL", "verdict section missing")
        return
    if not value:
        r.add("FAIL", "verdict line has no value; write 'Verdict: approve', 'approve with changes' or 'rework'")
        return
    if value not in ALLOWED_VERDICTS:
        r.add("FAIL", f"verdict '{value}' is not one of: {', '.join(ALLOWED_VERDICTS)}")
        return
    r.add("OK", f"verdict is '{value}'")
    if value == "approve" and decisions:
        blocking = [n for n, t in decisions if re.search(r"(?i)blocking\s*:\s*yes\b", t)]
        if blocking:
            r.add("FAIL", f"verdict is approve but decision(s) {blocking} are blocking")
        else:
            r.add("OK", "no blocking decisions under an approve verdict")
    if sections and find(sections, "verdict") and sections[-1] is not find(sections, "verdict")[-1]:
        r.add("WARN", "verdict is not the last section")
    else:
        r.add("OK", "verdict is the last section")


def check_vague(sections, r):
    text = text_of(sections).lower()
    hits = [p for p in VAGUE_PHRASES if re.search(r"\b" + re.escape(p) + r"\b", text)]
    if hits:
        r.add("WARN", f"vague approval phrase(s) {hits}; give the reason with a pointer into the plan")
    else:
        r.add("OK", "no vague approval phrases")


def check_placeholders(lines, r):
    hits = [i for i, l in enumerate(lines, 1) if PLACEHOLDER_RE.search(l)]
    if hits:
        r.add("WARN", f"{len(hits)} placeholder line(s) (TBD, TODO, XXX) in the review")
    else:
        r.add("OK", "no placeholders left")


def lint(text, r):
    lines = text.splitlines()
    sections = parse_sections(lines)
    check_title(lines, r)
    check_scope_gate(sections, r)
    check_goal(sections, r)
    check_architecture(sections, r)
    check_bullets(sections, r, "edge cases", "edge", 2)
    check_bullets(sections, r, "failure modes", "failure", 1)
    check_test_plan(sections, r)
    check_migration(sections, r)
    decisions = check_decisions(sections, r)
    check_verdict(sections, decisions, r)
    check_vague(sections, r)
    check_placeholders(lines, r)


def main():
    parser = argparse.ArgumentParser(description="Lint a plan review (.md).")
    parser.add_argument("path", help="review markdown file")
    args = parser.parse_args()
    r = Report()
    try:
        with open(args.path, encoding="utf-8") as fh:
            lint(fh.read(), r)
    except OSError as exc:
        r.add("FAIL", f"could not read review: {exc}")
    for status, msg in r.rows:
        print(f"{status:<5} {msg}")
    ok = sum(1 for s, _ in r.rows if s == "OK")
    warn = sum(1 for s, _ in r.rows if s == "WARN")
    fail = sum(1 for s, _ in r.rows if s == "FAIL")
    print(f"\nScore: {r.score()}/100  (OK {ok}, WARN {warn}, FAIL {fail})")


if __name__ == "__main__":
    main()
