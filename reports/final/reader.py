"""Check the frozen PDF inventory or build a bookmarked reading copy."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REV = '8e1b74d7c09f4d50015680f7dfdf053891f7341e'
PREFIX = f'https://github.com/iH-3/Sum-of-Subset/blob/{REV}/'
GROUPS = {
    'A': '初等方法与上界 115',
    'B': '从 115 到 88',
    'C': '修订采用稿与上界 81',
    'D': '一般上界 80 与有限证书',
    'E': '共同整数格与上界 76',
    'F': '从 76 到精确值 71',
}
FRONT = 16


def inventory():
    with (HERE / 'catalogue.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 54 or len({r['path'] for r in rows}) != 54:
        raise ValueError('Expected the 54 distinct PDFs at ' + REV)
    if [r['id'] for r in rows] != [f'{g}{i:02}' for g, n in zip('ABCDEFGH', (2, 15, 7, 2, 5, 7, 2, 14))
                                 for i in range(1, n+1)]:
        raise ValueError('Missing or unordered chapter')
    for row in rows:
        path = ROOT / row['path']
        if not path.resolve().is_relative_to(ROOT) or path.suffix != '.pdf':
            raise ValueError(path)
        if sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError(f'PDF changed since {REV}: {path}')
        if row['id'][0] in GROUPS:
            if not 1 <= int(row['first']) <= int(row['last']) <= int(row['pages']):
                raise ValueError('Bad page range for ' + row['id'])
        elif row['first'] or row['last']:
            raise ValueError('Unexpected appendix ' + row['id'])
    return rows


def chapters(rows):
    start = FRONT
    for row in rows:
        if row['first']:
            first, last = int(row['first'])-1, int(row['last'])
            yield row, first, last, start
            start += last-first


def build(rows, output):
    # The proof and its tests do not depend on this optional PDF package.
    import pymupdf as pdf

    if output.suffix.lower() != '.pdf' or output.exists():
        raise ValueError('Choose a new .pdf file for the reading copy')
    book = pdf.open()
    toc = [[1, '结题报告', 1]]
    offsets = {r['path']: start for r, _, _, start in chapters(rows)}
    sources = [('report.pdf', HERE / 'report.pdf', 0, FRONT, FRONT)]
    group = None
    for r, first, last, start in chapters(rows):
        key = r['id'][0]
        if key != group:
            toc.append([1, f'{key}   {GROUPS[key]}', start+1])
            group = key
        toc.append([2, f"{r['id']}   {r['title']}", start+1])
        sources.append((r['path'], ROOT / r['path'], first, last, int(r['pages'])))
    # Original articles reuse names such as "section.1". Resolve each named
    # destination inside its own source before rebuilding the links.
    links = []
    for path, filename, first, last, expected in sources:
        with pdf.open(filename) as src:
            if len(src) != expected:
                raise ValueError('Page count mismatch in ' + path)
            offset = len(book)-first
            if path == 'report.pdf':
                toc[1:1] = [[2, title, p] for level, title, p in src.get_toc() if level == 1]
            book.insert_pdf(src, from_page=first, to_page=last-1, links=False)
            for i in range(first, last):
                for link in src[i].get_links():
                    dest = link.get('page', -1)
                    url = link.get('uri', '')
                    target = {'from': link['from']}
                    if url.startswith(PREFIX) and url[len(PREFIX):] in offsets:
                        target.update(kind=pdf.LINK_GOTO, page=offsets[url[len(PREFIX):]])
                    elif url:
                        target.update(kind=pdf.LINK_URI, uri=url)
                    elif first <= dest < last:
                        point = link.get('to')
                        if point is not None and link['kind'] == pdf.LINK_NAMED:
                            point = point * src[dest].transformation_matrix
                        target.update(kind=pdf.LINK_GOTO, page=dest+offset)
                        if point is not None:
                            target['to'] = point
                    elif path != 'report.pdf':
                        # A reference outside the excerpt needs its full original.
                        target.update(kind=pdf.LINK_URI, uri=PREFIX + path)
                    else:
                        raise ValueError(f'Unresolved report link on page {i+1}')
                    links.append((i+offset, target))
    for page, link in links:
        book[page].insert_link(link)
    book.set_toc(toc, collapse=1)
    book.set_metadata({'title': '子集和包含于四重和集 · 结题报告与证明选编',
                       'author': 'Sum-of-Subset', 'subject': REV})
    book.set_pagemode('UseOutlines')
    book.save(output, garbage=3, deflate=True)
    book.close()
    with pdf.open(output) as result:
        if len(result) != 367 or result.get_toc() != toc:
            raise ValueError('Unexpected pagination or outline')
        actual = [(i, x.get('page'), x.get('uri')) for i, p in enumerate(result)
                  for x in p.get_links()]
        if actual != [(i, x.get('page'), x.get('uri')) for i, x in links]:
            raise ValueError('Link targets changed')
        print(f'{len(result)} pages, {len(toc)} bookmarks, {len(links)} links')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', nargs='?', type=Path, help='new output file, requires PyMuPDF')
    args = parser.parse_args()
    entries = inventory()
    print(f'{len(entries)} original PDFs verified, {len(list(chapters(entries)))} selected')
    if args.output:
        build(entries, args.output)
