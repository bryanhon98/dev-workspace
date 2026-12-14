#!/usr/bin/env python3
"""Measure scripts/knowledge.py search against tests/fixtures/knowledge_search_cases.json.

Read-only. Prints recall for the tuning and held-out job families separately.
The cases were written by the same agent that changed the search: not blind.
"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import knowledge  # noqa: E402

CASES = ROOT / 'tests/fixtures/knowledge_search_cases.json'


def repo_of(url):
    match = re.search(r'github\.com/([\w.-]+)/([\w.-]+)', url or '', re.I)
    return f'{match[1]}/{match[2].removesuffix(".git")}'.lower() if match else None


def record_identities(record, inventory_repos):
    """Identities a per-record result stands for (used for the old per-record output)."""
    rid = record['id']
    kind, _, key = rid.partition(':')
    ref = record.get('followed_up_ref', '')
    if kind == 'reel' and ref:
        kind, _, key = ref.partition(':')
    if kind == 'inventory':
        return {key, inventory_repos.get(key)} - {None}
    if kind in ('review', 'saved-github'):
        return {key.lower()}
    return set()


def ranked_identities(result, inventory_repos):
    """Distinct identities in rank order; uses grouped tools when the search provides them."""
    if 'tools' in result:
        return [{t['tool'], t.get('repo')} - {None} for t in result['tools']]
    seen, ordered = set(), []
    for record in result['results']:
        ids = record_identities(record, inventory_repos)
        if ids and not ids <= seen:
            seen |= ids
            ordered.append(ids)
    return ordered


def first_rank(expected, ranked):
    for rank, ids in enumerate(ranked, 1):
        if expected in ids:
            return rank
    return None


def evaluate(limit=200, **options):
    data = json.loads(CASES.read_text(encoding='utf-8'))
    inventory_repos = {c['name']: repo_of(c.get('github_url') or c.get('source'))
                       for c in knowledge.read_json(ROOT / 'inventory.json')['components']}
    groups = {}
    labelled = [(('held_out' if data['families'][c['family']]['held_out'] else 'tuning'), c) for c in data['cases']]
    labelled += [('post_freeze', c) for c in data.get('post_freeze_cases', [])]
    for label, case in labelled:
        ranked = ranked_identities(knowledge.search(case['query'], limit, **options), inventory_repos)
        ranks = {t: first_rank(t, ranked) for t in case['primary'] + case['acceptable']}
        g = groups.setdefault(label, {'cases': 0, 'p10': 0.0, 'p30': 0.0, 'any10': 0, 'rr': 0.0, 'misses': []})
        g['cases'] += 1
        prim = [ranks[t] for t in case['primary']]
        g['p10'] += sum(r is not None and r <= 10 for r in prim) / len(prim)
        g['p30'] += sum(r is not None and r <= 30 for r in prim) / len(prim)
        g['any10'] += any(r is not None and r <= 10 for r in ranks.values())
        best = min((r for r in prim if r), default=None)
        g['rr'] += 1 / best if best else 0
        g['misses'] += [f"{case['query']!r}: {t} rank {ranks[t]}" for t in case['primary']
                        if ranks[t] is None or ranks[t] > 10]
    report = {}
    for name, g in groups.items():
        n = g['cases']
        report[name] = {'cases': n, 'primary_recall_at_10': round(g['p10'] / n, 3),
                        'primary_recall_at_30': round(g['p30'] / n, 3),
                        'any_answer_in_top_10': round(g['any10'] / n, 3),
                        'mean_reciprocal_rank': round(g['rr'] / n, 3), 'primary_misses_at_10': g['misses']}
    negatives = {}
    for query in data['negatives'] + data.get('post_freeze_negatives', []):
        result = knowledge.search(query, limit, **options)
        negatives[query] = len(ranked_identities(result, inventory_repos))
    report['negatives_tools_returned'] = negatives
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-expand', action='store_true', help='disable query vocabulary expansion')
    args = parser.parse_args()
    options = {'expand': False} if args.no_expand else {}
    print(json.dumps(evaluate(**options), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
