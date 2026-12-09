#!/usr/bin/env python3
"""Generate static catalogue and its EN/PT dictionary from services.json."""
import argparse
import json
import runpy
from html import escape
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'assets/data/services.json').read_text())
COPY = DATA['copy']
RECORDS = {r['id']: r for r in DATA['services']}
assert len(RECORDS) == 33
assert len(DATA['areas']['field']) == 21 and len(DATA['areas']['lab']) == 25
assert COPY['en'].keys() == COPY['pt'].keys()
for r in RECORDS.values():
    assert r['name'].keys() == r['description'].keys() == {'en', 'pt'}
    assert r['billing'] in ('from', 'hourly', 'quote')
    assert (r['brl'] is None and r['usd'] is None) if r['billing'] == 'quote' else (r['brl'] > 0 and r['usd'] > 0)
    for lang in ('en', 'pt'):
        COPY[lang]['service.' + r['id'] + '.name'] = r['name'][lang]
        COPY[lang]['service.' + r['id'] + '.description'] = r['description'][lang]


def text(key, tag='span', attrs=''):
    return f'<{tag} data-i18n="{key}" {attrs}>{escape(COPY["en"][key])}</{tag}>'


def money(value, currency, lang):
    if value is None:
        return COPY[lang]['pricing.onrequest']
    # Explicit independent price lists; locale formatting, no exchange rates.
    amount = f'{value:,}'.replace(',', '.' if lang == 'pt' else ',')
    return ('R$' if currency == 'brl' else 'US$') + '\u00a0' + amount


def row(r, area):
    prefix = f'{area}-{r["id"]}'
    name = 'service.' + r['id'] + '.name'
    desc = 'service.' + r['id'] + '.description'
    quote_key = 'service.' + r['id'] + '.quote'
    for lang in ('en', 'pt'):
        COPY[lang][quote_key] = COPY[lang]['pricing.request'] + ' — ' + r['name'][lang]
    fallback = 'mailto:contact@aidbio.org?' + urlencode({
        'subject': 'Quote request — ' + r['name']['en'],
        'body': 'Service: ' + r['name']['en'] + '\n\nResearch objective:\nStudy design and available inputs:\nExpected deliverable:\nTimeline:\n' + ('Sites, seasons, outcomes and weather or sensor data:' if area == 'field' else 'Organism, sample count and input format:')
    })
    quote_label = escape(COPY['en'][quote_key], quote=True)
    cells = [f'<th role="rowheader" scope="row" id="{prefix}">{text(name)}<a class="service-quote" href="{escape(fallback, quote=True)}" data-i18n-attr="aria-label:{quote_key}" aria-label="{quote_label}" data-quote-service="{r["id"]}" data-quote-area="{area}">{text("pricing.request")}</a></th>',
             f'<td>{text("pricing.deliverable", attrs="class=mobile-cell-label")}{text(desc)}</td>',
             f'<td>{text("pricing.billing", attrs="class=mobile-cell-label")}{text("pricing." + r["billing"])}</td>']
    for currency in ('brl', 'usd'):
        key = f'price.{r["id"]}.{currency}'
        for lang in ('en', 'pt'):
            COPY[lang][key] = money(r[currency], currency, lang)
        cells.append(f'<td class="price-cell">{text("pricing." + currency, attrs="class=mobile-cell-label")}{text(key)}</td>')
    return '<tr role="row">' + ''.join(cells).replace('<td', '<td role="cell"') + '</tr>'


def table(area):
    body = []
    group = None
    for sid in DATA['areas'][area]:
        r = RECORDS[sid]
        next_group = 'hours' if r['billing'] == 'hourly' else 'shared' if r['area'] == 'shared' else 'specific'
        if next_group != group and next_group != 'specific':
            body.append('<tr role="row" class="pricing-group"><th role="rowheader" colspan="5">' + text('pricing.' + next_group) + '</th></tr>')
        group = next_group
        body.append(row(r, area))
    headers = ''.join('<th role="columnheader" scope="col">' + text('pricing.' + key) + '</th>' for key in ('service', 'deliverable', 'billing', 'brl', 'usd'))
    rows = '\n'.join(body)
    return f'''<section class="section pricing-area" id="{area}" aria-labelledby="{area}-title">
<div class="section-head">{text('pricing.' + area, 'h2', f'class="h2" id="{area}-title"')}{text('pricing.' + area + '.intro', 'p', 'class="lead"')}</div>
<div class="pricing-area-actions"><a class="btn btn-primary" href="#contact" data-quote-area="{area}">{text('pricing.request')}</a><a href="#{'lab' if area == 'field' else 'field'}">{text('pricing.' + ('lablink' if area == 'field' else 'fieldlink'))}</a></div>
<table class="pricing-table" role="table"><caption class="sr-only">{text('pricing.' + area)}</caption><thead role="rowgroup"><tr role="row">{headers}</tr></thead><tbody role="rowgroup">
{rows}
</tbody></table>
<p class="note">{text('pricing.note')}</p><a href="#catalogue">{text('pricing.back')}</a></section>'''


field_table, lab_table = table('field'), table('lab')
main = f'''<main id="main">
<header class="page-head container">{text('pricing.eyebrow', attrs='class="eyebrow"')}{text('pricing.title','h1','class="h1"')}{text('pricing.intro','p','class="lead measure"')}</header>
<div class="container pricing-catalogue" id="catalogue">
<nav class="pricing-area-nav" aria-label="Service areas" data-i18n-attr="aria-label:pricing.back"><a class="btn btn-secondary" href="#field">{text('pricing.field')}</a><a class="btn btn-secondary" href="#lab">{text('pricing.lab')}</a></nav>
{ text('pricing.currencies','p','class="note"') }{text('pricing.note','p','class="pricing-note"')}
{field_table}{lab_table}
<section class="section pricing-scope">{text('pricing.scope.title','h2','class="h2"')}{''.join(text('pricing.scope.'+k,'p') for k in ('field','lab','shared'))}<a href="index.html#work">{text('pricing.examples')}</a></section>
<section class="section contact-card pricing-contact" id="contact">{text('pricing.contact.title','h2','class="h2"')}{text('pricing.contact.intro','p','class="lead"')}{text('pricing.contact.fields','p')}<p class="quote-selection" id="quoteSelection" role="status" hidden></p><a class="btn btn-primary" id="quoteEmail" href="mailto:contact@aidbio.org">{text('pricing.contact.email')}</a>{text('pricing.contact.fallback','p','class="note"')}<a href="index.html#contact">{text('pricing.contact.original')}</a></section>
</div></main>'''
page = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{COPY['en']['meta.title']}</title><meta name="description" content="{COPY['en']['meta.description']}">
<link rel="canonical" href="https://www.aidbio.org/services.html"><meta property="og:title" content="{COPY['en']['meta.title']}"><meta property="og:description" content="{COPY['en']['meta.description']}"><meta property="og:url" content="https://www.aidbio.org/services.html"><meta property="og:type" content="website"><meta property="og:site_name" content="AidBio"><meta property="og:image" content="https://www.aidbio.org/assets/img/og-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="AidBio logo with the line: Complex data? We translate!"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F8FAFC"><script src="assets/js/theme.js"></script>
<link rel="icon" href="assets/img/favicon.png"><link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="assets/css/aidbio.css?v=20261209-launch"><link rel="stylesheet" href="assets/css/services.css?v=20261123-services-v2">
</head><body class="site-refresh">
<!--chrome:header active="services" i18n="1"--><!--/chrome:header-->
{main}
<!--chrome:footer--><!--/chrome:footer-->
<script src="assets/i18n/home.js?v=20261123-services-v2"></script><script src="assets/i18n/services.js?v=20261123-services-v2"></script><script src="assets/js/services.js?v=20261123-services-v2"></script><script src="assets/js/app.js?v=20261123-services-v2"></script><script src="assets/js/i18n.js?v=20261123-services-v2"></script>
</body></html>'''
# Use the existing chrome renderer, keeping a single authority for header/footer.
chrome = runpy.run_path(str(ROOT / 'scripts/build-chrome.py'))
page = chrome['stamp'](page, str(ROOT / 'services.html'))
js = '/* Generated by scripts/build-services.py. Edit assets/data/services.json. */\n(function () {\n  var copy = ' + json.dumps(COPY, ensure_ascii=False, indent=2) + ';\n  Object.keys(copy).forEach(function (lang) { Object.assign(window.AIDBIO_STRINGS[lang], copy[lang]); });\n})();\n'
outputs = {ROOT/'services.html':page, ROOT/'assets/i18n/services.js':js}
check = argparse.ArgumentParser()
check.add_argument('--check', action='store_true')
args = check.parse_args()
for path, content in outputs.items():
    if args.check:
        assert path.exists() and path.read_text() == content, f'Stale catalogue: {path.name}'
    else:
        path.write_text(content)
print('Services catalogue current.' if args.check else 'Services catalogue generated.')
