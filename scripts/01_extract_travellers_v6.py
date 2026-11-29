import csv
import re
from pathlib import Path
import pymupdf

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = next(BASE_DIR.glob('A Dictionary of British and Irish Travellers*.pdf'))
FIRST_PAGE = 61
LAST_PAGE = 1098
OUTPUT = BASE_DIR / 'outputs' / 'travellers_full_v6.csv'

YEAR = re.compile(r'^\s*(\??\s*(?:c\.\s*)?[-–—]?\s*1[78]\d{2}(?:\s*[-–—]\s*\d{1,4})?\??)\s*')
SURNAME = re.compile(r"^([A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ'’ -]{2,}?)(?=,|\s*\(|\s*$)")
NAME = re.compile(r"^(?:[A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ0-9'’.\-]*|\d+(?:TH|ND|RD|ST))(?:[ ,]+(?:[A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ0-9'’.\-]*|\d+(?:TH|ND|RD|ST)))*")

def lines_on_page(page):
    columns = [[], []]
    for block in page.get_text('dict', flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks']:
        for line in block.get('lines', []):
            x, y, _, bottom = line['bbox']
            spans = line['spans']
            text = ' '.join(''.join(s['text'] for s in spans).split())
            if not text or y < 55 or y > page.rect.height - 40:
                continue
            n = sum(len(s['text']) for s in spans)
            italic = sum(len(s['text']) for s in spans if 'italic' in s['font'].lower()) / max(n, 1)
            size = sum(len(s['text'])*s['size'] for s in spans)/max(n,1)
            columns[int(x >= page.rect.width/2)].append((y,x,text,italic,size))
    for column in columns:
        column.sort()
        body = [x for y,x,t,i,s in column if 7.5 <= s <= 10]
        if not body: continue
        margin = sorted(body)[len(body)//4]
        previous = None
        for y,x,text,italic,size in column:
            gap = y-previous if previous is not None else 99
            previous = y
            yield text, italic, size, gap, abs(x-margin)<4

def normalize_name(text):
    return re.sub(r"\b(?:hon|mrs|mr|lady|ldy|capt|maj|sir|rev|col|gen|dr|lt)\b", lambda m: m.group().upper(), text, flags=re.I)


def normalize_year(text):
    # Repair OCR spaces only in the leading year, not in the itinerary.
    return re.sub(r"^(\s*\??\s*(?:c\.\s*)?[-–—]?\s*)(1\s*[78]\s*\d\s*\d)(?=\s*[-–—?]|\s|$)", lambda m: m.group(1) + re.sub(r"\s+", "", m.group(2)), text)


def extract():
    rows = []
    current = None
    collecting = False
    with pymupdf.open(PDF_PATH) as pdf:
        for p in range(FIRST_PAGE-1, min(LAST_PAGE,len(pdf))):
            for text, italic, size, gap, aligned in lines_on_page(pdf[p]):
                h = SURNAME.match(text)
                if h and aligned and gap >= 16 and 7.5 <= size <= 10 and italic < .3:
                    surname = h.group(1).strip()
                    rest = text[h.end():].lstrip(' ,')
                    name = NAME.match(normalize_name(rest))
                    current = {'surname':surname,'name':name.group().strip(' ,') if name else '', 'dates':[], 'trips':[], 'volume_page':p+1-60}
                    rows.append(current)
                    collecting = False
                    continue
                if current is None: continue
                text = normalize_year(text)
                date = YEAR.match(text)
                # A year followed by a closing parenthesis can be a wrapped
                # date within a place description, not a new trip.
                if date and collecting and text[date.end():].startswith(')'):
                    current['trips'][-1] += ' ' + text
                    continue
                if date and italic >= .28 and size >= 7.5:
                    current['dates'].append(date.group(1))
                    current['trips'].append(text[date.end():])
                    collecting = True
                elif collecting and italic >= .65 and size >= 7.5 and gap < 11.5:
                    current['trips'][-1] += ' ' + text
                else:
                    collecting = False
    return rows

if __name__ == '__main__':
    rows = extract()
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['surname','name','italy_dates','itinerary','volume_page'])
        for r in rows:
            w.writerow([r['surname'],r['name'],' | '.join(r['dates']),' | '.join(r['trips']),r['volume_page']])
    print(f'{len(rows)} entries; {sum(bool(r["dates"]) for r in rows)} with itinerary. {OUTPUT}')
