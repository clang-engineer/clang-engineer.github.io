"""Derive Tinty scheme popularity from Radar repositories without changing rankings."""
import argparse
import json
import re
from pathlib import Path

GENERIC = {"vim", "nvim", "neovim", "tmux", "vscode", "terminal", "theme", "colorscheme", "colors", "emacs", "kitty", "ghostty", "alacritty"}

VARIANTS = {"dark", "light", "hard", "medium", "soft", "mocha", "latte", "frappe", "macchiato", "moon", "dawn", "day", "night", "storm", "terminal", "wave", "dragon", "darker", "lighter", "contrast", "high", "low", "pale", "deep", "eighties", "colorblind", "dimmed", "forest", "mirage", "higher", "patched"}

# The Radar category contains unrelated repositories whose names happen to match
# Tinted schemes: Chalk is Chris Kempson's, Atlas is Alex Lende's,
# Eva is kjakapat's, Paris is xscriptor's, and Outrun Dark is Hugo Delahousse's.
# These projects use the same names for different themes (or other software).
UNRELATED_REPOSITORIES = {"mxcl/chalk", "huyvohcmc/atlas.vim",
                          "fisheva/eva-theme", "0x20f/paris",
                          "samrap/outrun-theme-vscode"}

# Verified theme ports whose repository names do not contain the scheme name.
REPOSITORY_FAMILIES = {
    "ayu-theme/ayu-colors": "ayu",
    "shatur/neovim-ayu": "ayu",
    "nordtheme/vim": "nord",
    "nordtheme/tmux": "nord",
    "nordtheme/visual-studio-code": "nord",
    "whatyouhide/vim-gotham": "gotham",
    "whatyouhide/gotham-contrib": "gotham",
    "sindresorhus/hyper-snazzy": "snazzy",
    "sindresorhus/iterm2-snazzy": "snazzy",
    "sindresorhus/terminal-snazzy": "snazzy",
    "connorholyday/vim-snazzy": "snazzy",
    "connorholyday/kitty-snazzy": "snazzy",
}

# These scheme names use band names as variants of the Black Metal palette.
BLACK_METAL_VARIANTS = {"bathory", "burzum", "dark-funeral", "gorgoroth",
                        "immortal", "khold", "marduk", "mayhem", "nile", "venom"}

def normalize(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())

def repo_candidates(item):
    owner, name = item["id"].lower().split("/", 1)
    if item["id"].lower() in UNRELATED_REPOSITORIES:
        return set()
    if item["id"].lower() in REPOSITORY_FAMILIES:
        return {REPOSITORY_FAMILIES[item["id"].lower()]}
    # Only use owner as a fallback for a generic application port name.
    stem = re.sub(r"(?:[._-](?:nvim|vim|neovim|theme|colorscheme|vscode|tmux))+$", "", name)
    if normalize(stem) in GENERIC:
        return {normalize(owner)}
    return {normalize(stem)}

def family_key(scheme, candidates):
    slug = scheme.split("-", 1)[1]
    words = slug.split("-")
    keys = [normalize("-".join(words[:n])) for n in range(1, len(words) + 1)]
    # An exact scheme/repository name takes precedence over variant suffixes.
    if keys[-1] in candidates:
        return keys[-1]
    if slug.startswith("black-metal-") and slug[len("black-metal-"):] in BLACK_METAL_VARIANTS:
        return "blackmetal"
    for n in range(len(words) - 1, 0, -1):
        if not all(w in VARIANTS for w in words[n:]):
            continue
        if keys[n - 1] in candidates:
            return keys[n - 1]
    # Even schemes with no Radar match need a common group across systems.
    while len(words) > 1 and words[-1] in VARIANTS:
        words.pop()
    return normalize("-".join(words))


def group_labels(groups):
    labels = {}
    for scheme, key in groups.items():
        words = scheme.split("-", 1)[1].split("-")
        for n in range(1, len(words) + 1):
            if normalize("-".join(words[:n])) == key:
                # Prefer a spaced name ("Tokyo Night") over a compact spelling.
                candidate = (-n, " ".join(words[:n]).title())
                if key not in labels or candidate < labels[key]:
                    labels[key] = candidate
                break
    return {key: value[1] for key, value in sorted(labels.items())}


def build(items, schemes):
    candidates = {}
    for item in items:
        for key in repo_candidates(item):
            if key and key not in GENERIC:
                candidates.setdefault(key, []).append(item)
    scheme_ids = sorted(set(schemes))
    groups = {scheme: family_key(scheme, candidates) for scheme in scheme_ids}
    families = {}
    matches = {}
    for scheme, key in groups.items():
        if key not in candidates:
            continue
        repos = sorted(candidates[key], key=lambda r: (-r["stars"], r["id"]))
        families[key] = {"stars": repos[0]["stars"], "representative": repos[0]["id"],
                         "repositories": [r["id"] for r in repos]}
        matches[scheme] = key
    return {"version": 1, "families": families, "schemes": matches, "groups": groups,
            "labels": group_labels(groups),
            "coverage": {"total": len(scheme_ids), "matched": len(matches),
                         "unmatched": sorted(set(scheme_ids) - matches.keys())}}

def discover_schemes(root):
    return sorted(f"{directory.name}-{p.stem}"
                  for directory in root.iterdir() if directory.is_dir() and not directory.name.startswith(".")
                  for p in directory.glob("*.yaml"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rankings", type=Path)
    parser.add_argument("schemes", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.rankings.read_text())
    items = next(c["items"] for c in data["categories"] if c["id"] == "developer-color-themes")
    schemes = discover_schemes(args.schemes)
    if not schemes:
        raise SystemExit("No scheme files found")
    result = build(items, schemes)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"Matched {result['coverage']['matched']} of {len(schemes)} schemes")

if __name__ == "__main__":
    main()
