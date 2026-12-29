document.addEventListener('DOMContentLoaded', () => {
  const box = document.getElementById('dentalPlannerBox');
  if (!box) return;

  const isEn = box.dataset.lang === 'en';

  // Single-tooth treatments
  const TREATMENTS = {
    none: { id: 'none', tr: 'Sağlıklı / İşlem Yok', en: 'Healthy / None', color: '#94A3B8', min: 0, max: 0 },
    implant: { id: 'implant', tr: 'Dental İmplant', en: 'Dental Implant', color: '#0F4C4C', min: 14500, max: 24000 },
    crown: { id: 'crown', tr: 'Zirkonyum Kaplama', en: 'Zirconia Crown', color: '#C69F66', min: 6500, max: 10500 },
    emax: { id: 'emax', tr: 'E-Max Tam Seramik', en: 'E-Max All-Ceramic', color: '#D97706', min: 9000, max: 14000 },
    veneer: { id: 'veneer', tr: 'Porselen Lamina', en: 'Porcelain Veneer', color: '#2A9D8F', min: 8500, max: 13500 },
    inlay: { id: 'inlay', tr: 'Inlay / Onlay Porselen', en: 'Inlay / Onlay Porcelain', color: '#0D9488', min: 5500, max: 8500 },
    filling: { id: 'filling', tr: 'Estetik Kompozit Dolgu', en: 'Composite Filling', color: '#3B82F6', min: 2200, max: 3800 },
    fissure: { id: 'fissure', tr: 'Fissür Örtücü (Koruyucu)', en: 'Fissure Sealant', color: '#60A5FA', min: 1200, max: 2000 },
    rootcanal: { id: 'rootcanal', tr: 'Kanal Tedavisi', en: 'Root Canal', color: '#E76F51', min: 3500, max: 5500 },
    resection: { id: 'resection', tr: 'Apikal Rezeksiyon (Kök Ucu)', en: 'Apical Resection', color: '#EA580C', min: 5000, max: 8000 },
    extraction: { id: 'extraction', tr: 'Normal Diş Çekimi', en: 'Simple Extraction', color: '#DC2626', min: 1800, max: 2800 },
    surgical_extraction: { id: 'surgical_extraction', tr: '20\'lik Gömülü Çekim', en: 'Wisdom Tooth Surgery', color: '#991B1B', min: 4500, max: 7500 },
    braces_tooth: { id: 'braces_tooth', tr: 'Braket / Tel (Tekil Diş)', en: 'Single Bracket / Wire', color: '#6366F1', min: 1500, max: 2500 },
    ortho: { id: 'ortho', tr: 'Şeffaf Plak (Diş Bazlı)', en: 'Clear Aligner (Per Arch)', color: '#8B5CF6', min: 28000, max: 55000 }
  };

  // Full-mouth / all-teeth treatments
  const FULL_MOUTH = {
    metal_braces: { id: 'metal_braces', tr: 'Metal Diş Teli (Tam Çene)', en: 'Metal Braces (Full Arch)', min: 32000, max: 48000 },
    ceramic_braces: { id: 'ceramic_braces', tr: 'Porselen / Şeffaf Diş Teli', en: 'Ceramic / Clear Braces', min: 42000, max: 62000 },
    lingual_braces: { id: 'lingual_braces', tr: 'Lingual (İçten) Diş Teli', en: 'Lingual Hidden Braces', min: 65000, max: 95000 },
    clear_aligners: { id: 'clear_aligners', tr: 'Şeffaf Plak Tedavisi (Tüm Ağız)', en: 'Clear Aligners (Full Mouth)', min: 45000, max: 85000 },
    scaling: { id: 'scaling', tr: 'Diş Taşı Temizliği (Tüm Ağız)', en: 'Scaling & Airflow (Full Mouth)', min: 2000, max: 3200 },
    curettage: { id: 'curettage', tr: 'Diş Eti Küretajı (Derin Temizlik)', en: 'Periodontal Curettage', min: 4500, max: 7500 },
    gingivectomy: { id: 'gingivectomy', tr: 'Pembe Estetik (Diş Eti Düzenleme)', en: 'Pink Aesthetics / Gingivectomy', min: 5500, max: 9500 },
    whitening: { id: 'whitening', tr: 'Lazer Beyazlatma (Tüm Ağız)', en: 'Laser Whitening (Full Mouth)', min: 6000, max: 9000 },
    nightguard: { id: 'nightguard', tr: 'Gece Plağı (Bruksizm)', en: 'Night Guard (Bruxism)', min: 3200, max: 4800 }
  };

  const UPPER = [18, 17, 16, 15, 14, 13, 12, 11, 21, 22, 23, 24, 25, 26, 27, 28];
  const LOWER = [48, 47, 46, 45, 44, 43, 42, 41, 31, 32, 33, 34, 35, 36, 37, 38];

  const state = {
    selected: 16,
    plan: { 11: 'veneer', 21: 'veneer', 16: 'implant' },
    fullMouth: new Set()
  };

  // Pre-select treatment from ?unit=... query parameter
  const urlUnit = new URLSearchParams(window.location.search).get('unit');
  if (urlUnit) {
    if (FULL_MOUTH[urlUnit]) {
      state.plan = {};
      state.fullMouth.add(urlUnit);
    } else if (TREATMENTS[urlUnit]) {
      state.plan = { [state.selected]: urlUnit };
    }
  }

  const upperEl = document.getElementById('upperArch');
  const lowerEl = document.getElementById('lowerArch');
  const paletteEl = document.getElementById('plannerPalette');
  const fullMouthBar = document.getElementById('fullMouthBar');
  const selectEl = document.getElementById('toothTreatmentSelect');
  const fdiLabel = document.getElementById('selectedToothLabel');
  const listEl = document.getElementById('selectedPlanList');
  const totalEl = document.getElementById('selectedPlanTotal');
  const bookLink = document.getElementById('bookWithPlanBtn');
  const xrayBtn = document.getElementById('plannerXrayBtn');
  const chartArea = document.getElementById('plannerChartArea');
  const clearAllBtn = document.getElementById('clearAllPlanBtn');

  if (xrayBtn && chartArea) {
    xrayBtn.addEventListener('click', () => {
      chartArea.classList.toggle('xray');
      xrayBtn.classList.toggle('active');
    });
  }

  if (clearAllBtn) {
    clearAllBtn.addEventListener('click', () => {
      state.plan = {};
      state.fullMouth.clear();
      render();
    });
  }

  function hasFullBraces() {
    return state.fullMouth.has('metal_braces') || state.fullMouth.has('ceramic_braces') || state.fullMouth.has('lingual_braces');
  }

  function toothSvg(fdi, tId) {
    const isUpper = fdi < 30;
    const t = TREATMENTS[tId] || TREATMENTS.none;
    const flip = isUpper ? 'transform="translate(0,56) scale(1,-1)"' : '';
    let fill = '#FFFFFF';
    if (tId === 'crown' || tId === 'emax') fill = '#FFF8E7';
    else if (tId === 'veneer') fill = '#F0FDFA';
    else if (state.fullMouth.has('whitening')) fill = '#ECFEFF';

    const stroke = tId !== 'none' ? t.color : (state.fullMouth.has('scaling') ? '#10B981' : '#9FB0B0');
    let overlay = '';

    if (tId === 'implant') {
      overlay = '<rect x="13" y="34" width="6" height="14" rx="1.5" fill="#475569"/>';
    } else if (tId === 'rootcanal' || tId === 'resection') {
      overlay = '<line x1="16" y1="20" x2="16" y2="46" stroke="#E76F51" stroke-width="2"/>';
    } else if (tId === 'filling' || tId === 'inlay' || tId === 'fissure') {
      overlay = `<circle cx="16" cy="20" r="4" fill="${t.color}"/>`;
    } else if (tId === 'extraction' || tId === 'surgical_extraction') {
      overlay = '<line x1="8" y1="12" x2="24" y2="28" stroke="#DC2626" stroke-width="2.2"/><line x1="24" y1="12" x2="8" y2="28" stroke="#DC2626" stroke-width="2.2"/>';
    } else if (tId === 'ortho' || tId === 'braces_tooth' || hasFullBraces()) {
      const wireColor = state.fullMouth.has('ceramic_braces') ? '#38BDF8' : (state.fullMouth.has('lingual_braces') ? '#F59E0B' : '#475569');
      overlay = `<line x1="4" y1="20" x2="28" y2="20" stroke="${wireColor}" stroke-width="1.5"/><rect x="13" y="17.5" width="6" height="5" rx="1" fill="${wireColor}"/>`;
    }

    return `<svg viewBox="0 0 32 56"><g ${flip}>
      <path d="M10,30 L12,48 C13,51 19,51 20,48 L22,30 Z" fill="#EFE6D5" stroke="#C8B9A0" stroke-width="1"/>
      <path d="M6,20 C6,13 10,11 16,13 C22,11 26,13 26,20 C26,28 22,31 16,31 C10,31 6,28 6,20 Z" fill="${fill}" stroke="${stroke}" stroke-width="1.6"/>
      ${overlay}
    </g></svg>`;
  }

  // Full-mouth chips (no prices per Turkish healthcare advertising rules)
  if (fullMouthBar) {
    Object.values(FULL_MOUTH).forEach((fm) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'fm-chip';
      btn.dataset.fm = fm.id;
      btn.textContent = `+ ${isEn ? fm.en : fm.tr}`;
      btn.addEventListener('click', () => {
        if (state.fullMouth.has(fm.id)) state.fullMouth.delete(fm.id);
        else state.fullMouth.add(fm.id);
        render();
      });
      fullMouthBar.appendChild(btn);
    });
  }

  // Single-tooth options & chips
  Object.values(TREATMENTS).forEach((t) => {
    const opt = document.createElement('option');
    opt.value = t.id;
    opt.textContent = isEn ? t.en : t.tr;
    selectEl.appendChild(opt);

    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'p-chip';
    chip.textContent = isEn ? t.en : t.tr;
    chip.addEventListener('click', () => {
      if (t.id === 'none') delete state.plan[state.selected];
      else state.plan[state.selected] = t.id;
      render();
    });
    paletteEl.appendChild(chip);
  });

  selectEl.addEventListener('change', (e) => {
    if (e.target.value === 'none') delete state.plan[state.selected];
    else state.plan[state.selected] = e.target.value;
    render();
  });

  function renderArch(el, list) {
    el.innerHTML = '';
    const hasFmGlow = state.fullMouth.size > 0;
    list.forEach((fdi) => {
      const tId = state.plan[fdi] || 'none';
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `t-btn ${state.selected === fdi ? 'selected' : ''} ${tId !== 'none' ? 'treated' : ''} ${hasFmGlow ? 'fullmouth-glow' : ''}`;
      btn.innerHTML = `${toothSvg(fdi, tId)}<span>${fdi}</span>`;
      btn.addEventListener('click', () => {
        state.selected = fdi;
        render();
      });
      el.appendChild(btn);
    });
  }

  function render() {
    renderArch(upperEl, UPPER);
    renderArch(lowerEl, LOWER);
    fdiLabel.textContent = `#${state.selected}`;
    selectEl.value = state.plan[state.selected] || 'none';

    if (fullMouthBar) {
      fullMouthBar.querySelectorAll('.fm-chip').forEach((c) => {
        c.classList.toggle('active', state.fullMouth.has(c.dataset.fm));
      });
    }

    const entries = Object.entries(state.plan);
    const fmItems = Array.from(state.fullMouth);
    const summaryParts = [];
    const rowsHtml = [];

    fmItems.forEach((fmId) => {
      const fm = FULL_MOUTH[fmId];
      if (!fm) return;
      const label = isEn ? fm.en : fm.tr;
      summaryParts.push(label);
      rowsHtml.push(`<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 10px; background:var(--accent-teal-light); border-radius:8px; font-size:0.82rem;">
        <span><strong>${isEn ? 'Full Mouth' : 'Tüm Ağız'}</strong> • ${label}</span>
        <button type="button" data-remove-fm="${fmId}" style="background:none; border:none; color:var(--accent-coral); cursor:pointer; font-weight:700; font-size:1rem;">&times;</button>
      </div>`);
    });

    entries.forEach(([fdi, tId]) => {
      const t = TREATMENTS[tId];
      const label = isEn ? t.en : t.tr;
      summaryParts.push(`#${fdi}: ${label}`);
      rowsHtml.push(`<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 10px; background:var(--bg-primary); border-radius:8px; font-size:0.82rem;">
        <span><strong>#${fdi}</strong> • ${label}</span>
        <button type="button" data-remove-tooth="${fdi}" style="background:none; border:none; color:var(--accent-coral); cursor:pointer; font-weight:700; font-size:1rem;">&times;</button>
      </div>`);
    });

    if (rowsHtml.length === 0) {
      listEl.innerHTML = `<p style="font-size:0.86rem; color:var(--text-muted);">${isEn ? 'No treatments selected yet.' : 'Henüz tedavi seçilmedi.'}</p>`;
    } else {
      listEl.innerHTML = rowsHtml.join('');
      listEl.querySelectorAll('[data-remove-tooth]').forEach((b) => {
        b.addEventListener('click', () => {
          delete state.plan[b.dataset.removeTooth];
          render();
        });
      });
      listEl.querySelectorAll('[data-remove-fm]').forEach((b) => {
        b.addEventListener('click', () => {
          state.fullMouth.delete(b.dataset.removeFm);
          render();
        });
      });
    }

    totalEl.textContent = rowsHtml.length > 0
      ? (isEn ? `${rowsHtml.length} Selected (Free Clinical Assessment)` : `${rowsHtml.length} İşlem Seçili (Ücretsiz Ön Muayene)`)
      : (isEn ? '0 Selected' : '0 Seçili');

    if (bookLink) {
      const planText = encodeURIComponent(summaryParts.join(', '));
      bookLink.href = `/iletisim?lang=${isEn ? 'en' : 'tr'}&plan=${planText}`;
    }
  }

  render();
});
