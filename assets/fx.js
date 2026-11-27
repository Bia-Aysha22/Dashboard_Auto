/* =====================================================================
   Dashboard Automático — animações interativas e botão de tema
   ---------------------------------------------------------------------
   Carregado pelo app.py via st.html(..., unsafe_allow_javascript=True).
   Roda direto na página do Streamlit, por isso usa "delegação de eventos"
   (um único ouvinte no documento) — funciona mesmo quando o Streamlit
   redesenha os elementos a cada interação.
   ===================================================================== */
(() => {
  const w = window;
  if (w.__dashFx) return;            // instala só uma vez, mesmo com os reruns do Streamlit
  w.__dashFx = true;

  const doc = document;
  const calmo = w.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Elementos que ganham spotlight / borda luminosa
  const SPOT = '.kpi, .passo, .estatistica, [class*="st-key-card"], [data-testid="stFileUploaderDropzone"]';
  // Elementos que também inclinam em 3D
  const TILT = '.kpi, .passo';
  const DROPZONE = '[data-testid="stFileUploaderDropzone"]';
  const MAX_GRAUS = 7;

  /* -------------------------------------------------------------------
     1) Spotlight, borda luminosa, inclinação 3D e botão magnético
     ------------------------------------------------------------------- */
  let atual = null;

  function solta(el) {
    el.classList.remove('fx-ativo', 'fx-tilt');
    if (el.matches(TILT)) el.style.transform = '';
    const botao = el.matches(DROPZONE) && el.querySelector('button');
    if (botao) botao.style.transform = '';
  }

  doc.addEventListener('pointermove', (e) => {
    const el = e.target.closest && e.target.closest(SPOT);
    if (atual && atual !== el) solta(atual);
    atual = el;
    if (!el) return;

    const r = el.getBoundingClientRect();
    const x = e.clientX - r.left;
    const y = e.clientY - r.top;
    el.style.setProperty('--mx', x + 'px');
    el.style.setProperty('--my', y + 'px');
    el.classList.add('fx-ativo');
    if (calmo) return;

    if (el.matches(TILT)) {
      const rx = ((y / r.height) - 0.5) * -2 * MAX_GRAUS;
      const ry = ((x / r.width) - 0.5) * 2 * MAX_GRAUS;
      el.classList.add('fx-tilt');
      el.style.transform =
        `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(-4px)`;
    }

    if (el.matches(DROPZONE)) {
      const botao = el.querySelector('button');
      if (botao) {
        const b = botao.getBoundingClientRect();
        const dx = e.clientX - (b.left + b.width / 2);
        const dy = e.clientY - (b.top + b.height / 2);
        botao.style.transform = `translate(${(dx * 0.12).toFixed(1)}px, ${(dy * 0.18).toFixed(1)}px)`;
      }
    }
  }, { passive: true });

  doc.documentElement.addEventListener('pointerleave', () => {
    if (atual) solta(atual);
    atual = null;
  });

  /* -------------------------------------------------------------------
     2) Aurora de cor que segue o mouse (somente na tela inicial)
     ------------------------------------------------------------------- */
  const aurora = doc.createElement('div');
  aurora.id = 'fx-aurora';
  doc.body.appendChild(aurora);

  let ax = w.innerWidth / 2, ay = w.innerHeight / 3;   // posição atual
  let mx = ax, my = ay;                                // posição do mouse
  doc.addEventListener('pointermove', (e) => { mx = e.clientX; my = e.clientY; }, { passive: true });

  (function anima() {
    const naInicial = !!doc.querySelector('.hero');
    aurora.style.opacity = naInicial && !calmo ? '1' : '0';
    if (naInicial) {
      ax += (mx - ax) * 0.06;                          // segue com suavidade (lerp)
      ay += (my - ay) * 0.06;
      aurora.style.transform = `translate(${ax}px, ${ay}px)`;
    }
    requestAnimationFrame(anima);
  })();

  /* -------------------------------------------------------------------
     3) Números que "contam" até o valor final
        (elementos com data-alvo, data-casas e data-sufixo)
     ------------------------------------------------------------------- */
  function formata(v, casas, sufixo) {
    return v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas }) + sufixo;
  }

  function conta(el) {
    const alvo = parseFloat(el.dataset.alvo);
    if (isNaN(alvo) || el.dataset.ok === el.dataset.alvo) return;
    el.dataset.ok = el.dataset.alvo;
    const casas = parseInt(el.dataset.casas || '0', 10);
    const sufixo = el.dataset.sufixo || '';
    if (calmo) { el.textContent = formata(alvo, casas, sufixo); return; }

    const t0 = performance.now(), dur = 1200;
    (function passo(t) {
      const p = Math.min(1, (t - t0) / dur);
      const suave = 1 - Math.pow(1 - p, 4);            // desacelera no final
      el.textContent = formata(alvo * suave, casas, sufixo);
      if (p < 1) requestAnimationFrame(passo);
    })(t0);
  }

  /* -------------------------------------------------------------------
     4) Botão de tema ☀️ / 🌙
        O Streamlit guarda o tema escolhido no navegador (localStorage).
        Trocamos o valor e recarregamos; o app.py restaura a planilha.
        Obs.: nos ícones o "<" é escrito como \x3c — o Streamlit descarta
        scripts que contêm marcação HTML dentro de textos.
     ------------------------------------------------------------------- */
  const ICONE_SOL = '\x3csvg class="sol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">\x3ccircle cx="12" cy="12" r="4.5"/>\x3cpath d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>\x3c/svg>';
  const ICONE_LUA = '\x3csvg class="lua" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">\x3cpath d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>\x3c/svg>';
  const CHAVE_TEMA = `stActiveTheme-${w.location.pathname}-v2`;

  const botaoTema = doc.createElement('button');
  botaoTema.id = 'fx-tema';
  botaoTema.type = 'button';
  doc.body.appendChild(botaoTema);

  const escuroAtivo = () => !!doc.getElementById('tema-escuro');
  let ultimoEstado = null;

  function atualizaBotao() {
    const escuro = escuroAtivo();
    if (escuro === ultimoEstado) return;
    ultimoEstado = escuro;
    botaoTema.innerHTML = escuro ? ICONE_SOL : ICONE_LUA;
    botaoTema.title = escuro ? 'Mudar para o modo claro' : 'Mudar para o modo noturno';
    botaoTema.setAttribute('aria-label', botaoTema.title);
  }

  botaoTema.addEventListener('click', () => {
    const novo = escuroAtivo() ? 'Light' : 'Dark';
    try { w.localStorage.setItem(CHAVE_TEMA, JSON.stringify(novo)); } catch (e) { /* navegador sem localStorage */ }
    botaoTema.classList.add('girando');
    setTimeout(() => w.location.reload(), 280);
  });

  /* -------------------------------------------------------------------
     Observa mudanças na página (o Streamlit redesenha a cada interação)
     ------------------------------------------------------------------- */
  let agendado = false;
  function revisa() {
    agendado = false;
    doc.querySelectorAll('[data-alvo]').forEach(conta);
    atualizaBotao();
  }
  new MutationObserver(() => {
    if (agendado) return;
    agendado = true;
    requestAnimationFrame(revisa);
  }).observe(doc.body, { childList: true, subtree: true });
  revisa();
})();
