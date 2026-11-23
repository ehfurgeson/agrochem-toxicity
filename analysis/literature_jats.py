"""Preserve primary JATS tables and methods as reviewable, unverified evidence."""

import csv
import re
from io import StringIO

METHODS = re.compile(r'\b(?:materials and methods|experimental(?: section| procedures)?|methods|methodology)\b', re.IGNORECASE)
PLANT = re.compile(r'\b(?:radish|cress|raphanus|lepidium|lettuce|lactuca|seedling|radicle|germination|root length|root growth|phytotoxic)', re.IGNORECASE)
RESPONSE = re.compile(
    r'\b(?:radicle|radical elongation|germinat\w*|root (?:length|growth|elongation)|seedling)\b',
    re.IGNORECASE,
)
CONTROL = re.compile(r'\b(?:control|untreated|vehicle|mock)\b', re.IGNORECASE)
XLINK = '{http://www.w3.org/1999/xlink}href'


def _text(node):
    return ' '.join(''.join(node.itertext()).split()) if node is not None else ''


def _tables(article):
    tables = []
    wrappers = (article.findall('./body//table-wrap') + article.findall('./floats-group//table-wrap')
                + article.findall('./back/app-group//table-wrap') + article.findall('./back/app//table-wrap'))
    for number, wrapper in enumerate(wrappers, 1):
        locator = wrapper.get('id') or f'body/table-wrap[{number}]'
        table = wrapper.find('table')
        if table is None:
            table = wrapper.find('alternatives/table')
        caption = _text(wrapper.find('caption'))
        chunks = []
        if table is not None:
            for group in list(table):
                if group.tag in {'thead', 'tbody', 'tfoot'}:
                    chunks.extend((group.tag, row) for row in group.findall('tr'))
                elif group.tag == 'tr':
                    chunks.append(('table', group))
        rows = []
        for row_number, (group, row) in enumerate(chunks, 1):
            cells = [{'locator': f'{locator}/{group}/row[{row_number}]/cell[{i}]',
                      'text': _text(cell), 'kind': cell.tag, 'rowspan': cell.get('rowspan', '1'),
                      'colspan': cell.get('colspan', '1'), 'id': cell.get('id'),
                      'references': [xref.get('rid') for xref in cell.findall('.//xref')]}
                     for i, cell in enumerate(row, 1) if cell.tag in {'th', 'td'}]
            rows.append({'group': group, 'number': row_number, 'cells': cells})
        headers = [cell['text'] for row in rows if row['group'] == 'thead' for cell in row['cells']]
        label = _text(wrapper.find('label'))
        relevant = bool(RESPONSE.search(' '.join([label, caption, *headers])))
        tables.append({
            'locator': locator, 'label': label, 'caption': caption, 'rows': rows,
            'footnotes': _text(wrapper.find('table-wrap-foot')),
            'status': 'native_grid_preserved' if rows else 'image_or_unsupported_layout',
            'plant_response_candidate': relevant,
            'control_mentioned': any(CONTROL.search(cell['text']) for row in rows for cell in row['cells']),
        })
    return tables


def extract(article, publication_id, snapshot_sha256):
    body = article.find('body')
    methods = []
    for index, section in enumerate(body.iter('sec'), 1):
        title = _text(section.find('title'))
        if (section.get('sec-type', '').lower() in {'methods', 'materials|methods', 'materials-methods'}
                or METHODS.search(title)):
            paragraphs = [_text(node) for node in section.iter('p')]
            methods.append({'locator': section.get('id') or f'body/sec[{index}]',
                            'heading': title, 'paragraphs': paragraphs})
    tables = _tables(article)
    candidates = [t for t in tables if t['plant_response_candidate']]
    figures = article.findall('./body//fig') + article.findall('./floats-group//fig')
    linked_figures = [{'locator': node.get('id'), 'caption': _text(node.find('caption'))}
                      for node in figures if RESPONSE.search(_text(node.find('caption')))]
    related = [{'type': node.get('related-article-type'), 'locator': node.get(XLINK)}
               for node in article.findall('./front/article-meta/related-article')]
    supplements = [{'locator': node.get('id'), 'caption': _text(node.find('caption')),
                    'hrefs': [item.get(XLINK) for item in node.iter() if item.get(XLINK)]}
                   for node in article.iter('supplementary-material')]
    relevant = bool(PLANT.search(_text(body)))
    if not relevant:
        status = 'outside_plant_scope'
    elif not candidates:
        status = 'no_candidate_response_table'
    elif not methods or not any(t['rows'] for t in candidates):
        status = 'incomplete_table_or_methods'
    else:
        status = 'needs_scientific_review'
    return {'publication_id': publication_id, 'snapshot_sha256': snapshot_sha256, 'status': status,
            'methods': methods, 'tables': tables, 'figures_for_review': linked_figures,
            'related_publications': related, 'supplements_for_review': supplements,
            'candidate_table_count': len(candidates)}


def tabular_supplement(payload, href, snapshot_sha256):
    """Preserve source rows without assigning headers, endpoints, or missing-value semantics."""
    text = payload.decode('utf-8-sig')
    lower = href.lower()
    if lower.endswith('.txt'):
        widths = [row.count('\t') for row in text.splitlines() if row.strip()]
        if len(widths) < 2 or not widths[0] or len(set(widths)) != 1:
            return {'locator': href, 'rows': [], 'snapshot_sha256': snapshot_sha256,
                    'status': 'plain_text_needs_review'}
    delimiter = '\t' if lower.endswith(('.tsv', '.txt')) else ','
    rows = []
    for number, row in enumerate(csv.reader(
        StringIO(text, newline = ''), delimiter = delimiter, strict = True,
    ), 1):
        cells = [{'locator': f'{href}/row[{number}]/cell[{i}]', 'text': value, 'kind': 'td',
                  'rowspan': '1', 'colspan': '1', 'id': None, 'references': []}
                 for i, value in enumerate(row, 1)]
        rows.append({'group': 'table', 'number': number, 'cells': cells})
    return {'locator': href, 'rows': rows, 'snapshot_sha256': snapshot_sha256,
            'status': 'native_grid_preserved' if rows else 'empty_supplement'}
