# Builds meds.json (DayTide medicine name finder) from the latest NHSBSA dm+d release on TRUD.
# Needs the TRUD_API_KEY environment variable (a GitHub secret). Open Government Licence data.
import os, sys, json, re, io, zipfile, urllib.request, datetime
import xml.etree.ElementTree as ET
KEY = os.environ.get('TRUD_API_KEY', '').strip()
if not KEY: sys.exit('TRUD_API_KEY is not set')
ITEM = 24  # NHSBSA dm+d
def get(url): 
    with urllib.request.urlopen(url, timeout=300) as r: return r.read()
rel = json.loads(get(f'https://isd.digital.nhs.uk/trud/api/v1/keys/{KEY}/items/{ITEM}/releases?latest'))['releases'][0]
version = rel['name'].replace('Release ', '').strip(); date = rel['releaseDate']
try: cur = json.load(open('meds.json'))
except Exception: cur = {}
force = os.environ.get('FORCE') == 'true'
if cur.get('release') == version and not force: print('Already up to date:', version); sys.exit(0)
if cur.get('date') and not force:
    age = (datetime.date.fromisoformat(date) - datetime.date.fromisoformat(cur['date'])).days
    if age < 28: print(f'Newest release {version} is only {age} days newer; waiting for a month.'); sys.exit(0)
z = zipfile.ZipFile(io.BytesIO(get(rel['archiveFileUrl'])))
def member(prefix): return next(n for n in z.namelist() if os.path.basename(n).startswith(prefix) and n.endswith('.xml'))
med = {}
for v in ET.parse(z.open(member('f_vmp2_'))).getroot().find('VMPS'):
    if v.findtext('INVALID') == '1' or not v.findtext('VTMID'): continue
    med[v.findtext('VPID')] = v.findtext('NM')
gen = sorted(set(med.values())); names = set(gen); br = set()
for ev, el in ET.iterparse(z.open(member('f_amp2_'))):
    if el.tag == 'AMP':
        if el.findtext('INVALID') != '1' and el.findtext('VPID') in med:
            d = re.sub(r'\s*\([^()]*\)\s*$', '', el.findtext('DESC') or '').strip()
            if d and d not in names: br.add(d)
        el.clear()
if len(gen) < 5000: sys.exit(f'Only {len(gen)} medicines found; something is wrong, not updating.')
json.dump({'release': version, 'date': date, 'generic': gen, 'brand': sorted(br)}, open('meds.json', 'w'), separators=(',', ':'))
print(f'Updated meds.json to {version} ({date}): {len(gen)} generic, {len(br)} brand')
