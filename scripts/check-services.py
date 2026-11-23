#!/usr/bin/env python3
"""Check catalogue content, localization, cross-area sharing and homepage links."""
import json
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Catalogue(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.keys, self.quotes, self.tables, self.cards = set(), [], 0, []
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tables += tag == 'table'
        if attrs.get('data-i18n'):
            self.keys.add(attrs['data-i18n'])
        for mapping in attrs.get('data-i18n-attr', '').split(';'):
            if ':' in mapping:
                self.keys.add(mapping.split(':', 1)[1])
        if attrs.get('data-quote-service'):
            self.quotes.append((attrs['data-quote-area'], attrs['data-quote-service']))
            assert attrs.get('href', '').startswith('mailto:contact@aidbio.org?subject=')
        if attrs.get('data-i18n') == 'services.catalogue':
            self.cards.append(attrs['href'])


def check():
    data = json.loads((ROOT / 'assets/data/services.json').read_text())
    records = {r['id']: r for r in data['services']}
    assert len(records) == len(data['services']) == 33
    shared = {sid for sid, r in records.items() if r['area'] == 'shared'}
    assert len(shared) == 13
    assert set(data['areas']['field']) & set(data['areas']['lab']) == shared
    for area, count in [('field', 21), ('lab', 25)]:
        ids = data['areas'][area]
        assert len(set(ids)) == len(ids) == count
        assert set(ids) == {sid for sid, r in records.items() if r['area'] in (area, 'shared')}
        assert sum(records[sid]['billing'] == 'hourly' for sid in ids) == 5
    page = Catalogue((ROOT / 'services.html').read_text())
    assert page.tables == 2
    assert set(page.quotes) == {(area, sid) for area, ids in data['areas'].items() for sid in ids}
    assert len(page.quotes) == 46
    base = json.loads((ROOT / 'assets/i18n/home.js').read_text().removeprefix('window.AIDBIO_STRINGS = ').rstrip(';\n'))
    # Read the actual generated dictionary, independently of the generator.
    generated = (ROOT / 'assets/i18n/services.js').read_text().split('var copy = ', 1)[1].split(';\n  Object.keys', 1)[0]
    copy = json.loads(generated)
    assert copy['en'].keys() == copy['pt'].keys()
    for lang in ('en', 'pt'):
        assert not page.keys - (base[lang].keys() | copy[lang].keys())
        for sid, r in records.items():
            for field in ('name', 'description'):
                assert copy[lang][f'service.{sid}.{field}'] == r[field][lang]
            for currency in ('brl', 'usd'):
                price = copy[lang][f'price.{sid}.{currency}']
                if r[currency] is None:
                    assert price == copy[lang]['pricing.onrequest']
                else:
                    assert int(''.join(c for c in price if c.isdigit())) == r[currency]
    homepage_source = (ROOT / 'index.html').read_text()
    home = Catalogue(homepage_source)
    assert home.cards == ['services.html']
    assert 'service-strip-wrap' not in homepage_source
    assert 'service-catalogue-link' not in homepage_source
    assert 'pricing-capabilities' not in (ROOT / 'services.html').read_text()
    assert 'R$' not in homepage_source and 'US$' not in homepage_source
    print('Catalogue: 33 records, 46 rows, two tables, shared entries, EN/PT, prices and homepage links pass.')


if __name__ == '__main__':
    check()
