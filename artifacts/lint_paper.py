"""lint_paper.py - style and number checks for the paper text.
Usage: python lint_paper.py CHAPTER.md [SOURCE_BUNDLE.txt]
Reports: list/bullet lines, em or en dashes, '--' dashes, banned words, and (if a bundle is given) numbers of 3 or more
significant characters that do not occur in the bundle.  Exit code 0 = clean.
"""
import re, sys
BANNED = """leverage utilize utilise robust comprehensive delve seamless cutting-edge state-of-the-art groundbreaking game-changing harness unlock
empower synergy holistic paradigm tapestry realm intricate meticulous showcase underscore foster navigate journey embark elevate streamline
transformative innovative revolutionize vibrant profound notably furthermore moreover crucial crucially pivotal powerful exciting remarkable
boasts bespoke multifaceted nuanced myriad plethora essentially arguably unveil spearhead landscape""".split()
# Exact titles of cited works that contain a dash (version 1.4.1); the dash check skips a line that quotes one of them.
EXEMPT_TITLES = ["Formal Proof\u2014The Four-Color Theorem"]
PHRASES = ["deep dive", "key insight", "it is important to note", "it is worth noting", "plays a key role", "a testament to", "in conclusion"]
def lint(text, bundle=None):
    probs = []; in_code = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"): in_code = not in_code; continue
        if in_code: continue
        s = line.lstrip()
        if re.match(r"^([-*+\u2022\u25cf]\s|\d+[.)]\s|\([a-z0-9]+\)\s)", s): probs.append((i, "list line", line[:80]))
        if not any(x in line for x in EXEMPT_TITLES) and ("\u2014" in line or "\u2013" in line or "\u2012" in line or "\u2015" in line): probs.append((i, "em/en dash", line[:80]))
        if re.search(r"\s--\s|\w--\w", line) and not s.startswith("|"): probs.append((i, "double-hyphen dash", line[:80]))
        low = line.lower()
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\w*\b", low): probs.append((i, "banned word: " + w, line[:80]))
        for p in PHRASES:
            if p in low: probs.append((i, "banned phrase: " + p, line[:80]))
    if bundle is not None:
        b = bundle.replace(",", "")
        for i, line in enumerate(text.splitlines(), 1):
            for n in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", line):
                m = n.replace(",", "").rstrip(".")
                if len(m.replace(".", "")) >= 3 and m not in b: probs.append((i, "number not in sources: " + n, line[:80]))
    return probs
if __name__ == "__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    b = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else None
    P = lint(t, b)
    for p in P: print(*p, sep="\t")
    print(f"{len(P)} problems"); sys.exit(1 if P else 0)
