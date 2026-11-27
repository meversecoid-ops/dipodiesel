#!/usr/bin/env python3
"""Ubah Product_Import_Template.xlsx menjadi data/products.json, lalu jalankan build.py.
Pakai:  python3 import_xlsx.py Product_Import_Template.xlsx
Butuh: pip install openpyxl
"""
import sys, json, os
from openpyxl import load_workbook
HERE=os.path.dirname(os.path.abspath(__file__))
wb=load_workbook(sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'Product_Import_Template.xlsx'),data_only=True)
def rows(ws):
    it=ws.iter_rows(values_only=True); hdr=[str(h).strip() if h else '' for h in next(it)]
    for r in it:
        if any(c not in (None,'') for c in r): yield {hdr[i]:('' if c is None else str(c).strip()) for i,c in enumerate(r) if i<len(hdr)}
apps={}
if 'Applications' in wb.sheetnames:
    for r in rows(wb['Applications']):
        a=apps.setdefault(r['Product ID'],{'veh':[],'apps':[]})
        if r.get('Vehicle Category') and r['Vehicle Category'] not in a['veh']: a['veh'].append(r['Vehicle Category'])
        if r.get('Vehicle Application'): a['apps'].append(r['Vehicle Application'])
out=[]
for r in rows(wb['Products']):
    a=apps.get(r['Product ID'],{'veh':[],'apps':[]})
    out.append(dict(name=r['Product Name'],pn=r['DIPO Part Number'],oem=r.get('OEM Reference',''),cat=r['Product Category'],veh=a['veh'],apps=a['apps'],fuel=r.get('Fuel System Type',''),tipe=r.get('Tipe',''),
        description=r.get('Product Description',''),spec=r.get('Technical Specification',''),img=r.get('Product Image','') or 'pump1.jpg',contain=1 if r.get('Image Contain (1/0)','')=='1' else 0,status=(r.get('Product Status') or 'published').lower()))
json.dump(out,open(os.path.join(HERE,'data','products.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(out),'produk ditulis ke data/products.json. Jalankan: python3 build.py')
