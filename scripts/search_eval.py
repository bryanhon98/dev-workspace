#!/usr/bin/env python3
"""Measure scripts/knowledge.py search against tests/fixtures/knowledge_search_cases.json.

Read-only. Prints recall per case group. The agent that changed the search wrote the tuning,
held-out and post-freeze cases; Codex wrote the independent ones without seeing the others.
--picks scores the saved answers of agents that read the whole `knowledge.py tools` list.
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
PICKS = ROOT / 'tests/fixtures/tool_list_picks.json'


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


def pick_ranker(run):
    """Rank function over one saved list-reading run instead of the word search."""
    repos = {r['tool']: r.get('repo') for r, _, _ in knowledge.search_index()[0] if r.get('tool')}
    return lambda query: [{t, repos.get(t)} - {None} for t in run[query]]


def evaluate(limit=200, ranker=None, groups_only=None, **options):
    data = json.loads(CASES.read_text(encoding='utf-8'))
    inventory_repos = {c['name']: repo_of(c.get('github_url') or c.get('source'))
                       for c in knowledge.read_json(ROOT / 'inventory.json')['components']}
    rank = ranker or (lambda q: ranked_identities(knowledge.search(q, limit, **options), inventory_repos))
    groups = {}
    labelled = [(('held_out' if data['families'][c['family']]['held_out'] else 'tuning'), c) for c in data['cases']]
    labelled += [('post_freeze', c) for c in data.get('post_freeze_cases', [])]
    labelled += [('independent', c) for c in data.get('independent_cases', [])]
    for label, case in labelled:
        if groups_only and label not in groups_only:
            continue
        ranked = rank(case['query'])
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
    report['negatives_tools_returned'] = {
        q: len(rank(q)) for q in data['negatives'] + data.get('post_freeze_negatives', [])}
    report['independent_negatives_tools_returned'] = {q: len(rank(q)) for q in data.get('independent_negatives', [])}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-expand', action='store_true', help='disable query vocabulary expansion')
    parser.add_argument('--picks', action='store_true', help='score the saved list-reading runs instead')
    args = parser.parse_args()
    if args.picks:
        runs = json.loads(PICKS.read_text(encoding='utf-8'))['runs']
        print(json.dumps([evaluate(ranker=pick_ranker(r), groups_only={'post_freeze', 'independent'}) for r in runs],
                         indent=2, ensure_ascii=False))
        return
    options = {'expand': False} if args.no_expand else {}
    print(json.dumps(evaluate(**options), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
