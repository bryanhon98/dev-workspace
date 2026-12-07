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


def render_html(review, summaries=None, notes=None):
    content = '\n'.join(f'<div class="{kind}">{escape(text)}</div>' for kind, text in blocks(review, summaries, notes))
    return '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'none'; base-uri 'none'; form-action 'none'">
<title>Codex skill review</title><style>
:root{color-scheme:light dark;font-family:system-ui,sans-serif;background:Canvas;color:CanvasText}
body{margin:0;padding:16px}.card{max-width:780px;margin:auto;border:1px solid GrayText;border-radius:18px;padding:24px;overflow-wrap:anywhere}
.title{font-size:24px;font-weight:650}.status{display:inline-block;background:#754b08;color:#fff3d4;border-radius:20px;padding:5px 12px;margin:12px 0}
.headline{margin:4px 0 20px}.skill{font-weight:650;font-size:20px;border-top:1px solid GrayText;padding-top:18px;margin-top:18px}
.risk,.identity,.footer{font-size:13px;margin:10px 0;line-height:1.5}.body,.finding,.take,.recommendation{margin:12px 0;line-height:1.6}
.finding{padding-left:14px;border-left:3px solid #ba7d28}.take{font-style:italic}.recommendation{font-weight:600}
details{margin-top:16px}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:13px}
@media(max-width:480px){body{padding:8px}.card{padding:16px}.title{font-size:21px}}
</style></head><body><main class="card" aria-label="Skill installation review">''' + content + '\n<details><summary>Original scanner summary</summary><pre>' + escape(review['summary']) + '</pre></details></main></body></html>\n'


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
    parser.add_argument('--output', required=True, type=Path, help='Local .html or .png file; never an active skill path')
    args = parser.parse_args()
    review = json.loads(args.review.read_text(encoding='utf-8'))
    notes = json.loads(args.notes.read_text(encoding='utf-8')) if args.notes else {}
    if args.output.suffix.lower() == '.png':
        render_png(review, args.output, notes.get('summaries'), notes.get('notes'))
    elif args.output.suffix.lower() == '.html':
        args.output.write_text(render_html(review, notes.get('summaries'), notes.get('notes')), encoding='utf-8')
    else:
        parser.error('Output must be .html or .png')
    print(args.output.resolve())


if __name__ == '__main__':
    main()
