import hashlib
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/knowledge.py'


class KnowledgeTests(unittest.TestCase):
    def run_cli(self, *args):
        if args[0] == 'search':  # most tests check complete records; the short form has its own tests
            args = (*args, '--full')
        return json.loads(self.run_text(*args))

    def run_text(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def load(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_every_list_part_fits_one_command_output_and_drops_nothing(self):
        module = self.load()
        codes = []
        for name, whole in (('tools', module.tool_index()['lines']), ('reels', module.reel_list()['lines'])):
            seen, part = [], 1
            while True:
                text = self.run_text(name, '--part', str(part))
                self.assertLess(len(text), 28000, f'{name} part {part} would be cut off')
                result = json.loads(text)
                # A cut-off preview shows the start only, so the code must come after every line.
                self.assertGreater(text.index('"read_code"'), text.index(json.dumps(result['lines'][-1], ensure_ascii=False)))
                seen += result['lines']
                codes.append(result['read_code'])
                if 'NOT FINISHED' not in result['next']:
                    break
                part += 1
            self.assertEqual(seen, whole)
        self.assertTrue(self.run_cli('check-read', *codes)['complete'])
        partial = self.run_cli('check-read', codes[0], 'abcdef')
        self.assertFalse(partial['complete'])
        self.assertEqual(len(partial['missing']), len(codes) - 1)
        self.assertEqual(partial['unknown_codes'], ['abcdef'])

    def test_filtered_reel_lists_are_split_too(self):
        text = self.run_text('reels', '--all')
        self.assertLess(len(text), 28000)
        result = json.loads(text)
        self.assertIn('reels --all --part 2', result['next'])
        # A filtered list must not count as having read the normal list.
        self.assertEqual(self.run_cli('check-read', result['read_code'])['unknown_codes'], [result['read_code']])

    def test_short_search_merges_queries_and_fits_one_command_output(self):
        text = self.run_text('search', 'scroll animation', 'web motion performance', 'zzzqqq', '--limit', '30')
        self.assertLess(len(text), 28000)
        result = json.loads(text)
        self.assertIn('gsap-scrolltrigger', [t['tool'] for t in result['tools']])
        self.assertEqual(result['no_match'], ['zzzqqq'])
        self.assertNotIn('results', result)

    def test_cards_are_not_cut_inside_a_word_and_thin_ones_use_the_skill_description(self):
        module = self.load()
        self.assertEqual(module.clip('alpha beta gamma', 12), 'alpha beta…')
        self.assertEqual(module.clip('alpha', 12), 'alpha')
        card = next(line for line in module.tool_index()['lines'] if line.startswith('test-driven-development | '))
        self.assertGreater(len(card.split(' | ', 2)[2]), module.THIN_CARD)

    def test_external_search_refuses_sentences_and_reports_a_source_that_is_down(self):
        module = self.load()
        with self.assertRaisesRegex(ValueError, 'keywords, not a sentence'):
            module.external(['turn one photo into a model I can spin'], 5)
        hit = {'id': 'a/b', 'installs': 3, 'url': 'https://skills.sh/a/b'}

        def down(query):
            raise OSError('offline')
        with mock.patch.object(module, 'search_skills_sh', lambda q: [hit]), mock.patch.object(module, 'search_github', down):
            result = module.external(['image to 3d', 'photo 3d'], 5)
        self.assertEqual(result['skills.sh'], {'results_per_query': {'image to 3d': 1, 'photo 3d': 1}, 'hits': [hit]})
        self.assertEqual(result['github']['results_per_query']['photo 3d'], 'unavailable: offline')
        self.assertEqual(result['github']['hits'], [])

    def test_installed_marks_what_the_library_does_not_know(self):
        module = self.load()
        skills = [{'name': 'graphify', 'metadata_text': 'name: graphify\ndescription: Does a job.'},
                  {'name': 'made-up-skill', 'metadata_text': 'description: Other job.'}]
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(module, 'inspect', lambda roots: {'skills': skills}), \
                mock.patch.object(module.Path, 'is_dir', lambda path: True):
            lines = module.installed(folder)['lines']
        self.assertEqual(lines, ['graphify | skill on claude+codex+codex-old | Does a job.',
                                 'made-up-skill | skill on claude+codex+codex-old | NOT IN SAVED LIST | Other job.'])

    def test_archive_integrity_and_complete_coverage(self):
        result = self.run_cli('verify')
        self.assertEqual(result['entities'], 1083)
        self.assertEqual(result['report_sources'], 475)
        self.assertEqual(result['outcomes'], {'actionable': 407, 'showcase-link-only': 60, 'skipped': 7, 'blocked': 1})
        self.assertEqual(result['original_index_unique_entities'], 181)
        self.assertTrue(result['archive_hashes_match'])

    def test_triage_hides_off_topic_reels_and_marks_followed_up_ones(self):
        library = ROOT / 'knowledge/reel-library'
        marks = json.loads((library / 'triage.json').read_text(encoding='utf-8'))['entries']
        skipped = {i for i, m in marks.items() if m['status'] == 'skip'}
        self.assertIn('texas-bbq', skipped)
        shown = set()
        for r in self.load_knowledge().search_records():
            if r['collection'] in ('reels', 'reel-batch'):
                shown.add(r['id'].split(':')[1])
            elif r['collection'] == 'reel-catalogue':
                shown.update(r['sources'])
        self.assertIn('graphify', shown)
        self.assertEqual(skipped & shown, set())
        names = {e['id']: e['display_name'] for e in json.loads(
            (library / 'imports/2026-11-01-meta/entities.json').read_text(encoding='utf-8'))['entities']}
        self.assertNotIn(f"**{names['texas-bbq']}**", (library / 'CATALOGUE.md').read_text(encoding='utf-8'))
        self.assertEqual(self.run_cli('search', 'brisket', '--limit', '50')['results'], [])
        graphify = self.run_cli('show', 'graphify')
        self.assertEqual(graphify['triage']['status'], 'followed-up')
        hit = next(r for r in self.run_cli('search', 'graphify', '--limit', '5')['results'] if r['id'] == 'reel-catalogue:graphify')
        self.assertEqual(hit['triage'], 'followed-up')
        self.assertEqual(hit['tool'], 'graphify')

    def test_every_group_link_in_the_catalogue_page_works(self):
        page = (ROOT / 'knowledge/reel-library/CATALOGUE.md').read_text(encoding='utf-8')
        module = self.load_knowledge()
        links = re.findall(r'\]\(#([^)]+)\)', page)
        groups = [module.heading_anchor(line) for line in page.splitlines() if line.startswith('## ')]
        self.assertGreater(len(groups), 1)
        self.assertEqual(links, groups)

    def test_old_entries_open_with_the_command_search_gives(self):
        module = self.load_knowledge()
        with mock.patch.object(module, 'catalogue', lambda: []):
            lead = next(r for r in module.search_records() if r['collection'] == 'reels')
        command = lead['details'].split()
        self.assertEqual(command[:3], ['python', 'scripts/knowledge.py', 'show'])
        self.assertEqual(self.run_cli(*command[2:])['entity']['id'], lead['id'].removeprefix('reel:'))

    def test_exact_tool_search_prioritizes_identity_not_mentions(self):
        result = self.run_cli('search', 'graphify', '--limit', '5')
        ranked = result['results']
        # Every entry named exactly "graphify" (the reel catalogue entry and, once
        # installed, the inventory entry) ranks above entries that only mention it.
        exact = [r for r in ranked if r['name'].casefold() == 'graphify']
        self.assertIn('reel-catalogue:graphify', [r['id'] for r in exact])
        self.assertEqual(ranked[:len(exact)], exact)
        for mention in ranked[len(exact):]:
            self.assertLess(mention['retrieval_score'], exact[-1]['retrieval_score'])
        reel = next(r for r in exact if r['id'] == 'reel-catalogue:graphify')
        self.assertEqual(reel['evidence_status'], 'unverified-reel-claim')
        self.assertNotIn('recommended', reel)

    def test_search_includes_existing_reviews_and_inventory(self):
        result = self.run_cli('search', 'watch', '--limit', '100')
        kinds = {r['collection'] for r in result['results']}
        self.assertTrue({'inventory', 'reviews', 'reel-catalogue'} <= kinds)

    def test_saved_github_markdown_entries_are_searchable(self):
        for query, repo in [('astryx', 'meta/astryx'),
                            ('playwright', 'microsoft/playwright'),
                            ('stageshow', 'benjitaylor/skills'),
                            ('impeccable', 'pbakaus/impeccable'),
                            ('dimensional', 'enesozturk/dimensional-drawing'),
                            ('oil-ui', 'oil-oil/oil-ui'),
                            ('brand identity', 'fatihaydost/brand-identity-skill'),
                            ('awwwards-mcp', 'insane0777/awwwards-mcp'),
                            ('wangp', 'deepbeepmeep/wangp'),
                            ('wan2gp', 'deepbeepmeep/wangp'),
                            ('improve', 'shadcn/improve'),
                            ('rea-video', 'juneyaooo/rea-video'),
                            ('teardown', 'elvarofficial/teardown'),
                            ('elephant-goldfish', 'google/elephant-goldfish-model'),
                            ('phonebox', 'ersinkoc/phonebox')]:
            with self.subTest(query=query):
                result = self.run_cli('search', query, '--limit', '100')
                matches = [entry for entry in result['results']
                           if entry['id'] == 'saved-github:' + repo]
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0]['collection'], 'saved-github')
                self.assertEqual(matches[0]['source'], 'https://github.com/' + repo)
                self.assertIn('not-installed-or-security-approved',
                              matches[0]['evidence_status'])
                self.assertTrue(matches[0]['details'].startswith('github-repos/'))

    def test_saved_github_parser_deduplicates_and_skips_rejected(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp)
            (library / 'references').mkdir()
            (library / 'research').mkdir()
            (library / 'references/design.md').write_text(
                '## [Astryx](https://github.com/meta/astryx)\n\n'
                'React design-system components.\n', encoding='utf-8')
            (library / 'research/more.md').write_text(
                '## Design tools\n\n'
                '### [Astryx, alternate case](https://github.com/Meta/astryx)\n\n'
                'Same saved repository, different research note.\n', encoding='utf-8')
            (library / 'not-selected.md').write_text(
                '## [Not selected](https://github.com/example/excluded)\n',
                encoding='utf-8')
            records = module.saved_github_records(library)
            self.assertEqual(len(records), 1)
            entry = records[0]
            self.assertEqual(entry['id'], 'saved-github:meta/astryx')
            self.assertEqual(len(entry['catalog_files']), 2)
            self.assertIn('React design-system', entry['_text'])
            self.assertIn('alternate case', entry['_text'])

    def test_reel_id_finds_the_merged_entry(self):
        result = self.run_cli('search', 'De9EKndgQoE', '--limit', '100')
        self.assertTrue([r for r in result['results'] if r['collection'] == 'reel-catalogue'])

    def test_every_reel_is_catalogued_or_hidden_with_a_reason(self):
        result = self.run_cli('verify')
        self.assertEqual(result['uncatalogued_reels'], [])
        self.assertEqual(result['uncatalogued_old_entries'], [])
        self.assertEqual(result['uncatalogued_old_reels'], [])
        marks = json.loads((ROOT / 'knowledge/reel-library/triage.json').read_text(encoding='utf-8'))['entries']
        self.assertEqual([i for i, m in marks.items() if m['status'] == 'skip' and not m.get('reason')], [])

    def test_merged_reels_do_not_come_back_as_separate_results(self):
        module = self.load_knowledge()
        records = module.search_records()
        placed = {s for e in module.catalogue() for s in e['reels'] + e['old_entries']}
        self.assertEqual([r['id'] for r in records if r['collection'] in ('reels', 'reel-batch')
                          and r['id'].split(':')[1] in placed], [])
        self.assertTrue(all('tool' in r for r in records
                            if r['collection'] == 'reel-catalogue' and r['triage'] == 'followed-up'))

    def test_saved_labels_agree_with_earlier_follow_ups(self):
        # A wrong label would say "already saved" about a different tool and stop research on it.
        module = self.load_knowledge()
        entries = module.catalogue()
        with mock.patch.object(module, 'catalogue', lambda: []):
            earlier = {r['id'][5:]: r['tool'] for r in module.search_records()
                       if r['collection'] == 'reels' and r.get('tool')}
        for e in entries:
            for source in e['old_entries']:
                if source in earlier:
                    self.assertIn(earlier[source], [e.get('saved'), *e.get('also_saved', [])], (e['id'], source))

    def test_broken_catalogue_entries_are_rejected(self):
        module = self.load_knowledge()
        good = {'id': 'demo', 'name': 'Demo', 'group': 'G', 'does': 'Does it.', 'reels': [], 'old_entries': ['graphify']}
        cases = {'Duplicate': [good, good], 'unknown source': [dict(good, old_entries=['nope'])],
                 'skipped source': [dict(good, old_entries=['texas-bbq'])],
                 'no source': [dict(good, old_entries=[])], 'needs id': [dict(good, does=' ')]}
        real = module.read_json
        for message, entries in cases.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message), \
                    mock.patch.object(module, 'read_json', lambda p: {'entries': entries}
                                      if Path(p).name == 'catalogue.json' else real(p)):
                module.catalogue()

    def test_tool_from_a_long_list_reel_is_found_by_what_the_reel_says_about_it(self):
        leads = self.run_cli('search', 'let Claude look up current information on the internet', '--limit', '30')['leads']
        self.assertIn('reel-catalogue:perplexity-connector', [r['id'] for r in leads])

    def test_reel_list_leaves_out_saved_tools_unless_asked(self):
        listed = self.load().reel_list()
        everything = self.run_cli('reels', '--all')
        self.assertFalse([line for line in listed['lines'] if line.startswith('Graphify | ')])
        self.assertTrue([line for line in everything['lines'] if 'saved: graphify' in line])
        self.assertGreater(everything['entries'], listed['entries'])
        self.assertEqual(self.run_cli('show', 'reel-catalogue:insomnia')['entry']['name'], 'Insomnia')

    def test_saved_decisions_are_retrievable(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / 'decision.json').write_text(json.dumps({
                'id': 'demo', 'task': 'Caption video', 'decision': {'roles': ['transcript']},
                'recorded_at': '2026-11-01T00:00:00Z'}))
            records = module.decision_records(base)
            self.assertEqual(records[0]['id'], 'decision:demo')
            self.assertEqual(records[0]['evidence_status'], 'task-specific-decision; recheck-applicability')

    def test_project_note_without_formal_decision_fields_is_searchable(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / '2026-11-12-scroll-showcase-prototype-trial.json').write_text(
                json.dumps({'date': '2026-11-12',
                            'job': 'Scroll showcase prototype',
                            'status': 'bounded-prototype-verified'}),
                encoding='utf-8')
            entries = module.decision_records(folder)
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]['id'],
                             'decision:2026-11-12-scroll-showcase-prototype-trial')
            self.assertEqual(entries[0]['name'], 'Scroll showcase prototype')
            self.assertEqual(entries[0]['recorded_at'], '2026-11-12')
            self.assertIn('saved-project-note', entries[0]['evidence_status'])

    def test_show_preserves_full_original_entity_and_source_gaps(self):
        result = self.run_cli('show', 'claude-code')
        raw = json.loads((ROOT / 'knowledge/reel-library/imports/2026-11-01-meta/entities.json').read_text())
        self.assertEqual(result['entity'], next(e for e in raw['entities'] if e['id'] == 'claude-code'))
        self.assertTrue(result['source_list_incomplete'])
        self.assertFalse(result['upstream_verified'])

    def test_inspect_detects_duplicates_and_missing_root_without_modifying(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            data = b'---\nname: demo\ndescription: Test skill\n---\nUse for tests.\n'
            for name in ('a', 'b'):
                (base / name).mkdir()
                (base / name / 'SKILL.md').write_bytes(data)
            result = self.run_cli('inspect', '--root', str(base), '--root', str(base / 'absent'))
            self.assertEqual(len(result['skills']), 2)
            self.assertEqual(len(result['identical_instruction_groups']), 1)
            self.assertEqual(len(result['unavailable_roots']), 1)
            self.assertEqual(result['skills'][0]['instruction_sha256'], hashlib.sha256(data).hexdigest())
            self.assertEqual(len(list(base.rglob('*'))), 4)
            self.assertEqual((base/'a/SKILL.md').read_bytes(), data)

    def test_job_queries_meet_recall_floor(self):
        spec = importlib.util.spec_from_file_location('search_eval', ROOT / 'scripts/search_eval.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report = module.evaluate()
        # Floors sit just under the 2026-12-15 measurement so a regression fails loudly.
        self.assertGreaterEqual(report['tuning']['primary_recall_at_10'], 0.9, report['tuning'])
        self.assertGreaterEqual(report['held_out']['primary_recall_at_10'], 0.8, report['held_out'])
        # One stray tool is tolerated: merged reel wording can share a single rare word with any question.
        self.assertLessEqual(max(report['negatives_tools_returned'].values()), 1, report['negatives_tools_returned'])

    def test_search_groups_records_into_tools_and_keeps_leads_apart(self):
        result = self.run_cli('search', 'codebase map', '--limit', '10')
        graphify = next(t for t in result['tools'] if t['tool'] == 'graphify')
        self.assertIn('inventory:graphify', graphify['records'])
        self.assertIn('reel-catalogue:graphify', graphify['records'])
        self.assertEqual(graphify['repo'], 'graphify-labs/graphify')
        self.assertTrue(all(not lead['id'].startswith(('inventory:', 'review:', 'saved-github:'))
                            for lead in result['leads']))

    def test_field_names_do_not_match(self):
        # 'purpose' and 'audit_status' are JSON keys on every inventory record, not content.
        tools = {t['tool'] for t in self.run_cli('search', 'audit_status', '--limit', '50')['tools']}
        self.assertNotIn('graphify', tools)

    def test_capability_vocabulary_holds_wording_only(self):
        jobs = json.loads((ROOT / 'knowledge/capabilities.json').read_text(encoding='utf-8'))['jobs']
        self.assertEqual(len({j['id'] for j in jobs}), len(jobs))
        for job in jobs:
            self.assertEqual(set(job), {'id', 'triggers', 'terms'}, job['id'])

    def test_comment_bait_is_left_out_and_facts_stay(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        bait = ['The creator offers the skill by direct message to viewers who comment MOBILE.',
                'It asks viewers to comment to receive the link.', 'Viewers are asked to follow and comment DESIGN to receive the guide.',
                'The guide goes to viewers who comment motion.', 'The caption contains only a call to action.']
        self.assertEqual(module.without_bait(' '.join(['Shows a context saver.', *bait])), 'Shows a context saver.')
        for fact in ['One skill handles your comments.', 'The upgrade deleted comments in 214 files.',
                     'The creator offers the links to viewers who comment SFX and notes that listeners should judge the sound themselves.',
                     'The creator invites twelve Claude jurors to review an idea and offer opposing opinions.',
                     'The caption warns viewers not to install all 30.']:
            self.assertEqual(module.without_bait(fact), fact)
        phrase = module.without_bait_phrase
        self.assertEqual(phrase('Saves 60% tokens CTA comment TOKEN for guide The Fable Loop'), 'Saves 60% tokens The Fable Loop')
        self.assertEqual(phrase('MIT licensed workflow asks comment ORBS for GitHub repo via DM'), 'MIT licensed')
        for fact in ['malicious hidden HTML comment instructions can steal ~/.env', 'ig-comment comments on others ig-plan plans content',
                     'remove misleading comments AI tone 24 principles', 'automate Reels captions DMs']:
            self.assertEqual(phrase(fact), fact)
        # Nothing the library shows or searches still asks for a comment.
        shown = [r.get(f) or '' for d in module.batch_dirs() for r in module.read_json(d / 'batch.json')['reels'] for f in ('summary', 'notes')]
        self.assertEqual([t for t in shown if re.search(r'viewers (?:who|to) (?:follow and )?comment\b', t)], [])
        self.assertEqual([e['id'] for e in module.entities() if re.search(r'\bCTA comment\b', e['latest_insight'])], [])

    def test_reel_batch_import_checks_dedupes_and_saves(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        reel = {'reel_id': 'AbCdE12345', 'url': 'https://www.instagram.com/reel/AbCdE12345/',
                'access': 'watched', 'topic': 'ai_tools',
                'summary': 'Shows a context saver. The creator asks viewers to comment X to receive the link.',
                'caption': 'Full caption text.', 'saved_at': '2026-11-02', 'call_to_action': 'Comment X',
                'tools': [{'name': 'Context Mode', 'kind': 'plugin', 'job': 'cut tool output tokens',
                           'links_shown': ['https://github.com/mksglu/context-mode'], 'claims': []}]}
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp)
            (library / 'imports').mkdir()
            good = library / 'part-1.json'
            good.write_text(json.dumps({'format': 'reel-batch-v1', 'reels': [reel, dict(reel)]}), encoding='utf-8')
            report = module.import_batch([str(library / 'part-*.json')], 'test', library=library, today='2026-12-15')
            self.assertEqual((report['reels_in_files'], report['new_reels']), (2, 1))
            self.assertEqual(report['already_in_library'], ['AbCdE12345'])
            saved = json.loads((library / 'imports/2026-12-15-test/batch.json').read_text(encoding='utf-8'))
            self.assertEqual(len(saved['reels']), 1)
            self.assertFalse(set(module.LOCAL_ONLY) & set(saved['reels'][0]))
            self.assertEqual(saved['reels'][0]['summary'], 'Shows a context saver.')
            private = json.loads((library / '.local/2026-12-15-test.json').read_text(encoding='utf-8'))
            self.assertEqual(private['reels'][0]['caption'], 'Full caption text.')
            again = module.import_batch([good], 'again', library=library, dry_run=True, today='2026-12-15')
            self.assertEqual(again['new_reels'], 0)
            bad = library / 'bad.json'
            bad.write_text(json.dumps({'format': 'reel-batch-v1', 'reels': [{'reel_id': 'x'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                module.import_batch([bad], 'bad', library=library)
            self.assertFalse((library / 'imports/2026-12-15-bad').exists())
            # A triage entry for a batch reel must not break search, and links the reel to the tool.
            real = {'entries': {}}
            real['entries']['AbCdE12345'] = {'status': 'followed-up', 'ref': 'saved-github:mksglu/context-mode'}
            (library / 'triage.json').write_text(json.dumps(real), encoding='utf-8')
            module.LIBRARY = library
            records = {r['id']: r for r in module.search_records()}
            # The project trial added a single inventory component for this repository.
            for key in ('reel-batch:AbCdE12345', 'reel-batch:AbCdE12345:1',
                        'saved-github:mksglu/context-mode', 'inventory:context-mode'):
                self.assertEqual(records[key]['repo'], 'mksglu/context-mode')
                self.assertEqual(records[key]['tool'], 'context-mode')

    def load_knowledge(self):
        spec = importlib.util.spec_from_file_location('knowledge', SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_malformed_batches_are_rejected_and_leave_the_library_unchanged(self):
        module = self.load_knowledge()
        reel = {'reel_id': 'AbCdE12345', 'access': 'watched'}
        tool = {'name': 'Demo'}
        bad_reels = [dict(reel, tools=[dict(tool, **{key: value})])
                     for key, value in [('claims', [42]), ('claims', 'text'), ('claims', [None]), ('job', 42),
                                        ('job', ['x']), ('links_shown', [{}]), ('links_shown', 'url'),
                                        ('name', 42), ('name', ' '), ('kind', [])]]
        bad_reels += [dict(reel, **{key: value})
                      for key, value in [('reel_id', 12345678), ('access', []), ('topic', []), ('summary', {}),
                                         ('url', 1), ('creator', []), ('caption', 1), ('workflow_steps', [1]),
                                         ('notes', []), ('tools', {}), ('tools', ['x'])]]
        contents = [json.dumps({'format': 'reel-batch-v1', 'reels': [r]}) for r in bad_reels]
        contents += ['{"format": "reel-batch-v1", "reels": [', '[]']
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp)
            source = library / 'bad.json'
            for content in contents:
                with self.subTest(content=content):
                    source.write_text(content, encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'nothing saved'):
                        module.import_batch([source], 'bad', library=library, today='2026-12-15')
                    self.assertEqual([p.name for p in library.iterdir()], ['bad.json'])

    def test_null_optional_fields_import_and_search(self):
        module = self.load_knowledge()
        empty_tool = dict.fromkeys(('kind', 'job', 'links_shown', 'claims', 'cost_mentioned'))
        reel = dict.fromkeys(('url', 'topic', 'summary', 'caption', 'creator', 'workflow_steps', 'notes'))
        reel.update(reel_id='AbCdE12345', access='not_accessible', tools=[dict(empty_tool, name='Zzdemo')])
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp)
            source = library / 'ok.json'
            source.write_text(json.dumps({'format': 'reel-batch-v1', 'reels': [reel]}), encoding='utf-8')
            self.assertTrue(module.import_batch([source], 'ok', library=library)['saved'])
            module.LIBRARY = library
            found = module.search('Zzdemo', 5)['results']
            self.assertEqual(found[0]['id'], 'reel-batch:AbCdE12345:1')
            self.assertFalse([key for key in found[0] if key.startswith('_')])

    def test_failed_save_leaves_nothing_behind_and_can_be_retried(self):
        module = self.load_knowledge()
        real_write = Path.write_bytes

        def fail_on(name):
            def write(path, data):
                if path.name == name:
                    raise OSError('disk full')
                return real_write(path, data)
            return mock.patch.object(Path, 'write_bytes', write)

        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp)
            source = library / 'ok.json'
            source.write_text(json.dumps({'format': 'reel-batch-v1', 'reels': [
                {'reel_id': 'AbCdE12345', 'access': 'watched'}]}), encoding='utf-8')
            for failure in (fail_on('batch.json'), fail_on('manifest.json'),
                            mock.patch.object(module.os, 'rename', side_effect=OSError('locked'))):
                with failure, self.assertRaises(OSError):
                    module.import_batch([source], 'retry', library=library, today='2026-12-15')
                self.assertEqual(module.batch_dirs(library), [])
                self.assertEqual(sorted(p.name for p in library.iterdir()), ['imports', 'ok.json'])
            self.assertTrue(module.import_batch([source], 'retry', library=library, today='2026-12-15')['saved'])
            saved = library / 'imports/2026-12-15-retry'
            self.assertEqual(sorted(p.name for p in saved.iterdir()), ['batch.json', 'manifest.json'])

    def test_tool_index_lists_every_saved_identity_once(self):
        names = [line.split(' | ')[0] for line in self.load().tool_index()['lines']]
        self.assertEqual(len(names), len(set(names)))
        self.assertIn('graphify', names)
        self.assertIn('context-mode', names)
        self.assertNotIn('mksglu/context-mode', names)

    def test_empty_search_and_unknown_id_fail_clearly(self):
        for args in [('search', '   '), ('show', 'not-a-real-id')]:
            result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()
