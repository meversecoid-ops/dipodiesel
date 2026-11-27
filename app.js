(function(){
'use strict';
var C=window.DIPO_CONFIG||{}, ROOT=document.body.getAttribute('data-root')||'';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
window.dataLayer=window.dataLayer||[];
function track(ev,data){var o={event:ev};for(var k in (data||{}))o[k]=data[k];window.dataLayer.push(o)}
/* GTM / GA4 (diisi di config.js) */
if(C.gtm){(function(w,d,s,l,i){w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f)})(window,document,'script','dataLayer',C.gtm)}
else if(C.ga4){var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id='+C.ga4;document.head.appendChild(g);window.gtag=function(){window.dataLayer.push(arguments)};gtag('js',new Date());gtag('config',C.ga4)}

function waNum(region){
  var ds=C.distributors||[];
  if(region){var r=region.toLowerCase();for(var i=0;i<ds.length;i++){var d=ds[i];if(d.status!=='aktif'&&d.status!=='active')continue;if((d.wilayah||[]).some(function(w){return r.indexOf(w.toLowerCase())>-1||w.toLowerCase().indexOf(r)>-1}))return d.wa}}
  return C.wa;
}
function waUrl(msg,region){return 'https://wa.me/'+waNum(region)+'?text='+encodeURIComponent(msg)}
function productMsg(p){
  return 'Halo DIPO, saya ingin menanyakan produk:\n\nProduct Name: '+p.name+'\nPart Number: '+(p.pn||'-')+'\nApplication: '+((p.apps&&p.apps.length)?p.apps.join('; '):'-')+'\n\nMohon informasi harga, ketersediaan stok, spesifikasi produk, dan distributor terdekat.\n\nTerima kasih.';
}

/* nav */
var hd=$('header'),nav=$('#nav'),bg=$('#burger');
if(bg)bg.addEventListener('click',function(){var o=nav.classList.toggle('open');bg.setAttribute('aria-expanded',o)});
addEventListener('scroll',function(){hd.classList.toggle('stuck',scrollY>8)},{passive:true});

/* klik tracking */
document.addEventListener('click',function(e){
  var a=e.target.closest('[data-track]'); if(!a)return;
  var d={page:location.pathname};['product','part','label'].forEach(function(k){var v=a.getAttribute('data-'+k);if(v)d[k]=v});
  track(a.getAttribute('data-track'),d);
});
/* copy part number */
document.addEventListener('click',function(e){
  var b=e.target.closest('.cpy'); if(!b)return; e.preventDefault();
  var t=b.getAttribute('data-copy');
  function done(){var o=b.textContent;b.textContent='Tersalin';setTimeout(function(){b.textContent=o},1400)}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,done)}
  else{var x=document.createElement('textarea');x.value=t;document.body.appendChild(x);x.select();try{document.execCommand('copy')}catch(_){ }x.remove();done()}
});

/* reveal */
var rv=$$('.rv');
function inV(el){var r=el.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight*.95}
rv.forEach(function(el){if(inV(el))el.classList.add('in')});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.08});rv.forEach(function(el){if(!el.classList.contains('in'))io.observe(el)})}
else rv.forEach(function(el){el.classList.add('in')});
setTimeout(function(){rv.forEach(function(el){if(inV(el))el.classList.add('in')})},1000);

/* pencarian produk */
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(s){return String(s||'').toLowerCase().replace(/[\s\-\/#.,]/g,'')}
function card(p){
  var ap=(p.apps&&p.apps.length)?p.apps.join('; '):'';
  if(ap.length>110)ap=ap.slice(0,108)+'…';
  var pn=p.pn?'<span class="pn">'+esc(p.pn)+' <button type="button" class="cpy" data-copy="'+esc(p.pn)+'" aria-label="Salin part number">Salin</button></span>':'<span class="pn" style="color:#8a8f96;font-weight:400">Part number sedang divalidasi</span>';
  return '<article class="pc"><a class="ph'+(p.contain?' contain':'')+'" href="'+ROOT+p.url+'" tabindex="-1" aria-hidden="true"><img src="'+ROOT+'img/'+p.img+'" alt="'+esc(p.name+(p.pn?' '+p.pn:'')+' Dipo Diesel')+'" loading="lazy"></a><div class="bd"><span class="cat-l">'+esc(p.cat)+'</span><h3><a href="'+ROOT+p.url+'">'+esc(p.name)+'</a></h3>'+pn+'<p class="ap">'+(ap?'Aplikasi: '+esc(ap):'Aplikasi: sedang divalidasi')+'</p><div class="acts"><a class="btn ghost sm" href="'+ROOT+p.url+'">View Detail</a><a class="btn red sm" target="_blank" rel="noopener" data-track="product_inquiry" data-product="'+esc(p.name)+'" data-part="'+esc(p.pn)+'" href="'+waUrl(productMsg(p))+'">WhatsApp</a></div></div></article>';
}
var sr=$('#sr');
if(sr){
  var P=window.DIPO_PRODUCTS||[], q=$('#q'),cat=$('#cat'),veh=$('#veh'),fuel=$('#fuel'),res=$('#res'),rc=$('#rc');
  function uniq(a){return a.filter(function(v,i){return v&&a.indexOf(v)===i})}
  function fill(sel,vals){vals.forEach(function(v){var o=document.createElement('option');o.textContent=v;sel.appendChild(o)})}
  fill(cat,(window.DIPO_CATS||[]).map(function(c){return c.name}));
  fill(veh,['Mobil Diesel','Truck','Alat Berat']);
  fill(fuel,uniq(P.map(function(p){return p.fuel})));
  var u=new URLSearchParams(location.search);
  if(u.get('q'))q.value=u.get('q'); if(u.get('cat'))cat.value=u.get('cat'); if(u.get('veh'))veh.value=u.get('veh'); if(u.get('fuel'))fuel.value=u.get('fuel');
  var last='';
  function run(userEvent){
    var t=norm(q.value);
    var f=P.filter(function(p){
      var hay=norm([p.name,p.pn,p.oem,p.cat,p.tipe,p.fuel,(p.apps||[]).join(' '),(p.veh||[]).join(' ')].join(' '));
      return (!t||hay.indexOf(t)>-1)&&(!cat.value||p.cat===cat.value)&&(!veh.value||(p.veh||[]).indexOf(veh.value)>-1)&&(!fuel.value||p.fuel===fuel.value);
    });
    rc.textContent=f.length+' produk ditemukan';
    if(f.length){res.innerHTML=f.map(card).join('')}
    else{var term=q.value.trim();var m='Halo DIPO, saya mencari part'+(term?' "'+term+'"':'')+(cat.value?' kategori '+cat.value:'')+(veh.value?' untuk '+veh.value:'')+' dan belum menemukannya di katalog online. Mohon bantuannya.';
      res.innerHTML='<div class="empty"><b>Produk tidak ditemukan</b>Katalog online memuat produk yang sudah divalidasi. Coba ubah kata kunci atau filter, atau tanyakan langsung ke tim DIPO.<br><a class="btn red sm" target="_blank" rel="noopener" data-track="whatsapp_click" href="'+waUrl(m)+'">Tanya via WhatsApp</a></div>'}
    var qs=new URLSearchParams();if(q.value.trim())qs.set('q',q.value.trim());if(cat.value)qs.set('cat',cat.value);if(veh.value)qs.set('veh',veh.value);if(fuel.value)qs.set('fuel',fuel.value);
    history.replaceState(null,'',location.pathname+(qs.toString()?'?'+qs:''));
    var key=qs.toString(); if(userEvent&&key&&key!==last){last=key;track('product_search',{search_term:q.value.trim(),category:cat.value,vehicle:veh.value})}
  }
  var tm;q.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){run(true)},250)});
  [cat,veh,fuel].forEach(function(s){s.addEventListener('change',function(){run(true)})});
  $('#reset').addEventListener('click',function(){q.value='';cat.value='';veh.value='';fuel.value='';run()});
  $('#sform').addEventListener('submit',function(e){e.preventDefault();run(true)});
  run();
}
/* hero search -> halaman pencarian */
var hs=$('#hform');
if(hs)hs.addEventListener('submit',function(e){e.preventDefault();var v=$('#hq').value.trim();location.href=ROOT+'find-your-part/'+(v?'?q='+encodeURIComponent(v):'')});

/* form -> WhatsApp (belum ada backend) */
$$('form[data-form]').forEach(function(f){
  f.addEventListener('submit',function(e){
    e.preventDefault();
    if($('.hp input',f)&&$('.hp input',f).value)return; /* honeypot */
    var ok=true;
    $$('.field',f).forEach(function(fd){
      var el=$('input,select,textarea',fd); if(!el)return;
      var bad=el.required&&!el.value.trim();
      if(!bad&&el.type==='email'&&el.value&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(el.value))bad=true;
      if(!bad&&el.name==='wa'&&el.value&&!/^[0-9+\s\-]{8,18}$/.test(el.value))bad=true;
      fd.classList.toggle('bad',bad); if(bad)ok=false;
    });
    if(!ok){var b=$('.bad input,.bad select,.bad textarea',f);if(b)b.focus();return}
    var lines=[f.getAttribute('data-title')||'Halo DIPO, saya ingin menghubungi tim DIPO.',''];
    var region='';
    $$('input,select,textarea',f).forEach(function(el){
      if(!el.name||el.closest('.hp')||!el.value.trim())return;
      var lb=el.closest('.field').querySelector('label').childNodes[0].textContent.trim();
      lines.push(lb+': '+el.value.trim());
      if(el.name==='wilayah')region=el.value;
    });
    lines.push('','Terima kasih.');
    var ev=f.getAttribute('data-event'); if(ev)track(ev,{page:location.pathname});
    var url=waUrl(lines.join('\n'),region);
    var w=window.open(url,'_blank','noopener'); if(!w)location.href=url;
    var ok2=$('.ok',f); if(ok2)ok2.classList.add('show');
  });
});
})();
