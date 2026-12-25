import csv
import hashlib
import html
import json
import textwrap
from html.parser import HTMLParser
from pathlib import Path


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}
        self.title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title':
            self.title = True
        if tag == 'html' and a.get('lang'):
            self.fields['language'] = a['lang'][:80]
        if tag == 'meta':
            key = (a.get('name') or a.get('property') or '').lower()
            if key in ('description','keywords','og:title','og:description','og:site_name','og:type'):
                self.fields[key] = (a.get('content') or '')[:800]

    def handle_endtag(self, tag):
        if tag == 'title':
            self.title = False

    def handle_data(self, data):
        if self.title:
            self.fields['title'] = (self.fields.get('title','') + data)[:400]


def local(filename):
    path = Path(filename).expanduser()
    if not path.is_file():
        raise ValueError('Select a local file')
    with path.open('rb') as f:
        data = f.read(2000001)
    if len(data) > 2000000:
        raise ValueError('File exceeds 2 MB')
    row = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if path.suffix.lower() in ('.html','.htm'):
        parser = Metadata()
        parser.feed(data.decode('utf8','replace'))
        parser.close()
        row.update(parser.fields)
    return 'local', [row]


def export(record, path):
    rows = record if isinstance(record,list) else [record]
    ext = path.suffix.lower()
    if ext not in ('.json','.html','.csv','.pdf'):
        raise ValueError('Use .json .html .csv or .pdf')
    with path.open('xb') as f:
        if ext == '.pdf':
            from reportlab.pdfgen.canvas import Canvas
            pdf = Canvas(f)
            for r in rows:
                y = 0
                for line in json.dumps(r,indent=2).splitlines():
                    for part in textwrap.wrap(line,85):
                        if y < 45:
                            if y: pdf.showPage()
                            pdf.setFillColorRGB(.77,.04,.36)
                            pdf.drawString(36,805,'CLEVER GIRL  /  PUBLIC RECORDS')
                            pdf.setFillColorRGB(0,0,0)
                            pdf.setFont('Courier',10)
                            y = 772
                        pdf.drawString(36,y,part)
                        y -= 13
                pdf.showPage()
            pdf.save()
            return
        if ext == '.csv':
            from io import StringIO
            out = StringIO()
            writer = csv.writer(out)
            cols = list(dict.fromkeys(k for r in rows for k in r))
            writer.writerow(cols)
            for r in rows:
                for item in r.get('results') or [None]:
                    writer.writerow(json.dumps(item if k=='results' else r.get(k),ensure_ascii=False) for k in cols)
            text = out.getvalue()
        elif ext == '.html':
            text = '''<!doctype html><meta charset=utf-8><title>Clever Girl</title>
<style>body{background:#110d14;color:#ff70ac;margin:5% auto;width:90%;max-width:950px;font:16px system-ui}article{background:#221923;padding:20px;border-radius:16px;margin:20px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#faf0f5}h2{overflow-wrap:anywhere}</style><h1>CLEVER GIRL / PUBLIC RECORDS</h1>'''
            for r in rows:
                text += '<article><h2 dir=auto>'+html.escape(r.get('query',''))+'</h2><pre>'+html.escape(json.dumps(r,indent=2,ensure_ascii=False))+'</pre></article>'
        else:
            text = json.dumps(record,ensure_ascii=False,indent=2)
        f.write(text.encode())
