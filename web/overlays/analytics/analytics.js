/* Portable Brain: basic, opt-in GA4. No tag on local-copy or receipt screens. */
(() => {
  'use strict';
  const ID = 'G-3V2RL7W2WC', KEY = 'pb_analytics_consent_v1', MAX_AGE = 15552000;
  const HOST = 'portablebrain.mirloapps.es';
  if (location.hostname !== HOST) return;
  const en = document.documentElement.lang === 'en';
  const words = en ? {
    title: 'Optional analytics', text: 'May we use Google Analytics to measure visits to these public pages? We do not measure local-copy or receipt screens, file contents, or forms. Nothing is sent to Google until you accept.',
    accept: 'Accept', reject: 'Reject', settings: 'Analytics settings', privacy: 'Privacy', saved: 'Current choice: ', yes: 'accepted', no: 'rejected'
  } : {
    title: 'Analítica opcional', text: '¿Podemos usar Google Analytics para medir visitas a estas páginas públicas? No medimos las pantallas de copia local o recibos, contenidos de archivos ni formularios. No se envía nada a Google hasta que aceptes.',
    accept: 'Aceptar', reject: 'Rechazar', settings: 'Ajustes de analítica', privacy: 'Privacidad', saved: 'Elección actual: ', yes: 'aceptada', no: 'rechazada'
  };
  const privacy = en ? '/privacy-en.html' : '/privacy.html';
  let loaded = false, panel;
  function choice() {
    try {
      const v = JSON.parse(localStorage.getItem(KEY));
      return v && ['granted', 'denied'].includes(v.value) && Date.now() - v.at < MAX_AGE * 1000 ? v.value : null;
    } catch (_) { return null; }
  }
  function eraseCookies() {
    document.cookie.split(';').forEach(part => {
      const name = part.split('=')[0].trim();
      if (name === '_pb_ga' || name.startsWith('_pb_ga_')) {
        document.cookie = name + '=; Max-Age=0; Path=/; Secure; SameSite=Lax';
      }
    });
  }
  function enable() {
    if (loaded) return;
    loaded = true;
    window['ga-disable-' + ID] = false;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'});
    window.gtag('set', {page_location: 'https://' + HOST + location.pathname, page_referrer: '', page_title: 'Portable Brain | ' + location.pathname, cookie_domain: 'none', cookie_prefix: '_pb', cookie_expires: MAX_AGE, cookie_update: false, allow_google_signals: false, allow_ad_personalization_signals: false});
    window.gtag('js', new Date());
    window.gtag('config', ID, {
      send_page_view: false,
      page_location: 'https://' + HOST + location.pathname,
      page_referrer: '', page_title: 'Portable Brain | ' + location.pathname,
      ignore_referrer: true, allow_google_signals: false, allow_ad_personalization_signals: false,
      cookie_domain: 'none', cookie_prefix: '_pb', cookie_expires: MAX_AGE,
      cookie_update: false, cookie_flags: 'SameSite=Lax;Secure'
    });
    window.gtag('event', 'page_view', {send_to: ID, page_location: 'https://' + HOST + location.pathname, page_referrer: '', page_title: 'Portable Brain | ' + location.pathname});
    const tag = document.createElement('script');
    tag.async = true; tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    tag.referrerPolicy = 'no-referrer'; document.head.appendChild(tag);
  }
  function save(value) {
    try { localStorage.setItem(KEY, JSON.stringify({value, at: Date.now()})); } catch (_) {}
    if (value === 'granted') { panel.remove(); enable(); }
    else {
      window['ga-disable-' + ID] = true;
      eraseCookies(); panel.remove();
      // Reload unloads all Google code and its timers after withdrawal.
      if (loaded) location.reload();
    }
  }
  function show() {
    if (panel && panel.isConnected) { panel.querySelector('button').focus(); return; }
    panel = document.createElement('section'); panel.className = 'pb-consent';
    panel.setAttribute('aria-label', words.title);
    const title = document.createElement('h2'); title.textContent = words.title;
    const text = document.createElement('p'); text.textContent = words.text;
    panel.append(title, text);
    const state = choice();
    if (state) { const p = document.createElement('p'); p.textContent = words.saved + (state === 'granted' ? words.yes : words.no); panel.append(p); }
    const actions = document.createElement('div'); actions.className = 'pb-consent-actions';
    for (const [label, value] of [[words.reject, 'denied'], [words.accept, 'granted']]) {
      const button = document.createElement('button'); button.type = 'button'; button.textContent = label;
      button.addEventListener('click', () => save(value)); actions.append(button);
    }
    const link = document.createElement('a'); link.href = privacy; link.textContent = words.privacy;
    panel.append(actions, link); document.body.append(panel);
  }
  const settings = document.createElement('button'); settings.type = 'button'; settings.className = 'pb-consent-settings';
  settings.textContent = words.settings; settings.addEventListener('click', show); document.body.append(settings);
  const state = choice();
  if (state === 'granted') enable();
  else { window['ga-disable-' + ID] = true; eraseCookies(); if (!state) show(); }
})();
