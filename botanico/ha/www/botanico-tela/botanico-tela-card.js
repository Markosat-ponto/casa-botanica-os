/*
 * BOTÂNICO — Tela da Sala (07/12/2026)
 * Cartão de exibição em tela cheia para a TV Box da sala (Fully Kiosk).
 * Mostra o mascote de corpo inteiro (mesma arte e animações do Agente Central),
 * reagindo ao satélite de voz, com relógio, data e clima.
 * Só exibe: não tem botões nem aciona nada na casa.
 *
 * Funciona na horizontal e na vertical (troca o layout sozinho pela orientação da tela).
 *
 * Uso (dashboard tela-botanico, view panel):
 *   type: custom:botanico-tela-card
 *   satellite: assist_satellite.sala_de_estar_assistente_sala_assist_satellite
 *   weather: weather.forecast_casa
 */
const BASE = "/local/botanico-tela/";
const MAP = {
  idle: "rest",
  listening: "listening",
  processing: "understanding",
  responding: "responding",
};
const LABEL = {
  rest: "",
  listening: "Estou ouvindo",
  understanding: "Pensando…",
  responding: "",
  offline: "Voz desconectada",
};
const MARK = { listening: "", understanding: "…", offline: "!" };
const DIAS = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
const MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
  "agosto", "setembro", "outubro", "novembro", "dezembro"];
const COND = {
  "clear-night": "Céu limpo", cloudy: "Nublado", fog: "Neblina", hail: "Granizo",
  lightning: "Raios", "lightning-rainy": "Tempestade", partlycloudy: "Parcialmente nublado",
  pouring: "Chuva forte", rainy: "Chuva", snowy: "Neve", "snowy-rainy": "Chuva e neve",
  sunny: "Ensolarado", windy: "Ventando", "windy-variant": "Ventando", exceptional: "Tempo instável",
};

class BotanicoTelaCard extends HTMLElement {
  setConfig(config) {
    this._cfg = Object.assign({
      satellite: "assist_satellite.sala_de_estar_assistente_sala_assist_satellite",
      weather: "weather.forecast_casa",
      noite_inicio: 23,
      noite_fim: 6,
    }, config || {});
    if (!this.shadowRoot) this._build();
  }

  getCardSize() { return 12; }

  _build() {
    const r = this.attachShadow({ mode: "open" });
    r.innerHTML = `
<style>
:host{display:block}
.tela{position:fixed;inset:0;z-index:9;overflow:hidden;cursor:none;
  background:radial-gradient(ellipse at 30% 70%,#1b2614 0%,#0b120a 55%,#050805 100%);
  color:#e9efd6;font-family:"Segoe UI",Roboto,system-ui,sans-serif;
  transition:filter 2s;user-select:none;-webkit-user-select:none}
.tela.noite{filter:brightness(.38) saturate(.8)}
.fundo{position:absolute;inset:0;background-size:cover;background-position:center;opacity:.22;
  mix-blend-mode:screen;pointer-events:none}
.palco{position:absolute;inset:0;display:grid;grid-template-columns:52% 48%;
  transition:transform 4s ease-in-out}
.mascote{position:relative;height:100%;display:flex;align-items:flex-end;justify-content:center}
.botanico-mascot{--mascot-color:#9bb043;position:relative;height:94%;aspect-ratio:720/1022;display:block}
.aura{position:absolute;inset:18% 4% 2%;border-radius:50%;pointer-events:none;
  background:radial-gradient(ellipse at 50% 60%,color-mix(in srgb,var(--mascot-color) 32%,transparent),transparent 70%);
  transition:background .5s,transform .5s}
.corpo{position:relative;width:100%;height:100%;object-fit:contain;object-position:bottom;
  transform-origin:50% 92%;filter:drop-shadow(0 0 18px color-mix(in srgb,var(--mascot-color) 40%,transparent));
  transition:filter .5s;animation:6s ease-in-out infinite breathe}
.marca{position:absolute;top:9%;right:4%;width:58px;height:58px;border-radius:50%;display:grid;place-items:center;
  border:2px solid var(--mascot-color);color:var(--mascot-color);background:#12150dcc;
  box-shadow:0 0 22px color-mix(in srgb,var(--mascot-color) 45%,transparent);
  font:700 28px/1 system-ui,sans-serif;animation:.35s ease-out both mark-in}
.marca:empty{display:none}
.botanico-mascot[data-state=listening]{--mascot-color:#b7e36b}
.botanico-mascot[data-state=listening] .corpo{animation:2.2s ease-in-out infinite listen}
.botanico-mascot[data-state=listening] .aura{animation:1.6s ease-in-out infinite pulse}
.botanico-mascot[data-state=understanding]{--mascot-color:#d9b48b}
.botanico-mascot[data-state=understanding] .corpo{animation:3s ease-in-out infinite think}
.botanico-mascot[data-state=responding]{--mascot-color:#c0d39a}
.botanico-mascot[data-state=responding] .corpo{animation:1.1s ease-in-out infinite speak}
.botanico-mascot[data-state=offline]{--mascot-color:#e4632a}
.botanico-mascot[data-state=offline] .corpo{filter:grayscale(.45) brightness(.8) drop-shadow(0 0 14px #e4632a59)}
@keyframes breathe{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-6px) scale(1.008)}}
@keyframes listen{0%,100%{transform:rotate(-1.5deg) translateY(-2px) scale(1.02)}50%{transform:rotate(1deg) translateY(-6px) scale(1.025)}}
@keyframes think{0%,100%{transform:rotate(2deg)}50%{transform:rotate(-2deg) translateY(-3px)}}
@keyframes speak{0%,100%{transform:translateY(0) rotate(-.3deg)}50%{transform:translateY(-5px) rotate(.3deg)}}
@keyframes pulse{0%,100%{transform:scale(1);opacity:.85}50%{transform:scale(1.1);opacity:1}}
@keyframes mark-in{0%{opacity:0;transform:scale(.4)}100%{opacity:1;transform:scale(1)}}
.info{display:flex;flex-direction:column;justify-content:center;gap:2.2vh;padding-right:6vw}
.nome{font-size:2.2vh;letter-spacing:.55em;color:#a3b36b;font-weight:600}
.hora{font-size:20vh;line-height:.9;font-weight:200;letter-spacing:-.02em;color:#f2f5e4;
  font-variant-numeric:tabular-nums;text-shadow:0 0 40px #9bb04333}
.data{font-size:3.6vh;color:#cfd8b4}
.clima{display:flex;align-items:baseline;gap:1.4vw;margin-top:1vh}
.temp{font-size:7vh;font-weight:300;color:#f2f5e4}
.cond{font-size:3vh;color:#b9c49a}
.estado{min-height:5vh;margin-top:3vh;font-size:3.4vh;color:var(--cor,#b7e36b);letter-spacing:.04em;transition:opacity .4s}
.estado:empty{opacity:0}
.dica{position:absolute;right:3vw;bottom:3vh;font-size:1.9vh;color:#7f8b63;letter-spacing:.08em}
/* Monitor na vertical: informações em cima, mascote embaixo (automático pela orientação). */
@media (orientation:portrait){
  .palco{grid-template-columns:1fr;grid-template-rows:auto 1fr}
  .info{align-items:center;text-align:center;padding:6vh 6vw 0;gap:1.4vh}
  .nome{font-size:1.6vh}
  .hora{font-size:13vh}
  .data{font-size:2.4vh}
  .clima{justify-content:center;margin-top:.6vh}
  .temp{font-size:4.6vh}
  .cond{font-size:2.1vh}
  .estado{margin-top:1.2vh;font-size:2.4vh;min-height:3.4vh}
  .mascote{grid-row:2;min-height:0;padding-top:3vh}
  .info{grid-row:1}
  .botanico-mascot{height:97%;max-width:96vw}
  .marca{width:7vw;height:7vw;font-size:3.6vw}
  .dica{display:none}
}
@media (prefers-reduced-motion:reduce){.corpo,.aura,.marca{animation:none!important}}
</style>
<div class="tela">
  <div class="fundo"></div>
  <div class="palco">
    <div class="mascote">
      <span class="botanico-mascot" data-state="rest">
        <span class="aura"></span>
        <img class="corpo" alt="BOTÂNICO" draggable="false">
        <span class="marca"></span>
      </span>
    </div>
    <div class="info">
      <div class="nome">BOTÂNICO</div>
      <div class="hora">--:--</div>
      <div class="data"></div>
      <div class="clima"><span class="temp"></span><span class="cond"></span></div>
      <div class="estado"></div>
    </div>
  </div>
  <div class="dica">Casa Botânica</div>
</div>`;
    this._el = {
      tela: r.querySelector(".tela"), fundo: r.querySelector(".fundo"), palco: r.querySelector(".palco"),
      mascot: r.querySelector(".botanico-mascot"), corpo: r.querySelector(".corpo"), marca: r.querySelector(".marca"),
      hora: r.querySelector(".hora"), data: r.querySelector(".data"), temp: r.querySelector(".temp"),
      cond: r.querySelector(".cond"), estado: r.querySelector(".estado"),
    };
    // Arte oficial do Agente Central; se não tiver sido copiada, usa a do repositório.
    const img = this._el.corpo;
    img.onerror = () => { if (!img.dataset.fb) { img.dataset.fb = 1; img.src = BASE + "mascote-corpo-inteiro.webp"; } };
    img.src = BASE + "mascote-corpo-inteiro.png";
    const bg = new Image();
    bg.onload = () => { this._el.fundo.style.backgroundImage = `url('${bg.src}')`; };
    bg.src = BASE + "superficie-botanica.png";
    this._tick();
  }

  connectedCallback() {
    this._tick();
    this._timer = setInterval(() => this._tick(), 15000);
  }

  disconnectedCallback() { clearInterval(this._timer); }

  _tick() {
    if (!this._el) return;
    const d = new Date();
    this._el.hora.textContent = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
    const dia = DIAS[d.getDay()];
    this._el.data.textContent = `${dia[0].toUpperCase() + dia.slice(1)}, ${d.getDate()} de ${MESES[d.getMonth()]}`;
    const h = d.getHours(), c = this._cfg || {};
    const noite = c.noite_inicio > c.noite_fim ? (h >= c.noite_inicio || h < c.noite_fim)
      : (h >= c.noite_inicio && h < c.noite_fim);
    this._el.tela.classList.toggle("noite", noite);
    // Proteção contra marca na tela: deslocamento lento de poucos pixels.
    const m = d.getMinutes();
    this._el.palco.style.transform = `translate(${(m % 5) * 3 - 6}px, ${(m % 3) * 3 - 3}px)`;
  }

  set hass(hass) {
    if (!this._el) return;
    const c = this._cfg;
    const sat = hass.states[c.satellite];
    let st = sat ? (MAP[sat.state] || (["unavailable", "unknown"].includes(sat.state) ? "offline" : "rest")) : "offline";
    if (st !== this._st) {
      this._st = st;
      this._el.mascot.dataset.state = st;
      this._el.marca.textContent = MARK[st] || "";
      this._el.estado.textContent = LABEL[st] || "";
      this._el.estado.style.setProperty("--cor", st === "offline" ? "#e4632a" : st === "understanding" ? "#d9b48b" : "#b7e36b");
    }
    const w = hass.states[c.weather];
    if (w) {
      const t = w.attributes.temperature;
      this._el.temp.textContent = t !== undefined && t !== null ? `${Math.round(t)}°` : "";
      this._el.cond.textContent = COND[w.state] || "";
    }
  }
}

if (!customElements.get("botanico-tela-card")) {
  customElements.define("botanico-tela-card", BotanicoTelaCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "botanico-tela-card", name: "BOTÂNICO — Tela da Sala",
    description: "Mascote de corpo inteiro em tela cheia, reagindo ao satélite de voz." });
}
