#!/usr/bin/env python3
"""Build situs statis DIPO Diesel.
Jalankan:  python3 build.py   -> hasil di folder ../   (atau argumen: python3 build.py OUT_DIR)
Sumber data: data/products.json, data/distributors.json, site.json. Aset: assets/, img/
"""
import json, os, re, shutil, sys, html, urllib.parse, datetime
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.path.join(HERE,'out')
S=json.load(open(os.path.join(HERE,'site.json'),encoding='utf-8'))
PRODUCTS=[p for p in json.load(open(os.path.join(HERE,'data','products.json'),encoding='utf-8')) if p.get('status','published').lower()=='published']
DISTS=json.load(open(os.path.join(HERE,'data','distributors.json'),encoding='utf-8'))
DOM=S['domain'].rstrip('/'); WA=S['wa']; TODAY=datetime.date.today().isoformat()
e=html.escape
def slugify(s): return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s.lower())).strip('-')
def wa_url(msg,num=None): return 'https://wa.me/%s?text=%s'%(num or WA,urllib.parse.quote(msg,safe=''))

CATS=[
 ('Injector Assy','cat_inj.jpg',None,'Injector assembly untuk sistem bahan bakar diesel.'),
 ('Supply Pump','cat_pump.jpg',None,'Pompa suplai bahan bakar tekanan tinggi, termasuk pompa common rail.'),
 ('Nozzle','nozzle1.jpg',None,'Nozzle injektor diesel dalam berbagai tipe DLLA.'),
 ('Orifice','orifice05.jpg',None,'Orifice plate untuk pengaturan aliran bahan bakar.'),
 ('SCV',None,'<circle cx="12" cy="12" r="4"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M5 5l3 3M16 16l3 3M19 5l-3 3M8 16l-3 3"/>','Suction control valve (SCV) untuk pengaturan tekanan.'),
 ('Plunger',None,None,'Plunger pompa injeksi diesel.'),
 ('Valve Set','cat_comp.jpg',None,'Valve set untuk injector dan pompa injeksi.'),
 ('Governor',None,'<circle cx="12" cy="12" r="9"/><path d="M12 12l5-4"/><path d="M5 15h2M17 15h2M12 5v2"/>','Governor untuk pengaturan putaran mesin diesel.'),
 ('Cover Governor',None,'<rect x="4" y="6" width="16" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M7 9h.01M17 9h.01M7 15h.01M17 15h.01"/>','Cover governor untuk pompa injeksi.'),
 ('Camshaft',None,'<path d="M2 12h20"/><ellipse cx="7" cy="12" rx="2" ry="4"/><ellipse cx="14" cy="12" rx="3" ry="5"/><circle cx="20" cy="12" r="1.5"/>','Camshaft untuk pompa injeksi diesel.'),
]
CATS=[dict(name=n,slug=slugify(n),img=i,ic=ic,desc=d) for n,i,ic,d in CATS]
CATS[5]['img']='plungerp63.jpg'
CATMAP={c['name']:c for c in CATS}
APPS=[
 dict(name='Mobil Diesel',slug='mobil-diesel',tag='Penumpang & niaga ringan',desc='Komponen untuk kendaraan diesel penumpang dan niaga ringan.',
  ic='<path d="M3 15l2-6a2 2 0 0 1 2-1.5h10A2 2 0 0 1 19 9l2 6v3H3z"/><circle cx="7.5" cy="17.5" r="1.6"/><circle cx="16.5" cy="17.5" r="1.6"/>'),
 dict(name='Truck',slug='truck',tag='Kendaraan tugas berat',desc='Part untuk truk dan bus yang bekerja berat setiap hari.',
  ic='<path d="M1 6h13v10H1z"/><path d="M14 9h4l3 3v4h-7z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
 dict(name='Alat Berat',slug='alat-berat',tag='Konstruksi & industri',desc='Pompa dan komponen untuk ekskavator dan alat berat lainnya.',
  ic='<rect x="2" y="17" width="13" height="4" rx="2"/><path d="M5 17v-4h6v4"/><path d="M11 13l4-7 4 2"/><path d="M19 8l2 5h-4"/>'),
]
APPMAP={a['name']:a for a in APPS}

# ---- siapkan produk
used=set()
for i,p in enumerate(PRODUCTS,1):
    p['id']='DD-%03d'%i; p.setdefault('oem',''); p.setdefault('spec',''); p.setdefault('contain',0)
    p['catSlug']=CATMAP[p['cat']]['slug']
    sl=slugify(p['pn']) if p['pn'] else ''
    if len(sl)<4: sl=slugify(p['name'])
    while (p['catSlug'],sl) in used: sl+='-2'
    used.add((p['catSlug'],sl)); p['slug']=sl
    p['url']='products/%s/%s/'%(p['catSlug'],sl)
    ap=('; '.join(p['apps'])) if p['apps'] else ''
    p['desc']=p.get('description') or '%s dari Dipo Diesel%s, kategori %s%s.%s'%(p['name'],(' dengan part number '+p['pn']) if p['pn'] else '',p['cat'],(' untuk '+ap) if ap else '',' Kecocokan, spesifikasi teknis, dan ketersediaan stok perlu dikonfirmasi bersama tim DIPO sebelum pemesanan.')
def msg_product(p):
    return 'Halo DIPO, saya ingin menanyakan produk:\n\nProduct Name: %s\nPart Number: %s\nApplication: %s\n\nMohon informasi harga, ketersediaan stok, spesifikasi produk, dan distributor terdekat.\n\nTerima kasih.'%(p['name'],p['pn'] or '-',('; '.join(p['apps'])) if p['apps'] else '-')

# ---- layout
NAV=[('home','Home',''),('products','Products','products/'),('find','Find Your Part','find-your-part/'),('apps','Applications','applications/'),('dist','Distributor Network','find-distributor/'),('support','Technical Support','technical-support/'),('about','About Us','about/')]
PAGES=[]   # (path, indexed)
def write(path,content):
    fp=os.path.join(OUT,path); os.makedirs(os.path.dirname(fp) or OUT,exist_ok=True)
    open(fp,'w',encoding='utf-8').write(content)
def wa_a(msg,label,cls='btn red',track='whatsapp_click',extra=''):
    return '<a class="%s" target="_blank" rel="noopener" data-track="%s" %s href="%s"><img src="{R}img/wa.png" alt="">%s</a>'%(cls,track,extra,wa_url(msg),label)
def footer_html(R):
    contact='<p><a href="%s" data-track="whatsapp_click">WhatsApp %s</a></p><p><a href="mailto:%s">%s</a></p>'%(wa_url('Halo DIPO, saya ingin bertanya tentang produk.'),e(S['wa_display']),S['email'],S['email'])
    if S.get('address'): contact+='<p>%s</p>'%e(S['address'])
    soc=[('Instagram','instagram'),('LinkedIn','linkedin'),('YouTube','youtube'),('Facebook','facebook')]
    sl=''.join('<a href="%s" target="_blank" rel="noopener">%s</a>'%(S[k],n) for n,k in soc if S.get(k))
    if S.get('profile_url'): sl+='<a href="%s" target="_blank" rel="noopener">Company Profile (PDF)</a>'%S['profile_url']
    return '''<footer><div class="wrap"><div class="fg">
<div><img src="%(R)simg/logo.png" alt="DIPO"><p>DIPO Naxtech (principal) dan Dipo Diesel (brand produk): komponen sistem bahan bakar diesel untuk kendaraan niaga dan alat berat.</p>%(contact)s</div>
<div><h5>Perusahaan</h5><a href="%(R)sabout/">About DIPO Naxtech</a><a href="%(R)sfind-distributor/">Distributor Network</a><a href="%(R)sbecome-a-distributor/">Become a Distributor</a>%(soc)s</div>
<div><h5>Produk</h5><a href="%(R)sproducts/">Dipo Diesel Products</a><a href="%(R)sfind-your-part/">Find Your Part</a><a href="%(R)sapplications/">Applications</a></div>
<div><h5>Bantuan</h5><a href="%(R)stechnical-support/">Technical Support</a><a href="%(R)stechnical-support/#kontak">Contact</a><a href="%(R)sprivacy-policy/">Privacy Policy</a><a href="%(R)sterms-and-conditions/">Terms &amp; Conditions</a></div>
</div><div class="cp"><span>© %(yr)s DIPO Naxtech · Dipo Diesel. Hak cipta dilindungi.</span><span>B2B product catalog</span></div></div></footer>'''%dict(R=R,contact=contact,soc=sl,yr=datetime.date.today().year)
def layout(depth,title,desc,canon,body,nav='',cr=None,ld=None,noindex=False,root=None,og='img/pump2.jpg',search=False,indexed=True):
    R=root if root is not None else '../'*depth
    cr=cr or []
    navh=''.join('<a href="%s%s"%s%s>%s</a>'%(R,p,' aria-current="page"' if k==nav else '',' class="hl"' if k=='find' else '',l) for k,l,p in NAV)
    navh+='<a class="btn red sm mcta" href="%sbecome-a-distributor/">Become a Distributor</a>'%R
    ldj=''
    graph=list(ld or [])
    if cr:
        pos=[{'@type':'ListItem','position':1,'name':'Home','item':DOM+'/'}]
        for i,(t,u) in enumerate(cr,2):
            pos.append({'@type':'ListItem','position':i,'name':t,**({'item':DOM+'/'+u} if u else {})})
        graph.append({'@type':'BreadcrumbList','itemListElement':pos})
    for g in graph: ldj+='<script type="application/ld+json">%s</script>\n'%json.dumps({'@context':'https://schema.org',**g},ensure_ascii=False)
    # crumbs: url di breadcrumb html relatif
    crh=''
    if cr:
        items=[('Home',R or './')]+[(t,(R+u) if u else None) for t,u in cr]
        crh='<nav class="crumbs" aria-label="Breadcrumb"><div class="wrap"><ol>%s</ol></div></nav>'%''.join('<li>%s</li>'%('<a href="%s">%s</a>'%(u,e(t)) if u else '<span aria-current="page">%s</span>'%e(t)) for t,u in items)
    url=DOM+'/'+canon
    robots='<meta name="robots" content="noindex,follow">' if noindex else ''
    page='''<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title><meta name="description" content="%(desc)s">%(robots)s
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="website"><meta property="og:site_name" content="DIPO Diesel"><meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s"><meta property="og:url" content="%(url)s"><meta property="og:image" content="%(dom)s/%(og)s">
<meta name="theme-color" content="#1C1E22"><link rel="icon" href="%(R)simg/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="%(R)sassets/style.css">
%(ld)s<script>document.documentElement.classList.add('js')</script></head>
<body data-root="%(R)s"><a class="skip" href="#main">Lewati ke konten</a>
<header><div class="wrap nav"><a class="logo" href="%(Rh)s" aria-label="DIPO Diesel, ke beranda"><img src="%(R)simg/logo.png" alt="DIPO"></a>
<nav id="nav" aria-label="Menu utama">%(navh)s</nav>
<a class="btn red sm cta" href="%(R)sbecome-a-distributor/">Become a Distributor</a>
<button class="burger" id="burger" aria-label="Buka menu" aria-expanded="false" aria-controls="nav"><i></i><i></i><i></i></button></div></header>
%(crh)s<main id="main">%(body)s</main>
%(footer)s
<a class="fab" data-track="whatsapp_click" target="_blank" rel="noopener" href="%(wa)s" aria-label="Chat WhatsApp"><img src="%(R)simg/wa.png" alt=""></a>
<script src="%(R)sassets/config.js"></script>%(prod)s<script src="%(R)sassets/app.js"></script></body></html>'''%dict(
        title=e(title),desc=e(desc),robots=robots,url=url,dom=DOM,og=og,R=R,Rh=R or './',ld=ldj,navh=navh,crh=crh,body=body.replace('{R}',R),footer=footer_html(R),
        wa=wa_url('Halo DIPO, saya ingin bertanya tentang produk.'),
        prod='<script src="%sassets/products.js"></script>'%R if search else '')
    return page
def put(path,depth,title,desc,body,nav='',cr=None,ld=None,noindex=False,root=None,search=False,og='img/pump2.jpg',index=True):
    canon=path[:-len('index.html')] if path.endswith('index.html') else path
    write(path,layout(depth,title,desc,canon,body,nav,cr,ld,noindex,root,og,search))
    if index and not noindex: PAGES.append(canon)

def card(p,R,cls=''):
    ap='; '.join(p['apps']); ap=(ap[:108]+'…') if len(ap)>110 else ap
    pn=('<span class="pn">%s <button type="button" class="cpy" data-copy="%s" aria-label="Salin part number">Salin</button></span>'%(e(p['pn']),e(p['pn']))) if p['pn'] else '<span class="pn" style="color:#8a8f96;font-weight:400">Part number sedang divalidasi</span>'
    return '''<article class="pc"><a class="ph%s" href="%s%s" tabindex="-1" aria-hidden="true"><img src="%simg/%s" alt="%s" loading="lazy"></a><div class="bd"><span class="cat-l">%s</span><h3><a href="%s%s">%s</a></h3>%s<p class="ap">%s</p><div class="acts"><a class="btn ghost sm" href="%s%s">View Detail</a><a class="btn red sm" target="_blank" rel="noopener" data-track="product_inquiry" data-product="%s" data-part="%s" href="%s">WhatsApp</a></div></div></article>'''%(
        ' contain' if p['contain'] else '',R,p['url'],R,p['img'],e(p['name']+(' '+p['pn'] if p['pn'] else '')+' Dipo Diesel'),e(p['cat']),R,p['url'],e(p['name']),pn,
        ('Aplikasi: '+e(ap)) if ap else 'Aplikasi: sedang divalidasi',R,p['url'],e(p['name']),e(p['pn']),wa_url(msg_product(p)))
def cat_card(c,R,n):
    im=('<img src="%simg/%s" alt="" loading="lazy">'%(R,c['img'])) if c['img'] else '<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>'%c['ic']
    return '<a class="cat rv" href="%sproducts/%s/"><div class="im%s">%s</div><h3>%s</h3><span>%s <i>→</i></span></a>'%(R,c['slug'],'' if c['img'] else ' ic',im,e(c['name']),('%d produk'%n) if n else 'Segera hadir')
def cnt(cat=None,veh=None): return len([p for p in PRODUCTS if (not cat or p['cat']==cat) and (not veh or veh in p['veh'])])
def wa_btn(msg,label,cls='btn red',track='whatsapp_click',extra=''): return wa_a(msg,label,cls,track,extra)

# ================= HOME =================
def home():
    R=''
    cats=''.join(cat_card(c,R,cnt(c['name'])) for c in CATS)
    apps=''.join('<a class="app rv" href="applications/%s/" data-track="select_application" data-label="%s"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg><small>%s</small><h3>%s</h3><p>%s</p><span class="go">Lihat part →</span></a>'%(a['slug'],a['name'],a['ic'],a['tag'],a['name'],a['desc']) for a in APPS)
    body='''
<section class="hero"><div class="wrap"><div>
<span class="kick rv">Diesel Fuel Injection System</span>
<h1 class="rv">Part terstandar.<br><em>Mesin terjaga.</em></h1>
<p class="sub rv">Reliable Diesel Fuel Injection Parts for Commercial Vehicles and Heavy Equipment.</p>
<p class="lead rv">Komponen sistem injeksi diesel untuk truk, bus, dan alat berat, didukung jaringan distributor di Indonesia. Cari part lewat part number, nama produk, atau aplikasi kendaraan.</p>
<form class="sbox rv" id="hform" role="search"><input id="hq" type="search" placeholder="Search by Product Name or Part Number..." aria-label="Cari produk atau part number" autocomplete="off"><button class="btn red" type="submit">Search</button></form>
<div class="chips rv">Coba: <a href="find-your-part/?q=0445020150">0445020150</a><a href="find-your-part/?q=CP3">CP3</a><a href="find-your-part/?q=Nozzle">Nozzle</a><a href="find-your-part/?q=Isuzu">Isuzu</a></div>
<div class="hero-cta rv"><a class="btn dark" href="products/">Explore Products →</a><a class="btn ghost" href="find-distributor/">Find Distributor</a></div>
</div>
<div class="stage rv" aria-hidden="true"><div class="disc"></div><div class="ring"></div>
<figure class="fc a"><img src="img/pump2.jpg" alt=""><figcaption><b>0445020150</b><span>Supply pump CP3</span></figcaption></figure>
<figure class="fc b contain"><img src="img/nozzle1.jpg" alt=""><figcaption><b>DLLA 148 P1641</b><span>Nozzle</span></figcaption></figure>
<figure class="fc c contain"><img src="img/plungerp63.jpg" alt=""><figcaption><b>P63</b><span>Plunger</span></figcaption></figure>
<figure class="fc d contain"><img src="img/orifice05.jpg" alt=""><figcaption><b>05#</b><span>Orifice plate</span></figcaption></figure></div>
</div></section>
<div class="strip"><div class="wrap"><div class="it"><b>2018</b><span>Hadir di Indonesia</span></div><div class="it"><b>7</b><span>Negara Asia Tenggara</span></div><div class="it"><b>6</b><span>Kawasan pasar lain</span></div><div class="it"><b>%d</b><span>Produk online (bertahap)</span></div></div></div>

<section id="products"><div class="wrap"><div class="sh"><div><span class="kick rv">Dipo Diesel catalog</span><h2 class="rv">Product <em>categories</em></h2></div><p class="rv">Pilih kategori untuk melihat produk yang sudah divalidasi. Katalog ditambah bertahap.</p></div><div class="cats">%s</div></div></section>

<section class="dark-sec" id="applications"><div class="wrap"><div class="sh"><div><span class="kick rv">Applications</span><h2 class="rv">Built for <em>your operation</em></h2></div><p class="rv">Temukan komponen berdasarkan jenis kendaraan dan kebutuhan operasional Anda.</p></div><div class="appg">%s</div></div></section>

<section><div class="wrap"><div class="sh"><div><span class="kick rv">Untuk siapa</span><h2 class="rv">Satu jalur, <em>tiga kebutuhan</em></h2></div><p class="rv">Alur bisnis: DIPO Naxtech (principal) → distributor resmi → bengkel, toko sparepart, dan fleet.</p></div>
<div class="seg"><div class="sg rv"><h3>Distributor</h3><p>Informasi brand, katalog, dukungan principal, pasokan, dan peluang kemitraan.</p><a class="btn red" href="become-a-distributor/">Become a Distributor</a></div>
<div class="sg rv"><h3>Bengkel &amp; Mekanik</h3><p>Cari part number, nama produk, aplikasi kendaraan, dan cek ketersediaan.</p><a class="btn red" href="find-your-part/">Find Your Part</a></div>
<div class="sg rv"><h3>Fleet &amp; Industrial</h3><p>Logistik, tambang, perkebunan, dan konstruksi: ajukan penawaran untuk kebutuhan rutin atau jumlah besar.</p><a class="btn red" href="technical-support/#quotation">Request a Quotation</a></div></div></div></section>

<section class="dark-sec" id="why"><div class="wrap"><div class="why-h"><span class="kick rv">Why Dipo Diesel</span><h2 class="rv">Asli. Siap. <em>Paham.</em></h2><p class="rv">Tiga hal yang kami jaga di setiap permintaan, dari pencarian part sampai distributor.</p></div>
<div class="wg"><article class="wc rv"><div class="n">A</div><h3>ASLI</h3><h4>Informasi yang bisa diverifikasi</h4><p>Part number DIPO dan referensi pabrikan ditampilkan di tiap halaman produk. Pencocokan silang dengan database OEM global dilakukan sebelum pemesanan. Data yang belum tervalidasi tidak kami tampilkan sebagai fakta.</p></article>
<article class="wc rv"><div class="n">S</div><h3>SIAP</h3><h4>Pasokan lewat distributor</h4><p>Produk disalurkan melalui jaringan distributor di Indonesia. Ketersediaan stok dicek per part, langsung ke tim DIPO atau distributor terdekat.</p></article>
<article class="wc rv"><div class="n">P</div><h3>PAHAM</h3><h4>Dukungan teknis</h4><p>Tim DIPO membantu mengidentifikasi part dari part number, foto, atau aplikasi mesin, sehingga komponen yang dipilih sesuai kebutuhan.</p></article></div></div></section>

<section id="network"><div class="wrap gl"><div class="map rv"><img src="img/map.png" alt="Peta jaringan pasar DIPO" loading="lazy"></div><div>
<span class="kick rv">Global network</span><h2 class="rv">Global reach.<br><em>Local support.</em></h2>
<p class="rv">DIPO adalah brand komponen sistem bahan bakar diesel yang hadir di berbagai kawasan. Di Indonesia, pelanggan dilayani melalui jaringan distributor.</p>
<div class="nums rv"><div><b>2018</b><span>hadir di Indonesia</span></div><div><b>7</b><span>negara Asia Tenggara</span></div><div><b>6</b><span>kawasan pasar lain</span></div></div>
<div class="mk rv"><span>Indonesia</span><span>Thailand</span><span>Myanmar</span><span>Laos</span><span>Malaysia</span><span>Vietnam</span><span>Filipina</span><span>Amerika</span><span>Mesir</span><span>Afrika</span><span>Turki</span><span>India</span><span>Rusia</span></div></div></div></section>

<section style="padding-top:0"><div class="wrap"><div class="cb rv"><div><h2>Butuh bantuan mencari part?</h2><p>Hubungi tim DIPO untuk informasi produk, ketersediaan, dukungan teknis, atau peluang kemitraan.</p></div><div class="btns">%s<a class="btn o" href="technical-support/#kontak">Contact &amp; Technical Support</a></div></div></div></section>
'''%(len(PRODUCTS),cats,apps,wa_a('Halo DIPO, saya ingin cek part dan ketersediaannya.','Chat via WhatsApp','btn w'))
    ld=[{'@type':'Organization','@id':DOM+'/#org','name':'DIPO Naxtech','url':DOM+'/','logo':DOM+'/img/logo.png','brand':{'@type':'Brand','name':'Dipo Diesel'},'email':S['email'],'contactPoint':[{'@type':'ContactPoint','contactType':'customer service','telephone':'+'+WA,'availableLanguage':['id','en']}]},
        {'@type':'WebSite','url':DOM+'/','name':'DIPO Diesel','inLanguage':'id','potentialAction':{'@type':'SearchAction','target':DOM+'/find-your-part/?q={search_term_string}','query-input':'required name=search_term_string'}}]
    put('index.html',0,'DIPO Diesel | Sparepart Diesel Fuel Injection: Part Terstandar, Mesin Terjaga','Dipo Diesel by DIPO Naxtech: komponen sistem bahan bakar diesel untuk truk, bus, dan alat berat. Cari part berdasarkan part number, kategori, dan aplikasi kendaraan.',body,'home',ld=ld,root='')

# ================= PRODUCTS =================
def products_index():
    R='../'
    cats=''.join(cat_card(c,R,cnt(c['name'])) for c in CATS)
    body='''<div class="wrap pagehead"><span class="kick">Dipo Diesel products</span><h1>Product <em>categories</em></h1><p>Katalog komponen sistem bahan bakar diesel. Kategori bisa bertambah seiring data produk selesai divalidasi.</p></div>
<section style="padding-top:0"><div class="wrap"><div class="cats">%s</div>
<div class="note">Tidak menemukan kategori atau part yang Anda cari? <a href="../find-your-part/" style="text-decoration:underline">Gunakan pencarian part</a> atau <a href="../technical-support/" style="text-decoration:underline">hubungi tim teknis</a>.</div></div></section>'''%cats
    put('products/index.html',1,'Dipo Diesel Products | Katalog Sparepart Diesel Fuel Injection','Katalog produk Dipo Diesel: supply pump, nozzle, plunger, orifice, injector assy, dan komponen sistem bahan bakar diesel lainnya.',body,'products',cr=[('Products',None)])
def category_pages():
    for c in CATS:
        ps=[p for p in PRODUCTS if p['cat']==c['name']]; R='../../'
        if ps: grid='<div class="grid">%s</div>'%''.join(card(p,R) for p in ps)
        else: grid='<div class="empty"><b>Produk sedang divalidasi</b>Data produk kategori %s sedang disiapkan. Tanyakan ketersediaan langsung ke tim DIPO.<br>%s</div>'%(e(c['name']),wa_a('Halo DIPO, saya mencari produk kategori %s.'%c['name'],'Tanya via WhatsApp','btn red sm'))
        body='''<div class="wrap pagehead"><span class="kick">Product category</span><h1>%s</h1><p>%s</p></div>
<section style="padding-top:0"><div class="wrap">%s<p class="fnote" style="margin-top:1.4rem"><a href="../" style="text-decoration:underline">← Semua kategori</a> · <a href="../../find-your-part/?cat=%s" style="text-decoration:underline">Cari di kategori ini</a></p></div></section>'''%(e(c['name']),e(c['desc']),grid,urllib.parse.quote(c['name']))
        put('products/%s/index.html'%c['slug'],2,'%s | Dipo Diesel'%(c['name'] if not ps else c['name']+' Diesel: Part Number & Aplikasi'),'%s Dipo Diesel. %s'%(c['name'],c['desc']),body,'products',cr=[('Products','products/'),(c['name'],None)],noindex=not ps)
def product_pages():
    for p in PRODUCTS:
        R='../../../'; c=CATMAP[p['cat']]
        rel=[q for q in PRODUCTS if q is not p and q['cat']==p['cat']]
        rel+= [q for q in PRODUCTS if q is not p and q not in rel and set(q['veh'])&set(p['veh'])]
        rel=rel[:4]
        na=lambda t:'<span class="na">%s</span>'%t
        pnh=('<span class="pn pnb">%s <button type="button" class="cpy" data-copy="%s" aria-label="Salin part number">Salin</button></span>'%(e(p['pn']),e(p['pn']))) if p['pn'] else '<span class="pn pnb" style="color:#8a8f96;font-weight:400">Part number sedang divalidasi</span>'
        vehs=', '.join(p['veh'])
        apps='<ul>%s</ul>'%''.join('<li>%s</li>'%e(a) for a in p['apps']) if p['apps'] else na('Sedang divalidasi')
        spec=[('DIPO Part Number',e(p['pn']) if p['pn'] else na('Sedang divalidasi')),('OEM Reference',e(p['oem']) if p['oem'] else na('Belum tersedia')),('Product Category','<a href="../" style="text-decoration:underline">%s</a>'%e(p['cat'])),
              ('Tipe',e(p['tipe']) if p['tipe'] else na('Belum tersedia')),('Vehicle Category',e(vehs) if vehs else na('Sedang divalidasi')),('Vehicle Application',apps),('Fuel Injection System',e(p['fuel']) if p['fuel'] else na('Sedang divalidasi')),
              ('Technical Specification',e(p['spec']) if p['spec'] else na('Spesifikasi teknis sedang divalidasi'))]
        tbl='<table class="spec"><tbody>%s</tbody></table>'%''.join('<tr><th scope="row">%s</th><td>%s</td></tr>'%(a,b) for a,b in spec)
        relh=('<section style="padding-top:0"><div class="wrap"><div class="sh"><div><h2>Related <em>products</em></h2></div></div><div class="grid g4">%s</div></div></section>'%''.join(card(q,R) for q in rel)) if rel else ''
        body='''<div class="wrap pd"><div class="gal%s"><img src="%simg/%s" alt="%s"></div><div>
<span class="kick">%s</span><h1>%s</h1>%s
<p class="desc">%s</p>%s
<div class="cta">%s<a class="btn ghost" href="%sfind-your-part/">Cari part lain</a></div>
<div class="dn"><h3>Distributor information</h3><p>Pesan WhatsApp diarahkan ke tim principal DIPO Naxtech, yang akan menghubungkan Anda dengan distributor terdekat. Daftar distributor resmi akan ditampilkan di <a href="%sfind-distributor/" style="text-decoration:underline">Distributor Network</a> setelah datanya tersedia.</p></div>
<p class="note">Kecocokan part, spesifikasi, dan ketersediaan stok perlu dikonfirmasi sebelum pemesanan. Isi halaman ini mengikuti data yang sudah tersedia; field yang belum ada ditandai "sedang divalidasi".</p></div></div>%s'''%(
            ' contain' if p['contain'] else '',R,p['img'],e(p['name']+(' '+p['pn'] if p['pn'] else '')+' Dipo Diesel'),e(p['cat']),e(p['name']),pnh,e(p['desc']),tbl,
            wa_a(msg_product(p),'WhatsApp Inquiry','btn red','product_inquiry','data-product="%s" data-part="%s"'%(e(p['name']),e(p['pn']))),R,R,relh)
        ld=[{'@type':'Product','name':p['name'],**({'sku':p['pn'],'mpn':p['pn']} if p['pn'] else {}),'brand':{'@type':'Brand','name':'Dipo Diesel'},'category':p['cat'],'image':DOM+'/img/'+p['img'],'description':p['desc']}]
        title='%s%s | Dipo Diesel'%(p['name'],' '+p['pn'] if p['pn'] and p['pn'] not in p['name'] else '')
        desc='%s Dipo Diesel%s. Kategori %s. Hubungi DIPO untuk harga, ketersediaan stok, dan distributor terdekat.'%(p['name'],(', part number '+p['pn']) if p['pn'] else '',p['cat'])
        put(p['url']+'index.html',3,title,desc[:158],body,'products',cr=[('Products','products/'),(p['cat'],'products/%s/'%c['slug']),(p['name'],None)],ld=ld,og='img/'+p['img'])
def find_page():
    body='''<div class="wrap pagehead"><span class="kick">Part number search engine</span><h1>Find <em>your part</em></h1><p>Cari dengan part number DIPO, nama produk, referensi OEM, kategori, atau aplikasi kendaraan.</p></div>
<section style="padding-top:0"><div class="wrap"><div class="fp" id="sr"><form id="sform" class="filters" role="search"><div class="field"><label for="q">Part number / nama produk / aplikasi</label><input id="q" type="search" placeholder="Contoh: 0445020150" autocomplete="off"></div>
<div class="field"><label for="cat">Product category</label><select id="cat"><option value="">Semua kategori</option></select></div>
<div class="field"><label for="veh">Vehicle category</label><select id="veh"><option value="">Semua kendaraan</option></select></div>
<div class="field"><label for="fuel">Fuel injection system</label><select id="fuel"><option value="">Semua sistem</option></select></div>
<button class="btn dark" id="reset" type="button">Reset</button></form>
<div class="rh"><span id="rc" aria-live="polite"></span><span>Part tidak ditemukan? <a href="%s" target="_blank" rel="noopener" data-track="whatsapp_click">Tanya tim DIPO</a></span></div>
<div class="grid" id="res"></div></div></div></section>
<noscript><div class="wrap"><p class="note">Pencarian membutuhkan JavaScript. Lihat <a href="../products/">daftar kategori produk</a> atau hubungi kami lewat WhatsApp.</p></div></noscript>'''%wa_url('Halo DIPO, saya mencari part dan belum menemukannya di katalog online.')
    put('find-your-part/index.html',1,'Find Your Part | Cari Part Diesel berdasarkan Part Number | Dipo Diesel','Cari sparepart diesel Dipo Diesel berdasarkan part number, nama produk, kategori, dan aplikasi kendaraan: mobil diesel, truck, dan alat berat.',body,'find',cr=[('Find Your Part',None)],search=True)
def apps_pages():
    R='../'
    cards=''.join('<a class="app rv" href="%s/" data-track="select_application" data-label="%s"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg><small>%s</small><h3>%s</h3><p>%s</p><span class="go">%d produk →</span></a>'%(a['slug'],a['name'],a['ic'],a['tag'],a['name'],a['desc'],cnt(veh=a['name'])) for a in APPS)
    body='<div class="wrap pagehead"><span class="kick">Applications</span><h1>Built for <em>your operation</em></h1><p>Pilih jenis kendaraan untuk melihat produk berdasarkan data aplikasi.</p></div><section class="dark-sec" style="padding:48px 0 64px"><div class="wrap"><div class="appg">%s</div></div></section>'%cards
    put('applications/index.html',1,'Applications | Sparepart Diesel untuk Mobil, Truck, dan Alat Berat | Dipo Diesel','Temukan komponen injeksi diesel Dipo Diesel berdasarkan aplikasi: mobil diesel, truck dan bus, serta alat berat.',body,'apps',cr=[('Applications',None)])
    for a in APPS:
        ps=[p for p in PRODUCTS if a['name'] in p['veh']]; R='../../'
        grid='<div class="grid">%s</div>'%''.join(card(p,R) for p in ps) if ps else '<div class="empty"><b>Produk sedang divalidasi</b>Data produk untuk %s sedang disiapkan. Tanyakan langsung ke tim DIPO.<br>%s</div>'%(e(a['name']),wa_a('Halo DIPO, saya mencari part untuk %s.'%a['name'],'Tanya via WhatsApp','btn red sm'))
        body='<div class="wrap pagehead"><span class="kick">Application</span><h1>%s</h1><p>%s</p></div><section style="padding-top:0"><div class="wrap">%s<p class="fnote" style="margin-top:1.4rem"><a href="../" style="text-decoration:underline">← Semua aplikasi</a> · <a href="../../find-your-part/?veh=%s" style="text-decoration:underline">Cari di kategori ini</a></p></div></section>'%(e(a['name']),e(a['desc']),grid,urllib.parse.quote(a['name']))
        put('applications/%s/index.html'%a['slug'],2,'Sparepart %s | Dipo Diesel'%a['name'],'%s Produk Dipo Diesel untuk %s berdasarkan data aplikasi kendaraan.'%(a['desc'],a['name']),body,'apps',cr=[('Applications','applications/'),(a['name'],None)],noindex=not ps)

# ---- form helper
FID=0
def fld(name,label,typ='text',req=False,opts=None,ph='',full=False,rows=None,auto=''):
    global FID
    FID+=1; i='f%d-%s'%(FID,name)
    lb='%s%s'%(e(label),'<b class="rq" aria-hidden="true"> *</b>' if req else '')
    if opts: ctl='<select id="%s" name="%s"%s><option value="">Pilih…</option>%s</select>'%(i,name,' required' if req else '',''.join('<option>%s</option>'%e(o) for o in opts))
    elif typ=='textarea': ctl='<textarea id="%s" name="%s" rows="4" placeholder="%s"%s></textarea>'%(i,name,e(ph),' required' if req else '')
    else: ctl='<input id="%s" name="%s" type="%s" placeholder="%s"%s%s>'%(i,name,typ,e(ph),' required' if req else '',(' autocomplete="%s"'%auto) if auto else '')
    return '<div class="field%s"><label for="%s">%s</label>%s<span class="err">Mohon isi %s dengan benar.</span></div>'%(' full' if full else '',i,lb,ctl,e(label.lower()))
def form(fields,title,event,btn):
    return '<form data-form data-title="%s" data-event="%s" novalidate><div class="hp" aria-hidden="true"><label>Jangan diisi<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div><div class="fgrid">%s</div><div style="margin-top:1.2rem"><button class="btn red" type="submit">%s</button></div><p class="fnote">Pesan akan dibuka di WhatsApp dengan data di atas sudah terisi, lalu Anda tinggal menekan kirim.</p><div class="ok" role="status">WhatsApp dibuka di tab baru. Jika tidak muncul, izinkan pop-up atau hubungi kami langsung.</div></form>'%(e(title),event,''.join(fields),btn)

def distributor_pages():
    act=[d for d in DISTS if d.get('status') in ('aktif','active')]
    lst=('<div class="dist">%s</div>'%''.join('<div class="d"><span class="lb">Authorized Distributor</span><h3 style="font-size:1.5rem;margin:.5rem 0 .2rem">%s</h3><p style="font-size:.9rem;color:#565B62">%s</p>%s</div>'%(e(d['nama']),e(', '.join(d.get('wilayah',[]))),wa_a('Halo %s, saya ingin bertanya produk DIPO.'%d['nama'],'WhatsApp distributor','btn red sm','whatsapp_click').replace(wa_url('Halo %s, saya ingin bertanya produk DIPO.'%d['nama']),wa_url('Halo %s, saya ingin bertanya produk DIPO.'%d['nama'],d['wa']))) for d in act)) if act else '<div class="note" style="margin-top:0">Daftar distributor resmi belum dipublikasikan. Sementara itu, permintaan Anda diteruskan lewat WhatsApp principal DIPO Naxtech, dan tim kami akan menghubungkan Anda dengan distributor terdekat.</div>'
    body='''<div class="wrap pagehead"><span class="kick">Distributor network</span><h1>Find a <em>distributor</em></h1><p>Alur penjualan DIPO: principal → distributor resmi → bengkel, toko sparepart, dan fleet.</p></div>
<section style="padding-top:0"><div class="wrap"><div class="flow"><div>DIPO Naxtech<br><small style="font-weight:400">Principal</small></div><i>→</i><div>Authorized Distributor</div><i>→</i><div>Bengkel · Toko sparepart · Fleet</div></div>
<div class="two" style="margin-top:2rem"><div class="card"><h2>Cari distributor di wilayah Anda</h2><p>Tulis kota atau provinsi Anda. Jika distributor di wilayah tersebut sudah terdaftar, pesan diarahkan ke sana; jika belum, ke principal.</p>%s</div><div>%s</div></div></div></section>'''%(
        form([fld('wilayah','Kota / provinsi',req=True,ph='Contoh: Surabaya, Jawa Timur',full=True,auto='address-level2'),fld('nama','Nama',ph='Nama Anda',auto='name'),fld('kebutuhan','Kebutuhan',ph='Part / produk yang dicari')],'Halo DIPO, saya ingin mencari distributor terdekat:','find_distributor','Hubungi via WhatsApp'),lst)
    put('find-distributor/index.html',1,'Distributor Network | Find Distributor Dipo Diesel di Indonesia','Temukan distributor Dipo Diesel di wilayah Anda atau hubungi principal DIPO Naxtech untuk informasi produk dan ketersediaan.',body,'dist',cr=[('Distributor Network',None)])
    ben=[('Brand & katalog','Informasi brand, katalog produk, dan referensi part number untuk dipakai penjualan.'),('Dukungan principal','Bantuan identifikasi part dan dukungan teknis dari tim DIPO.'),('Pasokan','Informasi pasokan dan ketersediaan melalui jalur distribusi resmi.'),('Peluang kemitraan','Diskusi kemitraan untuk wilayah dan segmen yang Anda layani.')]
    body='''<div class="wrap pagehead"><span class="kick">Distributor recruitment</span><h1>Become a <em>distributor</em></h1><p>Untuk toko sparepart, distributor, dan reseller yang ingin memasarkan produk Dipo Diesel di wilayah Anda.</p></div>
<section style="padding-top:0"><div class="wrap two"><div><ul class="ben">%s</ul></div><div class="card"><h2>Daftar sebagai distributor</h2><p>Isi data singkat berikut. Tim DIPO akan menghubungi Anda.</p>%s</div></div></section>'''%(
        ''.join('<li><b>%s</b>%s</li>'%b for b in ben),
        form([fld('nama','Nama lengkap',req=True,auto='name'),fld('usaha','Nama usaha',req=True,auto='organization'),fld('jenis','Jenis usaha',req=True,opts=['Distributor / reseller','Toko sparepart','Bengkel','Fleet / industri','Lainnya']),fld('wilayah','Kota / provinsi',req=True),fld('wa','WhatsApp',typ='tel',req=True,ph='08xxxxxxxxxx',auto='tel'),fld('email','Email',typ='email',auto='email'),fld('pesan','Catatan',typ='textarea',full=True,ph='Segmen pelanggan, wilayah layanan, dll.')],'Halo DIPO, saya ingin mendaftar sebagai distributor:','distributor_registration','Kirim pendaftaran'))
    put('become-a-distributor/index.html',1,'Become a Distributor | Daftar Distributor Dipo Diesel','Daftar menjadi distributor Dipo Diesel. Dapatkan informasi brand, katalog, dukungan principal, dan peluang kemitraan dari DIPO Naxtech.',body,'dist',cr=[('Distributor Network','find-distributor/'),('Become a Distributor',None)])

def support_page():
    steps='<ol class="steps" style="padding:0"><li><b>Siapkan data</b><span>Part number, foto part, atau tipe mesin dan unit.</span></li><li><b>Cari atau kirim</b><span>Gunakan Find Your Part, atau kirim foto lewat WhatsApp.</span></li><li><b>Konfirmasi</b><span>Tim DIPO membantu memeriksa kecocokan dan ketersediaan.</span></li></ol>'
    body='''<div class="wrap pagehead"><span class="kick">Technical support</span><h1>Technical <em>support</em></h1><p>Bantuan memilih part, memeriksa kecocokan, dan permintaan penawaran untuk kebutuhan fleet dan industri.</p></div>
<section style="padding-top:0"><div class="wrap">%s
<div class="two" style="margin-top:2.4rem"><div class="card" id="kontak"><h2>Contact</h2><p>Pertanyaan produk dan dukungan teknis.</p>%s<p class="fnote" style="margin-top:1.4rem">WhatsApp <a href="%s" style="text-decoration:underline" data-track="whatsapp_click">%s</a> · <a href="mailto:%s" style="text-decoration:underline">%s</a></p></div>
<div class="card" id="quotation"><h2>Request a quotation</h2><p>Untuk fleet, tambang, perkebunan, konstruksi, dan pembelian rutin.</p>%s</div></div></div></section>'''%(steps,
        form([fld('nama','Nama',req=True,auto='name'),fld('wa','WhatsApp',typ='tel',req=True,ph='08xxxxxxxxxx',auto='tel'),fld('email','Email',typ='email',auto='email'),fld('pesan','Pertanyaan',typ='textarea',req=True,full=True,ph='Part number, foto part, atau tipe unit/mesin')],'Halo DIPO, saya ingin bertanya (technical support):','contact_form','Kirim pertanyaan'),
        wa_url('Halo DIPO, saya ingin bertanya tentang produk.'),e(S['wa_display']),S['email'],S['email'],
        form([fld('nama','Nama',req=True,auto='name'),fld('perusahaan','Perusahaan',req=True,auto='organization'),fld('wa','WhatsApp',typ='tel',req=True,ph='08xxxxxxxxxx',auto='tel'),fld('email','Email',typ='email',auto='email'),fld('sektor','Sektor',opts=['Logistik / transportasi','Tambang','Perkebunan','Konstruksi','Lainnya']),fld('jumlah','Estimasi jumlah',ph='Contoh: 10 unit / bulan'),fld('produk','Part number / produk yang dibutuhkan',typ='textarea',req=True,full=True,ph='Satu baris per item')],'Halo DIPO, saya ingin meminta penawaran:','request_quotation','Kirim permintaan penawaran'))
    put('technical-support/index.html',1,'Technical Support & Request Quotation | Dipo Diesel','Bantuan teknis pemilihan part diesel, kontak DIPO, dan permintaan penawaran untuk fleet dan industri.',body,'support',cr=[('Technical Support',None)])

def about_page():
    body='''<div class="wrap pagehead"><span class="kick">About us</span><h1>About <em>DIPO Naxtech</em></h1><p>Principal sparepart diesel dengan brand produk sendiri: Dipo Diesel.</p></div>
<section style="padding-top:0"><div class="wrap prose"><div class="flow"><div>DIPO Naxtech<br><small style="font-weight:400">Principal / company</small></div><i>→</i><div>Authorized Distributor</div><i>→</i><div>Bengkel · Toko sparepart · Fleet</div></div>
<h2>Siapa kami</h2><p>DIPO Naxtech adalah principal yang menghadirkan brand produk Dipo Diesel untuk kebutuhan komponen sistem bahan bakar diesel. Website ini berfungsi sebagai pusat informasi produk dan penghubung pelanggan dengan jaringan distribusi, bukan toko online.</p>
<h2>Fokus kami</h2><ul><li><b>Fokus tunggal:</b> sistem injeksi bahan bakar diesel.</li><li><b>Ketahanan:</b> dirancang untuk kondisi operasional berat.</li><li><b>Presisi:</b> menjaga efisiensi bahan bakar dan tenaga mesin.</li></ul>
<h2>Jangkauan</h2><p>DIPO hadir di Indonesia sejak 2018, dan memiliki jaringan pasar di 7 negara Asia Tenggara serta 6 kawasan lain.</p>
<p style="margin-top:1.4rem"><a class="btn red" href="../products/">Lihat produk</a> <a class="btn ghost" href="../technical-support/#kontak">Hubungi kami</a></p></div></section>'''
    put('about/index.html',1,'About DIPO Naxtech | Principal Dipo Diesel','DIPO Naxtech adalah principal sparepart diesel dengan brand produk Dipo Diesel, melayani bengkel, toko sparepart, dan fleet melalui jaringan distributor.',body,'about',cr=[('About Us',None)])

def legal_pages():
    warn='<div class="note" style="margin:0 0 1.4rem"><b>Draf.</b> Teks ini adalah kerangka awal dan perlu ditinjau oleh pihak legal DIPO Naxtech sebelum website dipublikasikan.</div>'
    body='''<div class="wrap pagehead"><span class="kick">Legal</span><h1>Privacy <em>policy</em></h1></div><section style="padding-top:0"><div class="wrap prose">%s
<h2>Data yang kami terima</h2><p>Saat Anda mengisi formulir, kami menerima data yang Anda tulis, seperti nama, nama usaha, nomor WhatsApp, email, dan isi pertanyaan. Formulir membuka WhatsApp dengan pesan yang sudah terisi; pesan baru terkirim setelah Anda menekannya sendiri.</p>
<h2>Penggunaan data</h2><p>Data dipakai untuk menjawab pertanyaan, memberi informasi produk dan ketersediaan, serta menghubungkan Anda dengan distributor. Kami tidak menjual data Anda.</p>
<h2>Analitik</h2><p>Website dapat memakai Google Analytics dan Google Tag Manager untuk memahami penggunaan situs, termasuk klik tombol WhatsApp dan pengiriman formulir. Data ini bersifat agregat.</p>
<h2>Kontak</h2><p>Pertanyaan tentang privasi dapat dikirim ke %s.</p></div></section>'''%(warn,S['email'])
    put('privacy-policy/index.html',1,'Privacy Policy | Dipo Diesel','Kebijakan privasi website Dipo Diesel by DIPO Naxtech (draf).',body,'',cr=[('Privacy Policy',None)])
    body='''<div class="wrap pagehead"><span class="kick">Legal</span><h1>Terms &amp; <em>conditions</em></h1></div><section style="padding-top:0"><div class="wrap prose">%s
<h2>Sifat website</h2><p>Website ini adalah katalog dan pusat informasi produk B2B. Tidak ada pembelian atau pembayaran online.</p>
<h2>Informasi produk</h2><p>Part number, aplikasi, dan spesifikasi ditampilkan sebagai referensi. Kecocokan, harga, dan ketersediaan stok harus dikonfirmasi dengan tim DIPO atau distributor sebelum pemesanan. Data dapat berubah tanpa pemberitahuan.</p>
<h2>Merek</h2><p>DIPO, DIPO Naxtech, dan Dipo Diesel adalah merek yang bersangkutan. Merek dan nomor referensi pihak lain dipakai hanya untuk identifikasi kecocokan.</p>
<h2>Kontak</h2><p>Pertanyaan dapat dikirim ke %s.</p></div></section>'''%(warn,S['email'])
    put('terms-and-conditions/index.html',1,'Terms & Conditions | Dipo Diesel','Syarat dan ketentuan penggunaan website Dipo Diesel by DIPO Naxtech (draf).',body,'',cr=[('Terms & Conditions',None)])

def e404():
    body='<div class="wrap pagehead" style="padding:4rem 0"><span class="kick">404</span><h1>Halaman <em>tidak ditemukan</em></h1><p>Halaman yang Anda cari tidak ada atau sudah dipindahkan.</p><p style="margin-top:1.4rem"><a class="btn red" href="/">Ke beranda</a> <a class="btn ghost" href="/find-your-part/">Find Your Part</a></p></div>'
    write('404.html',layout(0,'Halaman tidak ditemukan | Dipo Diesel','Halaman tidak ditemukan.','404.html',body,noindex=True,root='/'))

# ---- jalankan
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
shutil.copytree(os.path.join(HERE,'img'),os.path.join(OUT,'img'))
os.makedirs(os.path.join(OUT,'assets'))
shutil.copy(os.path.join(HERE,'assets','style.css'),OUT+'/assets/')
shutil.copy(os.path.join(HERE,'assets','app.js'),OUT+'/assets/')
cfg={'wa':WA,'gtm':S.get('gtm',''),'ga4':S.get('ga4',''),'distributors':DISTS}
write('assets/config.js','window.DIPO_CONFIG=%s;\n'%json.dumps(cfg,ensure_ascii=False))
write('assets/products.js','window.DIPO_CATS=%s;\nwindow.DIPO_PRODUCTS=%s;\n'%(json.dumps([{'name':c['name'],'slug':c['slug']} for c in CATS],ensure_ascii=False),json.dumps(PRODUCTS,ensure_ascii=False)))
home(); products_index(); category_pages(); product_pages(); find_page(); apps_pages(); distributor_pages(); support_page(); about_page(); legal_pages(); e404()
write('robots.txt','User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n'%DOM)
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'%''.join('<url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n'%(DOM,c,TODAY) for c in PAGES))
print('OK',len(PAGES),'halaman terindeks ->',OUT)
