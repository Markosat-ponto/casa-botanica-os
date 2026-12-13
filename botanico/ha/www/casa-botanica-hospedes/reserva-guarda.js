// Casa Botânica — guarda de quarto e preenchimento automático nos cartões de acesso.
// Criado em 13/12/2026 (Claude), a pedido do Theo, depois que o acesso do
// Terracota foi gerado por engano no cartão do Oliva.
//
// Não altera os cartões originais (oliva-admin-card.js e terracota-admin-card.js):
// só acrescenta uma seção "Reservas deste quarto" e uma conferência antes de gerar.
// Para desligar: remover este arquivo dos recursos do painel.
//
// Fontes (somente leitura):
// - calendar.reservas_quarto_oliva / calendar.reservas_quarto_terracota (iCal do Airbnb):
//   datas, código da reserva e os 4 últimos dígitos do telefone do hóspede.
// - calendar.reservas_casa_botanica (local): nome do hóspede por código,
//   gravado pela automação do Airbnb quando chega o e-mail de reserva confirmada.
(() => {
  const ROOMS = {
    'botanica-oliva-acesso': { key: 'oliva', label: 'Oliva', own: 'calendar.reservas_quarto_oliva', other: 'calendar.reservas_quarto_terracota', otherLabel: 'Terracota' },
    'botanica-terracota-acesso': { key: 'terracota', label: 'Terracota', own: 'calendar.reservas_quarto_terracota', other: 'calendar.reservas_quarto_oliva', otherLabel: 'Oliva' },
  };
  const NAMES_CAL = 'calendar.reservas_casa_botanica';
  const CHECKIN = '14:00';
  const CHECKOUT = '11:00';
  const DAY = 86400000;

  const pad = (n) => String(n).padStart(2, '0');
  const ymd = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  const br = (s) => { const [y, m, d] = s.split('-'); return d + '/' + m; };
  const digits = (s) => String(s || '').replace(/\D/g, '');
  const norm = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  const dayOf = (v) => (typeof v === 'string' ? v : (v && (v.date || v.dateTime) || '')).slice(0, 10);

  async function fetchEvents(hass, entity, from, to) {
    const path = 'calendars/' + entity + '?start=' + encodeURIComponent(from.toISOString()) + '&end=' + encodeURIComponent(to.toISOString());
    const list = await hass.callApi('GET', path);
    return Array.isArray(list) ? list : [];
  }

  function parseReservations(events) {
    const out = [];
    for (const ev of events) {
      const desc = String(ev.description || '');
      if (!/reserv/i.test(String(ev.summary || '')) || /not available/i.test(String(ev.summary || ''))) continue;
      const code = (desc.match(/details\/(HM[A-Z0-9]{6,12})/) || [])[1] || '';
      const last4 = (desc.match(/Last 4 Digits\)\s*:\s*(\d{4})/i) || [])[1] || '';
      out.push({ start: dayOf(ev.start), end: dayOf(ev.end), code, last4, name: '' });
    }
    return out.sort((a, b) => a.start.localeCompare(b.start));
  }

  function parseNames(events) {
    const map = {};
    for (const ev of events) {
      const desc = String(ev.description || '');
      const code = (desc.match(/codigo=(HM[A-Z0-9]{6,12})/) || [])[1];
      const name = (desc.match(/nome=([^\n]+)/) || [])[1];
      if (code && name) map[code] = name.trim();
    }
    return map;
  }

  // Reserva que cobre o dia de entrada escolhido no formulário.
  const covering = (list, startDay) => list.find((r) => startDay >= r.start && startDay < r.end) || list.find((r) => r.start === startDay);

  async function loadReservations(card) {
    const room = card._cbRoom;
    const box = card.shadowRoot && card.shadowRoot.getElementById('cb-res-list');
    if (!box || !card._hass) return;
    const now = new Date();
    const from = new Date(now.getTime() - 2 * DAY);
    const to = new Date(now.getTime() + 60 * DAY);
    try {
      const [own, other, names] = await Promise.all([
        fetchEvents(card._hass, room.own, from, to),
        fetchEvents(card._hass, room.other, from, to),
        fetchEvents(card._hass, NAMES_CAL, new Date(now.getTime() - 200 * DAY), new Date(now.getTime() + DAY)).catch(() => []),
      ]);
      const nameMap = parseNames(names);
      const fill = (r) => { r.name = nameMap[r.code] || ''; return r; };
      const today = ymd(now);
      card._cbOwn = parseReservations(own).map(fill).filter((r) => r.end > today);
      card._cbOther = parseReservations(other).map(fill).filter((r) => r.end > today);
      card._cbLoaded = true;
      renderList(card);
    } catch (e) {
      card._cbLoaded = false;
      box.textContent = 'Não consegui ler as reservas do Airbnb agora. A conferência de quarto fica desligada até recarregar a página.';
    }
  }

  function renderList(card) {
    const room = card._cbRoom;
    const box = card.shadowRoot.getElementById('cb-res-list');
    box.replaceChildren();
    const today = ymd(new Date());
    if (!card._cbOwn.length) {
      box.textContent = 'Sem reservas do Airbnb nos próximos 60 dias.';
      return;
    }
    for (const r of card._cbOwn.slice(0, 3)) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'cb-res' + (r.start === today ? ' cb-hoje' : '');
      const quando = r.start === today ? 'Hoje' : (r.start < today ? 'Em curso' : br(r.start));
      b.textContent = quando + (r.name ? ' · ' + r.name.split(' ')[0] : '');
      b.title = br(r.start) + ' a ' + br(r.end) + (r.name ? ' · ' + r.name : '') + (r.last4 ? ' · tel. final ' + r.last4 : '');
      b.addEventListener('click', () => pick(card, r));
      box.append(b);
    }
  }

  function pick(card, r) {
    const $ = (id) => card.shadowRoot.getElementById(id);
    $('start').value = r.start + 'T' + CHECKIN;
    $('end').value = r.end + 'T' + CHECKOUT;
    const oldName = $('name').value;
    $('name').value = r.name || '';
    const ph = digits($('phone').value);
    if (r.last4 && ph && !ph.endsWith(r.last4)) $('phone').value = '';
    const hint = $('cb-res-hint');
    hint.textContent = br(r.start) + ' a ' + br(r.end) + (r.last4 ? ' · telefone termina em ' + r.last4 : '') +
      (r.name ? '' : ' · digite o nome');
  }

  // Retorna null se pode seguir; senão, a mensagem de bloqueio.
  function check(card) {
    if (!card._cbLoaded) return { warn: 'Não consegui conferir as reservas do Airbnb. Confira você mesmo se é o quarto certo antes de continuar.' };
    const room = card._cbRoom;
    const $ = (id) => card.shadowRoot.getElementById(id);
    const startDay = String($('start').value || '').slice(0, 10);
    const ph = digits($('phone').value);
    const name = norm($('name').value);
    const own = covering(card._cbOwn, startDay);
    const otherSameDay = covering(card._cbOther, startDay);
    const desc = (r) => (r.name ? r.name + ', ' : '') + br(r.start) + ' a ' + br(r.end) + (r.last4 ? ', tel. final ' + r.last4 : '');

    // 1) Telefone de reserva do outro quarto.
    if (ph.length >= 4) {
      const p4 = ph.slice(-4);
      const ownMatch = card._cbOwn.find((r) => r.last4 === p4);
      const otherMatch = card._cbOther.find((r) => r.last4 === p4);
      if (otherMatch && !ownMatch) {
        return { block: 'Esse telefone é da reserva do ' + room.otherLabel + ' (' + desc(otherMatch) + '). Use o cartão do ' + room.otherLabel + '. Nada foi gerado.' };
      }
    }
    // 2) Nome de hóspede do outro quarto.
    if (name) {
      const ownName = card._cbOwn.find((r) => r.name && norm(r.name) === name);
      const otherName = card._cbOther.find((r) => r.name && norm(r.name) === name);
      if (otherName && !ownName) {
        return { block: (otherName.name) + ' reservou o ' + room.otherLabel + ', não o ' + room.label + ' (' + desc(otherName) + '). Use o cartão do ' + room.otherLabel + '. Nada foi gerado.' };
      }
    }
    // 3) Datas sem reserva neste quarto.
    if (!own) {
      if (otherSameDay) {
        return { warn: 'Não há reserva do Airbnb no ' + room.label + ' que entre em ' + br(startDay) + '. Nessa data quem entra é do ' + room.otherLabel + ' (' + desc(otherSameDay) + '). Tem certeza de que é o ' + room.label + '?' };
      }
      return { warn: 'Não achei reserva do Airbnb no ' + room.label + ' para ' + br(startDay) + ' (pode ser reserva direta). Continuar?' };
    }
    // 4) Telefone que não bate com a reserva do quarto.
    if (own.last4 && ph.length >= 4 && !ph.endsWith(own.last4)) {
      return { warn: 'O telefone digitado não termina em ' + own.last4 + ', que é o final do telefone da reserva do ' + room.label + ' (' + desc(own) + '). Continuar mesmo assim?' };
    }
    return null;
  }

  function insertSection(card) {
    const room = ROOMS[card.localName];
    if (!room || !card.shadowRoot) return;
    card._cbRoom = room;
    const form = card.shadowRoot.getElementById('form');
    if (!form) return;
    if (!card.shadowRoot.getElementById('cb-res')) {
      const sec = document.createElement('section');
      sec.id = 'cb-res';
      sec.innerHTML = '<style>#cb-res{margin:10px 0 4px}#cb-res-row{display:flex;align-items:center;flex-wrap:wrap;gap:6px}#cb-res-row>span{font-size:13px;opacity:.8}#cb-res-list{display:contents;font-size:13px}#cb-res .cb-res{cursor:pointer;font:inherit;font-size:13px;padding:5px 12px;border-radius:999px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit}#cb-res .cb-hoje{border-color:currentColor;font-weight:700}#cb-res-hint,#cb-res-alert{font-size:12px;margin:6px 0 0;opacity:.85}#cb-res-hint:empty,#cb-res-alert:empty{display:none}#cb-res-alert{color:#d9534f;font-weight:650;opacity:1}</style>' +
        '<div id="cb-res-row"><span>Reserva:</span><div id="cb-res-list">…</div></div><p id="cb-res-hint"></p><p id="cb-res-alert" role="alert"></p>';
      form.parentNode.insertBefore(sec, form);
      card._cbStarted = false;
    }
    if (card._hass && !card._cbStarted) {
      card._cbStarted = true;
      loadReservations(card);
    }
  }


  // Arrumação do cartão (13/12): o essencial em cima, o resto recolhido.
  function compact(card) {
    const root = card.shadowRoot;
    const hc = root && root.querySelector('ha-card');
    const form = root && root.getElementById('form');
    if (!hc || !form || hc.dataset.cbCompact) return;
    hc.dataset.cbCompact = '1';
    const $ = (id) => root.getElementById(id);
    const st = document.createElement('style');
    st.textContent = '.cb-fold{border-top:1px solid rgba(127,127,127,.3);margin-top:4px}.cb-fold>summary{cursor:pointer;padding:14px 0;font-weight:650;list-style:none;display:flex;justify-content:space-between;gap:10px}.cb-fold>summary::after{content:"▸";opacity:.6}.cb-fold[open]>summary::after{content:"▾"}.cb-fold>summary small{font-weight:400;opacity:.75;text-align:right}.cb-fold #checkout-summary{margin:0}#cb-info{font-size:12px;opacity:.7;margin:4px 0 0}';
    hc.prepend(st);
    // Texto longo do topo vira uma linha curta.
    for (const p of Array.from(hc.children)) {
      if (p.tagName === 'P' && !p.id && /6 números/.test(p.textContent)) {
        p.id = 'cb-info';
        p.textContent = 'Código de 6 números · o link vai numa mensagem e o código em outra.';
      }
    }
    // Resultado logo abaixo do formulário.
    let after = form;
    for (const id of ['feedback', 'result']) {
      const el = $(id);
      if (el) { after.after(el); after = el; }
    }
    const fold = (title, nodes, id) => {
      const d = document.createElement('details');
      d.className = 'cb-fold';
      if (id) d.id = id;
      const sm = document.createElement('summary');
      sm.textContent = title;
      d.append(sm);
      nodes.filter(Boolean).forEach((n) => d.append(n));
      hc.append(d);
      return d;
    };
    // Lembrete de checkout recolhido, com o resumo visível no título.
    const ck = $('checkout-panel');
    if (ck) {
      const h = ck.querySelector('h3');
      if (h) h.hidden = true;
      const d = fold('Lembrete de checkout', [ck]);
      const sum = $('checkout-summary');
      if (sum) { const small = document.createElement('small'); small.append(sum); d.querySelector('summary').append(small); }
    }
    // Painéis que já eram recolhidos vão para baixo, na mesma ordem.
    for (const id of ['activity-panel', 'airbnb-panel']) {
      const el = $(id);
      if (el) { el.classList.add('cb-fold'); const sm = el.querySelector('summary'); if (sm) sm.removeAttribute('style'); hc.append(el); }
    }
    // Encerrar fica guardado no fim, longe dos botões de gerar.
    const close = $('close');
    if (close) {
      const d = fold('Encerrar acesso do quarto', []);
      const p = document.createElement('p');
      p.textContent = 'Encerra na hora o acesso de quem está no quarto.';
      d.append(p, close);
    }
  }

  function patch(tag) {
    const room = ROOMS[tag];
    customElements.whenDefined(tag).then(() => {
      const C = customElements.get(tag);
      if (!C || C.prototype._cbPatched) return;
      C.prototype._cbPatched = true;
      const origRender = C.prototype.render;
      const origGenerate = C.prototype.generate;
      const origHass = Object.getOwnPropertyDescriptor(C.prototype, 'hass');

      C.prototype.render = function (...args) {
        const out = origRender.apply(this, args);
        insertSection(this);
        try { compact(this); } catch (e) { /* cartão segue original */ }
        return out;
      };

      if (origHass && origHass.set) {
        Object.defineProperty(C.prototype, 'hass', {
          configurable: true,
          get: origHass.get,
          set(h) {
            origHass.set.call(this, h);
            if (!this._cbStarted) { insertSection(this); try { compact(this); } catch (e) { /* original */ } }
          },
        });
      }

      C.prototype.generate = async function (send) {
        const alertEl = this.shadowRoot.getElementById('cb-res-alert');
        if (alertEl) alertEl.textContent = '';
        if (this._cbRoom) {
          const r = check(this);
          if (r && r.block) {
            if (alertEl) alertEl.textContent = r.block;
            const fb = this.shadowRoot.getElementById('feedback');
            if (fb) fb.textContent = r.block;
            alert(r.block);
            return;
          }
          if (r && r.warn && !confirm(r.warn)) {
            if (alertEl) alertEl.textContent = 'Cancelado. Nada foi gerado.';
            return;
          }
        }
        return origGenerate.call(this, send);
      };
    });
  }

  Object.keys(ROOMS).forEach(patch);
})();
