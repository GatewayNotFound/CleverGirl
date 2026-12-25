import ipaddress as ip
import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent':'CleverGirl/2.0'}), timeout=12) as response:
        raw = response.read(5000001)
    if len(raw)>5000000:
        raise ValueError('Response too large')
    return json.loads(raw)


def directory(kind, value):
    if kind == 'domain':
        domain = value.rstrip('.').encode('idna').decode().lower()
        labels = domain.split('.')
        if len(labels)<2 or len(domain)>253 or not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', s) for s in labels) or labels[-1].isdigit():
            raise ValueError('Enter a domain without scheme or path')
        return 'dns', labels[-1]
    if kind == 'asn':
        number = int(value.upper().removeprefix('AS'))
        if not 0<number<2**32:
            raise ValueError('Invalid ASN')
        return 'asn', number
    address = ip.ip_address(value)
    if '%' in value or not address.is_global or address.is_multicast:
        raise ValueError('Expected a public unicast IP')
    return f'ipv{address.version}', address


def match(db, key, entry):
    if db == 'dns':
        return int(key == entry.lower())
    if db == 'asn':
        ends = entry.split('-')
        return int(int(ends[0]) <= key <= int(ends[-1]))
    network = ip.ip_network(entry)
    return network.prefixlen + 1 if key in network else 0


def lookup(kind, value):
    if not 1 <= len(value) <= 180 or not value.isprintable():
        raise ValueError('Enter 1–180 printable characters')
    if kind == 'country':
        if not re.fullmatch('[a-zA-Z]{2,3}', value):
            raise ValueError('Use a country code like IR or FRA')
        url = 'https://api.worldbank.org/v2/country/' + value.upper() + '?format=json'
        data = fetch(url)
        return url, [dict(country=r['name'], code=r['id'], capital=r['capitalCity'],
                          region=r['region']['value'], income=r['incomeLevel']['value'])
                     for r in (data[1] or [] if len(data)>1 else [])]
    if kind == 'ror':
        url = 'https://api.ror.org/v2/organizations?' + urlencode({'query':value})
        rows = []
        for r in fetch(url)['items'][:8]:
            names = [n['value'] for n in r['names'] if 'ror_display' in n['types']]
            rows.append(dict(name=next(iter(names),r['id']), ROR=r['id'], status=r['status'],
                             established=r.get('established'), types=r['types'],
                             countries=sorted({loc['geonames_details']['country_name'] for loc in r['locations']})))
        return url, rows
    if kind in ('org','lei'):
        base = 'https://api.gleif.org/api/v1/lei-records'
        if kind == 'lei':
            if not re.fullmatch('[A-Z0-9]{18}[0-9]{2}', value.upper()):
                raise ValueError('Expected a 20-character LEI')
            url = base + '/' + value.upper()
            items = [fetch(url)['data']]
        else:
            url = base + '?' + urlencode({'filter[entity.legalName]':value,'page[size]':5})
            items = fetch(url)['data']
        rows = []
        for item in items:
            attrs = item['attributes']
            entity = attrs['entity']
            reg = attrs.get('registration') or {}
            rows.append(dict(name=entity['legalName']['name'], LEI=item['id'],
                             jurisdiction=entity.get('jurisdiction'), status=entity.get('status'),
                             created=entity.get('creationDate'), registration=reg.get('status'),
                             updated=reg.get('lastUpdateDate'), renewal=reg.get('nextRenewalDate')))
        return url, rows
    db, key = directory(kind, value)
    url = f'https://data.iana.org/rdap/{db}.json'
    data = fetch(url)
    matches = [(match(db,key,e),e,urls) for entries,urls in data['services'] for e in entries]
    score, entry, urls = max(matches, default=(0,None,[]))
    return url, [{'directory entry':entry, 'registry service':urls[0], 'published':data.get('publication')}] if score else []
