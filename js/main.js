/* Progressive enhancement only: no framework, no mandatory runtime. */
(() => {
  'use strict';
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) => [...scope.querySelectorAll(selector)];
  $$('img[data-fallback]').forEach(img => img.addEventListener('error',()=> { if(img.src !== new URL(img.dataset.fallback,window.location.href).href) img.src=img.dataset.fallback; }));
  const nav = $('.site-nav');
  // Give a narrow reading viewport its full height. Restore the menu on upward scroll.
  let anchor = 0;
  const updateNav = () => {
    const y = Math.max(0,window.scrollY);
    nav?.classList.toggle('is-scrolled', y > 45);
    if (Math.abs(y-anchor) > 10 || y < 70) {
      nav?.classList.toggle('reading',y > 70 && y > anchor);
      anchor = y;
    }
  };
  updateNav();
  window.addEventListener('scroll', updateNav, { passive: true });

  const menuButton = $('[data-menu-toggle]');
  const menu = $('.mobile-panel');
  const closeMenu = () => {
    if (!menu || !menu.classList.contains('is-open')) return;
    if (menu.contains(document.activeElement)) menuButton.focus({preventScroll:true});
    menu.inert = true;
    menu.classList.remove('is-open');
    document.body.classList.remove('menu-open');
    menuButton?.setAttribute('aria-expanded','false');
    menu?.setAttribute('aria-hidden','true');
  };
  menuButton?.addEventListener('click', () => {
    const open = !menu.classList.contains('is-open');
    menu.inert = !open;
    menu.classList.toggle('is-open',open);
    document.body.classList.toggle('menu-open',open);
    menuButton.setAttribute('aria-expanded',String(open));
    menu.setAttribute('aria-hidden',String(!open));
    if(open) $('nav a',menu)?.focus();
  });
  $$('a',menu || document.createElement('div')).forEach(a => a.addEventListener('click',closeMenu));
  window.addEventListener('keydown', e => { if(e.key==='Escape') closeMenu(); });

  window.matchMedia('(min-width:851px)').addEventListener('change',closeMenu);
  document.addEventListener('keydown',event=>{
    if(event.key!=='Tab'||!menu?.classList.contains('is-open'))return;
    const last = menu.querySelector('nav a:last-child');
    if(!event.shiftKey && document.activeElement===last){
      event.preventDefault();menuButton.focus();
    }else if(event.shiftKey && document.activeElement===menuButton){
      event.preventDefault();last.focus();
    }
  });

  // Optional motion. Content remains visible before enhancement and without JavaScript.
  const motion = window.matchMedia('(prefers-reduced-motion: no-preference)');
  if ('IntersectionObserver' in window && motion.matches) {
    const reveals = new IntersectionObserver(entries=>{
      entries.forEach(({target,isIntersecting})=>{
        if(!isIntersecting)return;
        target.classList.add('entered');
        reveals.unobserve(target);
      });
    },{rootMargin:'0px 0px -3%'});
    $$('main section:not(.front) h2, .showcase-media-card__image, .showcase-photo a, .p-credential, .dkk-role-card, .about-img, .dkk-home-feature__photos').forEach(el=>reveals.observe(el));
    const years = new IntersectionObserver(entries=>{
      entries.forEach(entry=>entry.target.classList.toggle('active',entry.isIntersecting));
    },{rootMargin:'-24% 0px -43%'});
    $$('.timeline-row').forEach(row=>years.observe(row));
  }
})();
