/* All filtering stays in the document. Only the chosen bingo square enters the URL query. */
(() => {
  'use strict';
  const one = selector => document.querySelector(selector);
  const many = selector => [...document.querySelectorAll(selector)];
  const fold = text => text.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f'’“”"]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const bar = one('#archive'), query = one('#q'), toggle = one('#bingo'), board = one('#board');
  const active = one('.active'), tally = one('.tally'), reset = one('#reset');
  const buttons = many('[data-phrase]');
  const names = new Map(many('.square').map(el => [el.dataset.phrase, el.querySelector('span').textContent]));
  const cards = many('.clips .clip').map(el => {
    const tags = el.dataset.tags.split(' ');
    const text = [...el.querySelectorAll('.meta span,dt,.incident,.response,.stamp')].map(a => a.textContent).join(' ');
    return {el,tags, body:fold([text,el.dataset.note,...tags.map(t=>names.get(t))].join(' '))};
  });
  let chosen='';
  function reveal(show) {
    board.hidden = !show;
    toggle.setAttribute('aria-expanded',String(show));
    one('.plus').textContent = show ? '−' : '+';
  }
  function update() {
    const raw = query.value.trim();
    const words = fold(raw).split(' ').filter(Boolean);
    let n = 0;
    for (const c of cards) {
      const yes=(!chosen||c.tags.includes(chosen)) && words.every(w=>c.body.includes(w)) && (!raw || words.length>0);
      c.el.hidden=!yes;
      if (yes) n++;
    }
    for (const btn of buttons) {
      if (btn.dataset.phrase === chosen) btn.setAttribute('aria-current','true');
      else btn.removeAttribute('aria-current');
    }
    tally.textContent = n + (n===1?' file':' files');
    one('#empty').hidden = n>0;
    active.hidden = !chosen && !raw;
    one('.current').textContent = [names.get(chosen),raw ? '“'+raw+'”' : ''].filter(Boolean).join(' / ');
  }
  function save(push) {
    if(!/^https?:$/.test(location.protocol)) return;
    const url = new URL(location.href);
    url.search='';
    if(chosen) url.searchParams.set('bingo',chosen);
    url.hash='archive';
    try { history[push?'pushState':'replaceState']({term:query.value},'',url); } catch (_) { /* Embedded readers may restrict history. */ }
  }
  function load() {
    const key=new URL(location.href).searchParams.get('bingo');
    chosen=names.has(key)?key:'';
    query.value=typeof history.state?.term==='string'?history.state.term.slice(0,100):'';
    reveal(false);update();
    if (location.hash==='#colophon') one('#colophon').open=true;
  }
  function mark() {
    if (!window.anime?.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const els = many('.clip:not([hidden]) .imprint').slice(0,2);
    if (els.length) window.anime.animate(els,{scale:[1.08,1],opacity:[0.65,1],duration:210,ease:'outQuad'});
  }
  for (const button of buttons) {
    button.addEventListener('click', e => {
      if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey) return;
      e.preventDefault();
      const k=button.dataset.phrase;
      chosen=chosen===k?'':k;
      query.value='';
      reveal(false);update();save(true);
      (chosen ? reset : toggle).focus({preventScroll:true});
      bar.scrollIntoView({block:'start'});mark();
    });
  }
  toggle.addEventListener('click',()=>{reveal(board.hidden);if(!board.hidden)bar.scrollIntoView({block:'start'});});
  reset.addEventListener('click',()=>{chosen='';query.value='';reveal(false);update();save(true);toggle.focus({preventScroll:true});});
  query.addEventListener('input',()=>{update();save(false);});
  query.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();query.blur();bar.scrollIntoView({block:'start'});}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!board.hidden){reveal(false);toggle.focus();}});
  window.addEventListener('popstate',load);
  one('.clock').addEventListener('click',()=>{one('#colophon').open=true;});
  one('.search').hidden=false;toggle.hidden=false;load();
})();
