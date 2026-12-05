#!/usr/bin/env python3
"""Compare independent Devkit and Rankings snapshots; findings are advisory."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit


def repo_id(url):
    if not isinstance(url, str):
        return None
    u = urlsplit(url)
    p = u.path.strip("/").split("/")
    if u.hostname != "github.com" or len(p) < 2:
        return None
    if p[0].lower() in {"orgs", "users", "topics", "search", "settings", "collections", "marketplace"}:
        return None
    return (p[0] + "/" + p[1].removesuffix(".git")).lower()


def links(obj):
    urls = [obj.get("url")]
    urls += [x.get("url") for x in obj.get("official", []) if isinstance(x, dict)]
    return {r for u in urls if (r := repo_id(u))}


def audit(catalog, rankings, minimum=1000):
    known = defaultdict(set)
    unresolved = []
    ambiguous = []
    duplicate_categories = []
    seen = set()
    for cat in catalog["tool_map"]["categories"]:
        cid = cat["id"]
        if cid in seen:
            duplicate_categories.append(cid)
        seen.add(cid)
        refs = defaultdict(set)
        for rel in cat.get("relations", []):
            refs[rel["to"]].update(links(rel))
        for command in cat["commands"]:
            name = command["name"]
            ids = links(command) or refs[name]
            if len(ids) == 1:
                known[next(iter(ids))].add(cid)
            elif len(ids) > 1:
                ambiguous.append({"category": cid, "name": name, "repos": sorted(ids)})
            else:
                unresolved.append({"category": cid, "name": name})
    ranked = {}
    duplicate_entries = []
    seen = set()
    for cat in rankings["categories"]:
        cid = cat["id"]
        if cid in seen:
            duplicate_categories.append(cid)
        seen.add(cid)
        local = set()
        if cat.get("source", "github") != "github":
            continue
        for item in cat["items"]:
            rid = repo_id(item.get("url"))
            if not rid:
                continue
            if rid in local:
                duplicate_entries.append({"category": cid, "repo": rid})
            local.add(rid)
            entry = ranked.setdefault(rid, {"stars": 0, "categories": set()})
            entry["stars"] = max(entry["stars"], item.get("stars") or 0)
            entry["categories"].add(cid)
    def row(r):
        return {"repo": r, "devkit_categories": sorted(known.get(r, set())),
                "ranking_categories": sorted(ranked.get(r, {}).get("categories", set())),
                "stars": ranked.get(r, {}).get("stars")}
    candidates = sorted((r for r in ranked.keys() - known.keys() if ranked[r]["stars"] >= minimum),
                        key=lambda r: (-ranked[r]["stars"], r))
    return {"ranking_updated_at": rankings.get("updatedAt"),
            "minimum_candidate_stars": minimum,
            "matched": [row(r) for r in sorted(known.keys() & ranked.keys())],
            "devkit_only": [row(r) for r in sorted(known.keys() - ranked.keys())],
            "ranking_only_candidates": [row(r) for r in candidates],
            "unresolved_devkit": unresolved, "ambiguous_devkit": ambiguous,
            "duplicate_categories": sorted(set(duplicate_categories)),
            "duplicate_entries": duplicate_entries,
            "multi_category_rankings": [row(r) for r in sorted(ranked) if len(ranked[r]["categories"]) > 1]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    p.add_argument("rankings", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--min-stars", type=int, default=1000)
    a = p.parse_args()
    report = audit(json.loads(a.catalog.read_text()), json.loads(a.rankings.read_text()), a.min_stars)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    for key, value in report.items():
        if isinstance(value, list):
            print(f"{key}: {len(value)}")
    if report["duplicate_categories"] or report["duplicate_entries"]:
        raise SystemExit("Duplicate category or repository entry detected")


if __name__ == "__main__":
    main()
