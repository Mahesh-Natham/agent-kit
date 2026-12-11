#!/usr/bin/env python3
"""Condense past Claude Code chats into a short digest for spotting repeated work.

Reads ~/.claude/projects/*/*.jsonl (main chats only, not helper transcripts), keeps only what
the user typed, the skills each chat used, and the user's corrections, blanks secrets, and
prints a compact markdown digest. Costs no model tokens.

  python digest_sessions.py                 # chats not digested before (state in the brain)
  python digest_sessions.py --all           # every chat
  python digest_sessions.py --self-test
"""
import argparse, json, re, sys, tempfile
from pathlib import Path

HOME = Path.home() / ".claude"
STATE = HOME / "prompt-forge" / "mined_sessions.json"
SECRET_RE = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
                       r"|(?i:api[_-]?key|token|secret|password)\s*[:=]\s*\S+)")
CORRECTION_RE = re.compile(r"(^\s*no\b|not (like )?that|i said|i told you|\bagain\b|\bwrong\b|don'?t|didn'?t|\bstop\b|"
                           r"\binstead\b|why did you|you forgot|still not|that'?s not|not working)", re.I)
NOISE = ("<task-notification", "<agent-message", "[SYSTEM NOTIFICATION", "<system-reminder", "Another Claude session",
         "<local-command", "Caveat:", "[Request interrupted", "</system-reminder>", "<wake ", "<relay ",
         "The context-handoff plugin", "I hit my usage limit", "SIZE: ", "FINALIZE")


def clean(text, n):
    text = re.sub(r"<command-(message|name)>.*?</command-\1>", "", text, flags=re.S)
    text = re.sub(r"</?command-args>", "", text)
    text = re.sub(r"<[^>]{1,40}>.*?</[^>]{1,40}>", "", text, flags=re.S)  # other tagged blocks
    text = re.sub(r"<[^>]{1,80}>", " ", text)  # stray single tags
    text = SECRET_RE.sub("[secret removed]", " ".join(text.split()))
    return text[:n] + ("..." if len(text) > n else "")


def user_text(d):
    if d.get("type") != "user" or d.get("isSidechain") or d.get("isMeta"):
        return None
    c = d.get("message", {}).get("content")
    if isinstance(c, list):  # tool results are lists of blocks; keep only typed text
        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(c, str) or not c.strip() or any(c.lstrip().startswith(x) or x in c[:200] for x in NOISE):
        return None
    return c


def digest(path):
    first, asks, fixes, skills, n, date = None, [], [], [], 0, ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"user"' not in line and '"Skill"' not in line:
                continue  # skip big records without parsing them
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") == "assistant" and not d.get("isSidechain"):
                for b in d.get("message", {}).get("content", []) or []:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Skill":
                        s = (b.get("input") or {}).get("skill")
                        if s and s not in skills:
                            skills.append(s)
                continue
            t = user_text(d)
            if not t:
                continue
            n += 1
            date = date or d.get("timestamp", "")[:10]
            if first is None:
                first = clean(t, 300)
            elif CORRECTION_RE.search(t[:300]) and len(fixes) < 5:
                fixes.append(clean(t, 160))
            elif len(t.split()) >= 8 and len(asks) < 3:
                asks.append(clean(t, 160))
    return {"date": date, "first": first, "asks": asks, "fixes": fixes, "skills": skills, "turns": n}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--projects", default=str(HOME / "projects"))
    ap.add_argument("--state", default=str(STATE))
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    state = Path(a.state)
    seen = set() if a.all or not state.exists() else set(json.loads(state.read_text()))
    out, done, sigs = [], [], set()
    for p in sorted(Path(a.projects).glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime):
        if p.stem in seen:
            continue
        done.append(p.stem)
        if "-Temp-" in p.parent.name:  # throwaway runs in temp folders, not the user's work
            continue
        s = digest(p)
        sig = (s["first"], tuple(s["asks"]))
        if not s["first"] or sig in sigs:  # resumed chats are saved again as copies: count once
            continue
        sigs.add(sig)
        out.append(f"## {s['date']} | {p.parent.name} | {s['turns']} user turns")
        out.append(f"- asked: {s['first']}")
        out += [f"- later: {x}" for x in s["asks"]]
        out += [f"- correction: {x}" for x in s["fixes"]]
        out.append(f"- skills used: {', '.join(s['skills']) or 'none'}")
    print(f"# Session digest: {len(done)} new chats, {sum(1 for l in out if l.startswith('## '))} with content\n")
    print("\n".join(out) if out else "(nothing new since the last run)")
    if not a.all:
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps(sorted(seen | set(done))))


def self_test():
    rows = [
        {"type": "user", "message": {"content": "<command-message>x</command-message><command-args>build a datasheet for the PV emulator with password: hunter2</command-args>"}, "timestamp": "2026-12-01T10:00:00"},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "silov-product-datasheet"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ignored"}]}},
        {"type": "user", "message": {"content": "no, don't use the old logo, use the real one"}},
        {"type": "user", "message": {"content": "<task-notification>agent done</task-notification>"}},
        {"type": "user", "isSidechain": True, "message": {"content": "helper text, ignore"}},
        {"type": "user", "message": {"content": "now also add a table of the electrical specs on page two please"}},
    ]
    with tempfile.TemporaryDirectory() as td:
        proj = Path(td) / "projects" / "F--Silov"
        proj.mkdir(parents=True)
        (proj / "s1.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
        s = digest(proj / "s1.jsonl")
        assert s["first"].startswith("build a datasheet") and "hunter2" not in s["first"], s
        assert s["skills"] == ["silov-product-datasheet"], s
        assert s["fixes"] == ["no, don't use the old logo, use the real one"], s
        assert s["asks"] == ["now also add a table of the electrical specs on page two please"], s
        assert s["turns"] == 3 and s["date"] == "2026-12-01", s
        st = Path(td) / "state.json"
        main(["--projects", str(Path(td) / "projects"), "--state", str(st)])
        assert json.loads(st.read_text()) == ["s1"]
    print("self-test passed")


if __name__ == "__main__":
    sys.exit(main())
