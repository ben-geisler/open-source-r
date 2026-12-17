// Export the full texts attached to a Covidence review as one zip download.
//
// Where it runs: in the browser of a signed-in member of the review, on the
// Extraction page (https://app.covidence.org/reviews/<review id>/extraction/index),
// pasted into the developer console one step at a time. It only reads: nothing in
// Covidence is changed.
//
// Why a script: Covidence has no bulk download of full texts. Each "View full
// text" panel holds links to the uploaded files; the links are signed and expire.
// The script fetches every file inside the page and hands the browser ONE zip, so
// no signed address is copied out of the browser or written anywhere.
//
// Result: covidence_fulltext_<review id>.zip with <Covidence number>/NN__<original
// file name> and covidence_fulltext_index.json (what was fetched, reference URLs
// shown on each card). Move it to data/raw/, unzip to data/raw/covidence_fulltext/,
// then run scripts/03_place_covidence_pdfs.py.
//
// These are the three steps as they were run on 17 December 2026 for review 757586
// (48 files, 81.6 MB, none failed). The script depends on the wording and layout
// of the Covidence page on that day ("Load more", "View full text", "Add full
// text", headings that start with "#<number>"); expect to adjust it. Change the
// review number in the zip name in step 3. Nothing here is specific to an institution.

// ---- Step 1: press "Load more" until every study is on the page ----------------
const sleep=ms=>new Promise(r=>setTimeout(r,ms)); let clicks=0; for(let i=0;i<30;i++){ const lm=[...document.querySelectorAll('button,a')].find(e=>(e.innerText||'').trim()==='Load more'); if(!lm) break; lm.click(); clicks++; await sleep(2500);} const n=()=>[...document.querySelectorAll('button')].filter(e=>/^(View|Hide) full text$/.test((e.innerText||'').trim())).length; ({clicks, viewBtns:n(), heads:[...document.querySelectorAll('h1,h2,h3,h4')].map(h=>h.innerText.trim()).filter(t=>/^#\d+/.test(t)).length})

// ---- Step 2: find the study cards and open every "View full text" panel ---------
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
// find study title nodes
const all=[...document.querySelectorAll('*')].filter(e=>e.children.length===0 && /^#\d+\s+–\s+/.test((e.textContent||'').trim()));
// container = nearest ancestor containing an 'Add full text' button
const cards=all.map(h=>{let c=h; while(c && ![...c.querySelectorAll('button')].some(b=>(b.innerText||'').trim()==='Add full text')) c=c.parentElement; return {h,c};});
// expand all
for(const {c} of cards){ const b=[...c.querySelectorAll('button')].find(b=>(b.innerText||'').trim()==='View full text'); if(b){b.click(); await sleep(150);} }
await sleep(4000);
window.__cards=cards;
const out=cards.map(({h,c})=>{ const as=[...c.querySelectorAll('a')].filter(a=>a.href && !a.href.startsWith(location.origin)); return {id:h.textContent.trim().slice(0,40), hasView: [...c.querySelectorAll('button')].some(b=>/^(View|Hide) full text$/.test((b.innerText||'').trim())), refs: as.filter(a=>!a.host.includes('amazonaws')).map(a=>a.host+a.pathname), files: as.filter(a=>a.host.includes('amazonaws')).map(a=>decodeURIComponent(a.pathname.split('/').pop())), labels:(c.innerText.match(/Primary PDF|Supplementary|Other/g)||[]).join(',')};});
({n:out.length, withView: out.filter(o=>o.hasView).length, nfiles: out.reduce((s,o)=>s+o.files.length,0), out: JSON.stringify(out)})

// ---- Step 3: fetch every file inside the page, build a stored zip, download it --
const crcT=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0;}return t;})();
const crc32=u=>{let c=0xFFFFFFFF;for(let i=0;i<u.length;i++)c=crcT[(c^u[i])&0xFF]^(c>>>8);return (c^0xFFFFFFFF)>>>0;};
const enc=new TextEncoder();
const entries=[]; const log=[];
for(const {h,c} of window.__cards){
  const id=h.textContent.trim().split(' ')[0].replace('#','');
  const as=[...c.querySelectorAll('a')].filter(a=>a.host && a.host.includes('amazonaws'));
  let k=0;
  for(const a of as){
    k++; const name=decodeURIComponent(a.pathname.split('/').pop());
    // label text near link
    const row=a.closest('li,tr,div'); const label=(row&&row.parentElement? row.parentElement.innerText:'').includes('Primary PDF')?'':'';
    try{ const r=await fetch(a.href); if(!r.ok) throw new Error('HTTP '+r.status); const u=new Uint8Array(await r.arrayBuffer());
      entries.push({name:id+'/'+String(k).padStart(2,'0')+'__'+name, data:u}); log.push({id,name,bytes:u.length,type:r.headers.get('content-type'),ok:true});
    }catch(e){ log.push({id,name,ok:false,err:String(e)}); }
  }
}
const meta=window.__cards.map(({h,c})=>{ const as=[...c.querySelectorAll('a')].filter(a=>a.href && !a.href.startsWith(location.origin)); return {header:h.textContent.trim(), hasFullTextPanel:[...c.querySelectorAll('button')].some(b=>/^(View|Hide) full text$/.test((b.innerText||'').trim())), referenceUrls: as.filter(a=>!a.host.includes('amazonaws')).map(a=>a.origin+a.pathname+a.hash), files: as.filter(a=>a.host.includes('amazonaws')).map(a=>decodeURIComponent(a.pathname.split('/').pop())), panelText:(()=>{const t=c.innerText; const i=t.indexOf('References'); return i>=0? t.slice(i, i+1500):'';})()};});
entries.push({name:'covidence_fulltext_index.json', data:enc.encode(JSON.stringify({log,meta},null,1))});
// build zip (stored)
const parts=[]; const central=[]; let off=0;
const w16=(v,dv,o)=>dv.setUint16(o,v,true), w32=(v,dv,o)=>dv.setUint32(o,v,true);
for(const e of entries){ const nm=enc.encode(e.name); const crc=crc32(e.data);
  const lh=new DataView(new ArrayBuffer(30)); w32(0x04034b50,lh,0); w16(20,lh,4); w16(0x0800,lh,6); w16(0,lh,8); w16(0,lh,10); w16(0x21,lh,12); w32(crc,lh,14); w32(e.data.length,lh,18); w32(e.data.length,lh,22); w16(nm.length,lh,26); w16(0,lh,28);
  parts.push(new Uint8Array(lh.buffer), nm, e.data);
  const ch=new DataView(new ArrayBuffer(46)); w32(0x02014b50,ch,0); w16(20,ch,4); w16(20,ch,6); w16(0x0800,ch,8); w16(0,ch,10); w16(0,ch,12); w16(0x21,ch,14); w32(crc,ch,16); w32(e.data.length,ch,20); w32(e.data.length,ch,24); w16(nm.length,ch,28); w16(0,ch,30); w16(0,ch,32); w16(0,ch,34); w16(0,ch,36); w32(0,ch,38); w32(off,ch,42);
  central.push(new Uint8Array(ch.buffer), nm); off+=30+nm.length+e.data.length; }
const cdSize=central.reduce((s,u)=>s+u.length,0);
const eo=new DataView(new ArrayBuffer(22)); w32(0x06054b50,eo,0); w16(0,eo,4); w16(0,eo,6); w16(entries.length,eo,8); w16(entries.length,eo,10); w32(cdSize,eo,12); w32(off,eo,16); w16(0,eo,20);
const blob=new Blob([...parts,...central,new Uint8Array(eo.buffer)],{type:'application/zip'});
const url=URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download='covidence_fulltext_757586.zip'; document.body.appendChild(a); a.click(); a.remove();
window.__log=log;
({files:log.length, ok:log.filter(l=>l.ok).length, failed:log.filter(l=>!l.ok).map(l=>l.id+':'+l.err), totalMB:(blob.size/1e6).toFixed(1), types:[...new Set(log.map(l=>l.type))]})
