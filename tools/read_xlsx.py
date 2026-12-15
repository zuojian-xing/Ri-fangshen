import zipfile, re, sys, os
from xml.etree import ElementTree as ET

path = sys.argv[1]
ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

with zipfile.ZipFile(path) as z:
    names = z.namelist()
    # shared strings
    shared = []
    if 'xl/sharedStrings.xml' in names:
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall('m:si', ns):
            txt = ''.join(t.text or '' for t in si.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t'))
            shared.append(txt)
    # workbook sheet names
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    sheet_names = [s.get('name') for s in wb.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet')]

    sheet_files = sorted([n for n in names if re.match(r'xl/worksheets/sheet\d+\.xml', n)],
                         key=lambda x: int(re.search(r'sheet(\d+)', x).group(1)))

    print("FILE:", os.path.basename(path))
    print("SHEETS:", sheet_names)
    for idx, sf in enumerate(sheet_files):
        print("\n===== SHEET %d: %s =====" % (idx+1, sheet_names[idx] if idx < len(sheet_names) else sf))
        root = ET.fromstring(z.read(sf))
        rows = root.findall('.//m:sheetData/m:row', ns)
        count = 0
        for row in rows:
            cells = []
            for c in row.findall('m:c', ns):
                ref = c.get('r')
                t = c.get('t')
                v = c.find('m:v', ns)
                isel = c.find('m:is', ns)
                val = ''
                if t == 's' and v is not None:
                    val = shared[int(v.text)]
                elif t == 'inlineStr' and isel is not None:
                    val = ''.join(tt.text or '' for tt in isel.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t'))
                elif v is not None:
                    val = v.text
                cells.append("%s=%s" % (ref, val))
            if cells:
                print(' | '.join(cells))
                count += 1
            if count >= 60:
                print("... (truncated at 60 rows)")
                break
