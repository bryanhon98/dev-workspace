"""Display a real skill_security review in Codex; never approve or install.

HTML needs only Python's standard library. PNG output uses optional Pillow.
Inputs and outputs stay local: do not commit reviews, staged paths or raw config.
"""
import argparse
from html import escape
import json
from pathlib import Path
import re


def validate(review):
    if not isinstance(review, dict) or not re.fullmatch(r'[a-f0-9]{64}', str(review.get('review_id', ''))):
        raise ValueError('Expected the exact review_id returned by review_skill')
    if not isinstance(review.get('summary'), str) or not review['summary'].strip():
        raise ValueError('Expected the unchanged scanner summary')
    if not isinstance(review.get('components'), list) or not review['components']:
        raise ValueError('Expected scanner components')
    for component in review['components']:
        if not isinstance(component, dict) or not component.get('name') or not isinstance(component.get('evidence', {}).get('risk'), dict):
            raise ValueError('Component is missing scanner evidence')


def blocks(review, summaries=None, notes=None):
    validate(review)
    summaries, notes = summaries or {}, notes or {}
    lines = [line.strip() for line in review['summary'].splitlines() if line.strip()]
    result = [('title', 'Skill installation review'),
              ('status', 'Native approval required' if review.get('requires_approval', True) else 'Scanner review'),
              ('headline', re.sub(r'^[^A-Za-z]+', '', lines[1] if len(lines) > 1 else lines[0]))]
    for component in review['components']:
        name = str(component['name'])
        risk = component['evidence']['risk']
        result.append(('skill', name))
        result.append(('risk', f"Scanner: {risk.get('severity', 'UNKNOWN')} / {risk.get('recommendation', 'UNKNOWN')} | Highest finding: {risk.get('max_issue_severity', 'UNKNOWN')} | Coverage: {risk.get('coverage_percent', 'unknown')}%"))
        own_summary = summaries.get(name)
        label = "What it does (Codex's summary): " if own_summary else 'What it does (from its SKILL.md): '
        result.append(('body', label + str(own_summary or component.get('about') or 'Not supplied')))
        groups = component.get('groups', [])
        if not groups:
            result.append(('body', 'No grouped findings reported.'))
        for group in groups:
            result.append(('finding', f"{group.get('severity', 'UNKNOWN')} | {group.get('id', 'Finding')} | {group.get('reason', 'No explanation supplied')} (count: {group.get('count', 1)})"))
        for gap in risk.get('coverage_gaps', []):
            result.append(('finding', 'Coverage gap: ' + json.dumps(gap, ensure_ascii=False)))
        if risk.get('is_complete') is False:
            result.append(('finding', 'Scanner reports incomplete assessment.'))
        if notes.get(name):
            result.append(('take', "Codex's assessment: " + str(notes[name])))
    recommendations = [line for line in lines if line.startswith('Recommendation:')]
    result.extend(('recommendation', line) for line in recommendations)
    if review.get('install_eligible') is False:
        result.append(('finding', 'The server reports this payload is not eligible for installation.'))
    result.extend([('footer', 'Display only. Decide in the real Codex permission prompt. This card grants no permissions.'),
                   ('identity', 'Review ID: ' + review['review_id'])])
    return result




PLAIN = {
    'LP3': "Can change files but doesn't declare it up front",
    'EA2': 'Has wording like "don\'t ask the user" (usually: don\'t ask twice)',
    'RP1': 'Mentions a download command with no fixed version',
    'AS1': 'Reads Claude/Codex settings folders, which can hold keys',
    'AS2': 'Reads MCP config files, which can hold login tokens',
    'SCAN_REVIEW': "One part couldn't be fully checked (often a link outside the skill)",
    'TM1': 'Runs commands with risky options, such as rm -f or --force',
    'AE1': "A file it points to couldn't be fully checked",
    'AR2': 'Has wording about leaving out warnings',
    'EA1': 'Can use any tool, with no stated limits',
}
SEVERITY = {'NONE': -1, 'LOW': 0, 'MEDIUM': 1, 'HIGH': 2, 'CRITICAL': 3}


def short_text(value, limit):
    text = re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', str(value))
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= limit:
        return text
    raise ValueError(f'Write a complete, shorter explanation ({limit} characters maximum)')


def visible_groups(component):
    """Filter the redundant review marker for display only; keep evidence intact."""
    risk = component['evidence']['risk']
    groups = component.get('groups', [])
    if (risk.get('coverage_percent') == 100 and risk.get('is_complete') is True
            and risk.get('coverage_gaps') == []
            and any(g.get('id') != 'SCAN_REVIEW' for g in groups)):
        return [g for g in groups if g.get('id') != 'SCAN_REVIEW']
    return groups


def finding_text(component, group):
    meaning = PLAIN.get(group.get('id'))
    if meaning is None:
        reason = str(group.get('reason') or '')
        # The compact MCP result may already contain a truncated reason.
        # Use a complete fallback instead of displaying a broken sentence.
        meaning = (reason if reason and len(reason) <= 180 and not reason.endswith(('…', '...'))
                   else f"Scanner flagged {group.get('id') or 'an issue'}; review is required")
    location = next((f['at'] for f in component.get('top_findings', [])
                     if f.get('id') == group.get('id')
                     and f.get('severity') == group.get('severity') and f.get('at')), None)
    n = group.get('count', 1)
    return (f"{group.get('severity', 'UNKNOWN').title()} · {meaning} "
            f"({n} {'place' if n == 1 else 'places'}) · {location or 'Location not reported'}")


def card_model(review):
    """Validate display data, not provenance or human approval.

    Preserve Claude's GO/Medium distinction. This function never authorizes
    install_safe; its eligibility gate remains stricter than the display badge.
    """
    validate(review)
    verdict, total, rows = 'go', 0, []
    if review.get('install_eligible') is not True:
        verdict = 'no'
    for component in review['components']:
        risk = component['evidence']['risk']
        groups = component.get('groups', [])
        if not isinstance(groups, list):
            raise ValueError('Expected finding groups')
        count = 0
        levels = [risk.get('max_issue_severity', 'LOW')]
        for group in groups:
            if not isinstance(group, dict):
                raise ValueError('Expected a finding object')
            n = group.get('count', 1)
            if type(n) is not int or n < 1:
                raise ValueError('Finding count must be a positive integer')
            count += n
            levels.append(group.get('severity', 'UNKNOWN'))
        highest = max(levels, key=lambda s: SEVERITY.get(s, -1))
        gaps = risk.get('coverage_gaps', [])
        if not isinstance(gaps, list):
            raise ValueError('Expected coverage gaps')
        fatal = any(not isinstance(g, dict) or g.get('fatal') for g in gaps)
        if (component.get('error') or risk.get('severity') in ('HIGH', 'CRITICAL')
                or highest in ('HIGH', 'CRITICAL')
                or risk.get('recommendation') == 'DO_NOT_INSTALL'
                or risk.get('is_complete') is False):
            verdict = 'no'
        elif not (risk.get('severity') == 'LOW'
                  and risk.get('recommendation') == 'SAFE'
                  and all(s in SEVERITY for s in levels)
                  and risk.get('is_complete') is True
                  and risk.get('coverage_percent') == 100 and not fatal):
            if verdict != 'no':
                verdict = 'your-call'
        count = sum(g.get('count', 1) for g in visible_groups(component))
        rows.append((component, highest, count))
        total += count
    return verdict, total, rows


def render_markdown(review, summaries=None, notes=None, *, mobile=False):
    """Render one native-text card. Only fixed labels use math formatting."""
    verdict, total, rows = card_model(review)
    summaries, notes = summaries or {}, notes or {}
    colors = {'HIGH': 'FF7979', 'MEDIUM': 'E1D665', 'LOW': '65BD75',
              'NONE': '65BD75', 'CRITICAL': 'CB91FF'}

    def plain(value):
        # Scanner strings must never create links, new rows, math or controls.
        line = ' '.join(str(value).split())
        return re.sub(r'([\\*_\x60\[\]<>|$&~])', r'\\\1', line)

    def severity(level):
        # Mobile supports single-word labels but can expose TeX in table cells.
        if level not in colors:
            return 'Unknown'
        return r'\(\color{#%s}{\textbf{%s}}\)' % (colors[level], level.title())

    badge, headline, advice = {
        'go': ('🟢 GO', 'Low risk. No high-risk findings.',
               'Install after any required approval.'),
        'your-call': ('🟡 YOUR CALL', 'Caution — Review the findings before installing.',
                      'Install only if you trust the source and accept the findings.'),
        'no': ("⛔ DON'T INSTALL", "High-risk or unchecked items need review.",
               "Don't install until you have checked the flagged items.")
    }[verdict]
    if review.get('install_eligible') is not True:
        advice = 'Installation unavailable. Resolve the review issue first.'
    count = len(rows)
    totals = f"{count} skill{'s' if count != 1 else ''} · {total} flagged"
    if mobile:
        right = f'**{badge}**'
        body = [f'{totals}  \n**{headline}**']
    else:
        color = {'go': '65BD75', 'your-call': 'E1D665', 'no': 'FF7979'}[verdict]
        label = r"\(\color{#%s}{\small\textbf{%s}}\)" % (color, badge.split(' ', 1)[1])
        if verdict == 'no' and any(h in ('HIGH', 'CRITICAL') for _, h, _ in rows):
            headline = "Don't install: high-risk findings detected."
            if review.get('install_eligible') is True:
                advice = "Don't install until you have checked the high-risk findings."
        right = f'**{totals}**　{label}'
        body = [r"\(\color{#%s}{\textbf{%s}}\)" % (color, headline)]
    for component, highest, _ in rows:
        name = component['name']
        risk = component['evidence']['risk']
        groups = visible_groups(component)
        counts = {}
        for group in groups:
            level = group.get('severity', 'UNKNOWN')
            counts[level] = counts.get(level, 0) + group.get('count', 1)
        levels = sorted(counts, key=lambda key: SEVERITY.get(key, -1), reverse=True)
        marker = '▪' if mobile else (
            r'\(\color{#%s}{\scriptsize\blacksquare}\)' % colors.get(highest, 'BDBDBD'))
        flags = '　'.join(f'{severity(k)} · {counts[k]} flagged' for k in levels)
        own = summaries.get(name)
        about = short_text(own or component.get('about') or 'Not supplied', 300)
        source = 'Codex' if own else 'SKILL.md'
        title = f"{marker} **{plain(name)}**"
        flags = flags or 'No grouped findings'
        lines = [title, flags] if mobile else [f'{title}　{flags}']
        lines.append(f'**What it does ({source})** — {plain(about)}')
        for group in groups:
            _, _, detail = finding_text(component, group).partition(' · ')
            meaning, _, at = detail.rpartition(' · ')
            location = chr(96) + at + chr(96) if re.fullmatch(r'[\w./:-]+', at) else plain(at)
            lines.append(f"• {severity(group.get('severity'))} · {plain(meaning)} · {location}")
        coverage = risk.get('coverage_percent')
        percent = f'{coverage:g}%' if type(coverage) in (int, float) else 'unknown'
        files = component.get('file_count')
        file_text = f"{files} file{'s' if files != 1 else ''}" if type(files) is int else 'File count unknown'
        gaps = risk.get('coverage_gaps')
        status = 'No gaps' if gaps == [] and risk.get('is_complete') is True and coverage == 100 else 'Check coverage'
        rating = ' · '.join(plain(risk[k]) for k in ('severity', 'score', 'recommendation') if k in risk)
        scan = f'SkillSpector {rating}'
        coverage_line = f'Coverage {percent} · {file_text} · {status}'
        if mobile:
            lines.extend([f'*{scan}*', f'*{coverage_line}*'])
        else:
            lines.append(f'*{coverage_line}　·　{scan}*')
        if notes.get(name):
            lines.append(f"*Codex's take — {plain(short_text(notes[name], 99))}*")
        body.append('  \n'.join(lines))
    body.append(f'**Recommendation — {advice}**')
    separator = '\n\n' if mobile else '  \n'
    out = [f"| 🔸 **Skill install** | {right} |", '|:---|---:|', '', separator.join(body)]
    return '\n'.join('> ' + line if line else '>' for line in '\n'.join(out).splitlines()) + '\n'


def render_fragment(review, summaries=None, notes=None):
    """Return a script-free inline card from the supplied tool result.

    Caller must preserve the actual tool result. Shape validation and escaping
    cannot authenticate caller-provided JSON or attest that the host displayed it.
    """
    verdict, total, rows = card_model(review)
    summaries, notes = summaries or {}, notes or {}
    root = 'codex-review-' + review['review_id'][:16]
    badge = {'go': 'GO', 'your-call': 'YOUR CALL', 'no': "DON'T INSTALL"}[verdict]
    headline = {
        'go': f"Go: low risk. {total} thing{'s' if total != 1 else ''} flagged, none high-risk.",
        'your-call': 'Your call: something here needs a look before you decide.',
        'no': "Don't install: the scanner found high-risk or unchecked parts.",
    }[verdict]
    recommendation = {
        'go': 'Recommendation: install. Nothing high-risk was found; the flagged items are cautions to be aware of.',
        'your-call': 'Recommendation: read the flagged items first, and install only if you trust the source.',
        'no': "Recommendation: don't install unless you have checked the high-risk parts yourself.",
    }[verdict]
    out = [f'<section id="{root}" class="review {verdict}" aria-label="Skill installation review">',
           '<div class="heading"><strong><span class="accent">◆</span> skill install</strong>',
           f'<span class="count">{len(rows)} skill{"s" if len(rows) != 1 else ""} · {total} flagged <b class="badge">{badge}</b></span></div>',
           f'<div class="headline">{escape(headline)}</div>']
    for component, highest, count in rows:
        name = component['name']
        color = 'low' if highest == 'NONE' else highest.lower() if highest in SEVERITY else 'unknown'
        out.append(f'<div class="skill"><span class="{color}">■</span> <strong>{escape(name)}</strong> <span class="severity {color}">{escape(highest.title())}</span><span class="muted"> · {count} flagged</span></div>')
        own = summaries.get(name)
        label = 'What it does (Codex):' if own else 'What it does (from its SKILL.md):'
        about = short_text(own or component.get('about') or 'Not supplied', 300)
        out.append(f'<div class="indent"><strong>{escape(label)}</strong> {escape(about)}</div>')
        for group in visible_groups(component):
            out.append(f'<div class="finding">• {escape(finding_text(component, group))}</div>')
        if not visible_groups(component):
            out.append('<div class="finding">No findings</div>')
        risk = component['evidence']['risk']
        coverage = risk.get('coverage_percent', 'Unknown')
        if isinstance(coverage, (int, float)):
            coverage = f'{coverage:g}'
        files = component.get('file_count')
        if files is None:
            files = len(component['evidence']['files']) if isinstance(component['evidence'].get('files'), dict) else 'Unknown'
        out.append(f'<div class="indent muted">Coverage {escape(str(coverage))}% · {escape(str(files))} {"file" if files == 1 else "files"}</div>')
        if notes.get(name):
            out.append(f'<div class="take">Codex\'s take: {escape(short_text(notes[name], 99))}</div>')
    out.append(f'<div class="recommendation">{escape(recommendation)}</div>')
    out.append('</section>')
    css = '''ROOT{background:#242423;color:#d4d4d4;border-radius:12px;padding:16px;font:14px/21px Arial,Helvetica,sans-serif;overflow-wrap:anywhere}
ROOT *{box-sizing:border-box} ROOT .heading{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:4px 12px}
ROOT .count{display:flex;align-items:center;gap:6px;flex-wrap:wrap;color:#b5b5b1} ROOT .badge{padding:1px 5px;font-size:12px;line-height:19px;color:#171717;background:var(--verdict)}
ROOT.go{--verdict:#65bd75} ROOT.your-call{--verdict:#e1d665} ROOT.no{--verdict:#f17979}
ROOT .headline{color:var(--verdict);font-weight:600} ROOT .accent{color:#d87956}
ROOT .low{color:#65bd75} ROOT .medium{color:#e1d665} ROOT .high,ROOT .critical{color:#f17979} ROOT .unknown{color:#b5b5b1}
ROOT .severity{margin-left:12px} ROOT .muted,ROOT .finding,ROOT .take{color:#b5b5b1}
ROOT .indent,ROOT .finding,ROOT .take{padding-left:8px} ROOT .take{font-style:italic} ROOT .recommendation{font-weight:600}
ROOT .skill:not(:first-of-type){margin-top:2px}'''
    return '\n'.join(out) + '\n<style>' + css.replace('ROOT', '#' + root) + '</style>\n'


def render_html(review, summaries=None, notes=None):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">'
            '<title>Codex skill review</title></head><body>'
            + render_fragment(review, summaries, notes) + '</body></html>\n')


def render_png(review, output, summaries=None, notes=None):
    from PIL import Image, ImageDraw, ImageFont
    regular_candidates = [Path('C:/Windows/Fonts/segoeui.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    bold_candidates = [Path('C:/Windows/Fonts/seguisb.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
    def font(size, bold=False):
        path = next((p for p in (bold_candidates if bold else regular_candidates) if p.exists()), None)
        return ImageFont.truetype(str(path), size) if path else ImageFont.load_default(size=size)
    width, inset = 1100, 54
    styles = {'title': (34, True, '#f1f1f2'), 'status': (21, True, '#f5c776'),
              'skill': (29, True, '#f1f1f2'), 'risk': (20, False, '#d6d6dc'),
              'finding': (23, False, '#f3d6a5'), 'take': (23, False, '#bdd3dd'),
              'identity': (18, False, '#b0b0bb'), 'footer': (20, False, '#b0b0bb')}
    prepared, y = [], 44
    for kind, text in blocks(review, summaries, notes):
        size, bold, color = styles.get(kind, (23, False, '#e0e0e6'))
        face = font(size, bold)
        words, wrapped, line = text.split(), [], ''
        for word in words:
            if face.getlength(word) > width - 2 * inset:
                pieces, piece = [], ''
                for char in word:
                    if face.getlength(piece + char) > width - 2 * inset:
                        pieces.append(piece)
                        piece = ''
                    piece += char
                if piece:
                    pieces.append(piece)
            else:
                pieces = [word]
            for piece in pieces:
                candidate = (line + ' ' + piece).strip()
                if line and face.getlength(candidate) > width - 2 * inset:
                    wrapped.append(line)
                    line = piece
                else:
                    line = candidate
        if line:
            wrapped.append(line)
        y += 16 if kind in ('skill', 'recommendation') else 8
        for line in wrapped:
            prepared.append((inset, y, line, face, color))
            y += size + 12
        y += 8
    image = Image.new('RGB', (width, y + 34), '#17181c')
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((12, 12, width - 13, y + 21), radius=24, outline='#45464e', width=2)
    for x, top, line, face, color in prepared:
        draw.text((x, top), line, font=face, fill=color)
    image.save(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', required=True, type=Path, help='Exact review_skill JSON result')
    parser.add_argument('--notes', type=Path, help='JSON with summaries and notes dictionaries keyed by skill name')
    parser.add_argument('--output', required=True, type=Path, help='Local .md card or .html/.png export outside active skill paths')
    parser.add_argument('--fragment', action='store_true', help='Emit inline HTML for the Codex visualization surface')
    parser.add_argument('--mobile', action='store_true', help='Use phone-friendly Markdown')
    args = parser.parse_args()
    if args.mobile and args.output.suffix.lower() != '.md':
        parser.error('--mobile requires .md output')
    review = json.loads(args.review.read_text(encoding='utf-8'))
    notes = json.loads(args.notes.read_text(encoding='utf-8')) if args.notes else {}
    if args.fragment and args.output.suffix.lower() != '.html':
        parser.error('--fragment requires .html output')
    if args.output.suffix.lower() == '.md':
        args.output.write_text(render_markdown(review, notes.get('summaries'), notes.get('notes'),
                                               mobile=args.mobile), encoding='utf-8')
    elif args.output.suffix.lower() == '.png':
        render_png(review, args.output, notes.get('summaries'), notes.get('notes'))
    elif args.output.suffix.lower() == '.html':
        renderer = render_fragment if args.fragment else render_html
        args.output.write_text(renderer(review, notes.get('summaries'), notes.get('notes')), encoding='utf-8')
    else:
        parser.error('Output must be .md, .html or .png')
    print(args.output.resolve())


if __name__ == '__main__':
    main()
