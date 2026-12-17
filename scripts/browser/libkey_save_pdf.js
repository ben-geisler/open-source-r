// Save one paywalled paper through a library's LibKey page, as osr__<DOI>.pdf.
//
// Where it runs: in a browser that is signed in to the library's proxy, driven
// either by hand (paste the steps into the developer console) or by a browser
// agent. One paper at a time.
//
// INSTITUTION-SPECIFIC: the library number in the LibKey address. 269 is the
// University of Oslo Library. Another institution replaces it with its own
// LibKey library id (shown in the address after choosing the library at
// https://libkey.io). Everything else is the same for any LibKey library.
//
// Rules that were followed, and should be:
//  - If the landing page shows a bot check or CAPTCHA, stop. Do not interact with
//    it; record the paper in data/manifest/queries.csv for a person to fetch.
//  - Check that the page you land on is the article you asked for (the DOI or the
//    publisher's article id in the address). Publisher pages also carry PDF links
//    of other articles; on ScienceDirect the first "View PDF" link on a page was
//    once that of a different article.
//  - Only files that start with %PDF are saved.
// Afterwards: move the file from the browser's download folder to
// data/cache/browser_downloads/ and run scripts/08_place_browser_pdfs.py, which
// checks the title on the first pages before filing it.

// ---- Step 0: open the LibKey page for the DOI -----------------------------------
// https://libkey.io/libraries/269/<DOI>

// ---- Step 1: on the LibKey page, follow "Download PDF" if it is offered ---------
await new Promise(r=>setTimeout(r,4500));
const a=[...document.querySelectorAll('a')].find(a=>/download pdf/i.test(a.innerText||''));
const opts=[...document.querySelectorAll('a')].map(a=>(a.innerText||'').trim()).filter(t=>/pdf|article link|access|unavailable|request/i.test(t)).slice(0,6);
if(a){ setTimeout(()=>{location.href=a.href},50); }
({hasPdf:!!a, opts, note:(document.body.innerText.match(/(not available|no full text|interlibrary|request this)/i)||[''])[0]})

// ---- Step 2: on the page it lands on, save the PDF under the expected name ------
// Set NAME to osr__<DOI with "/" replaced by "_">.pdf
await new Promise(r=>setTimeout(r,7000));
const NAME='osr__10.1016_j.jval.2024.03.008.pdf';
const save=async(u)=>{try{const r=await fetch(u,{credentials:'include'}); const b=await r.blob(); const m=String.fromCharCode(...new Uint8Array(await b.slice(0,5).arrayBuffer())); if(m==='%PDF-'){const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=NAME; (document.body||document.documentElement).appendChild(a); a.click(); a.remove(); return {ok:true,bytes:b.size};} return {ok:false,status:r.status,magic:m};}catch(e){return {ok:false,err:String(e).slice(0,80)}}};
const txt=(document.body&&document.body.innerText||'').slice(0,1500);
const blocked=/just a moment|verify you are human|captcha|are you a robot/i.test(document.title+' '+txt);
const login=/sign in|log in|feide|institutional login/i.test(document.title);
let res=blocked?{ok:false,skipped:'challenge'}:await save(location.href);
({site:location.hostname.split('.').slice(-2).join('.'), title:document.title.slice(0,60), blocked, login, res})
// If the landing page is an article page and not the PDF itself, res.ok is false:
// find the PDF link of THIS article on the page and call save() with its address.
