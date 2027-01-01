(() => {
  const root=document.documentElement;
  const media=window.matchMedia('(prefers-color-scheme: dark)');
  const theme=document.querySelector('[data-theme-toggle]');
  let saved;
  try { saved=localStorage.getItem('nevos-theme'); } catch (_) {}
  const apply=value=>{
    root.dataset.theme=value;
    if(theme){
      theme.textContent=value==='dark'?'☀':'☾';
      const label=value==='dark'?'Switch to light theme':'Switch to dark theme';
      theme.setAttribute('aria-label',label);theme.title=label;
    }
    const meta=document.querySelector('meta[name="theme-color"]');
    if(meta)meta.content=value==='dark'?'#121d27':'#f8fafb';
  };
  apply(saved==='dark'||saved==='light'?saved:media.matches?'dark':'light');
  theme?.addEventListener('click',()=>{
    saved=root.dataset.theme==='dark'?'light':'dark';apply(saved);
    try{localStorage.setItem('nevos-theme',saved);}catch(_){}
  });
  media.addEventListener('change',e=>{if(!saved)apply(e.matches?'dark':'light')});
  const toggle=document.querySelector('[data-menu-toggle]'),nav=document.querySelector('#primary-nav');
  const close=()=>{nav?.classList.remove('open');if(toggle){toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-label','Open menu');toggle.textContent='☰'}};
  toggle?.addEventListener('click',()=>{
    if(nav.classList.contains('open')){close();return;}
    nav.classList.add('open');toggle.setAttribute('aria-expanded','true');toggle.setAttribute('aria-label','Close menu');toggle.textContent='×';
    nav.querySelector('a')?.focus();
  });
  nav?.querySelectorAll('a').forEach(a=>a.addEventListener('click',close));
  document.addEventListener('click',e=>{if(nav?.classList.contains('open')&&!e.target.closest('.site-header'))close()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav?.classList.contains('open')){close();toggle.focus()}});
  window.matchMedia('(min-width: 721px)').addEventListener('change',e=>{if(e.matches)close()});
  const search=document.querySelector('#topic-search');
  if(search){
    const items=[...document.querySelectorAll('.search-item')],status=document.querySelector('#search-status'),no=document.querySelector('#no-results'),clear=document.querySelector('.clear-search');
    const filter=()=>{
      const query=search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
      let count=0;
      items.forEach(item=>{const hay=(item.textContent+' '+item.dataset.keywords).toLowerCase();const match=query.every(term=>hay.includes(term));item.hidden=!match;if(match)count++});
      no.hidden=count!==0;clear.hidden=!query.length;
      status.textContent=query.length?count+' matching '+(count===1?'topic':'topics'):'Browse the topics below or type a keyword.';
    };
    search.addEventListener('input',filter);clear.addEventListener('click',()=>{search.value='';filter();search.focus()});
    filter();
  }
  for(const toc of document.querySelectorAll('.side-nav,.chapter-nav')){
    if(!('IntersectionObserver' in window))continue;
    const links=[...toc.querySelectorAll('a[href^="#"]')];
    const sections=links.map(a=>document.getElementById(a.hash.slice(1))).filter(Boolean);
    const observer=new IntersectionObserver(entries=>{
      entries.forEach(entry=>{if(entry.isIntersecting)links.forEach(a=>a.classList.toggle('active',a.hash==='#'+entry.target.id))});
    },{rootMargin:'-20% 0px -65% 0px'});
    sections.forEach(section=>observer.observe(section));
  }
})();
