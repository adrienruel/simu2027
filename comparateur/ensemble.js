// Vue d'ensemble : chiffres clés du programme choisi, rang, écart par poste, mesures prises en compte
dash.calc('rangs', {
  inputs: ['traj'],
  title: 'Rang de chaque programme',
  description: "Rang de chaque programme (hors statu quo) sur l'écart de solde primaire au statu quo, du meilleur (1) au moins bon, par scénario et par année, et nombre de programmes classés.",
  fn: (traj) => {
    const par = new Map();
    for (const r of traj) {
      if (r.programme === 'Statu quo') continue;
      const k = r.scenario + '|' + r.annee;
      if (!par.has(k)) par.set(k, []);
      par.get(k).push(r);
    }
    const out = [];
    for (const liste of par.values()) {
      liste.sort((a, b) => Number(b.ecart_solde_primaire_pib) - Number(a.ecart_solde_primaire_pib));
      liste.forEach((r, i) => out.push({ cle: `${r.programme}|${r.scenario}|${r.annee}`, programme: r.programme, scenario: r.scenario, annee: r.annee, rang: i + 1, classes: liste.length }));
    }
    return out;
  },
});
dash.calc('croissance', {
  inputs: ['traj'],
  title: 'Croissance et écart de PIB',
  description: "Croissance du PIB d'une année sur l'autre (euros constants de 2026, en %) et écart de PIB au statu quo du même scénario (en %), par programme, scénario et année. La croissance commence en 2030 : 2029 reprend l'économie de 2026.",
  fn: (traj) => {
    const idx = new Map(traj.map((r) => [r.programme + '|' + r.scenario + '|' + r.annee, Number(r.pib_md)]));
    return traj.map((r) => {
      const an = Number(r.annee);
      const avant = idx.get(r.programme + '|' + r.scenario + '|' + (an - 1));
      const sq = idx.get('Statu quo|' + r.scenario + '|' + an);
      return {
        cle: `${r.programme}|${r.scenario}|${an}`, programme: r.programme, scenario: r.scenario, annee: an,
        croissance_pct: an >= 2030 && avant ? (Number(r.pib_md) / avant - 1) * 100 : null,
        ecart_pib_pct: sq ? (Number(r.pib_md) / sq - 1) * 100 : null,
      };
    });
  },
});
const valeurCle = (el, source, prog, champ, o = {}) => {
  const d = dash.data(source);
  const p = cpParams();
  if (d.status !== 'ok' || !prog) { el.textContent = '—'; return null; }
  const an = o.annee ?? p.annee;
  const cle = o.cle || `${prog}|${p.scenario}|${an}`;
  el.dataset.where = `cle=${encodeURIComponent(cle)}`;
  const r = d.data.find((x) => x.cle === cle);
  const v = r && r[champ] != null && r[champ] !== '' ? Number(r[champ]) : null;
  el.textContent = v == null ? (o.absent || '—') : (o.signe ? cpSigne(v, o.d ?? 1) : cpFmt(v, o.d ?? 1)) + (o.suffixe || '');
  return v;
};
window.cpValeurCle = valeurCle;

// tuiles
const tuileTraj = (nom, champ, d, sens, seuil) => {
  dash.draw(nom, (el) => {
    const v = cpValeur(el, 'traj', cpProgDetail(), champ, { d });
    const r = cpLigneTraj(CP_SQ);
    cpClasse(el, v, r ? Number(r[champ]) : null, sens, seuil);
  });
  dash.draw(nom + '_sq', (el) => cpValeur(el, 'traj', CP_SQ, champ, { d }));
};
tuileTraj('r_dts', 'dette_pib_taux_sq', 0, 'bas', 0.5);
tuileTraj('r_dfs', 'deficit_taux_sq', 1, 'bas');
tuileTraj('r_def', 'deficit_reaction_marches', 1, 'bas');
tuileTraj('r_dette', 'dette_pib_reaction_marches', 0, 'bas', 0.5);
tuileTraj('r_chom', 'chomage', 1, 'bas');
tuileTraj('r_pop', 'population_millions', 1, null);
dash.draw('r_esp', (el) => { const v = cpValeur(el, 'traj', cpProgDetail(), 'ecart_solde_primaire_pib', { d: 2, signe: true }); cpClasse(el, v, 0, 'haut'); });
dash.draw('r_emploi', (el) => { const v = cpValeur(el, 'traj', cpProgDetail(), 'ecart_emploi_milliers', { d: 0, signe: true }); cpClasse(el, v, 0, 'haut', 5); });
dash.draw('r_pib', (el) => { const v = valeurCle(el, 'croissance', cpProgDetail(), 'ecart_pib_pct', { d: 1, signe: true, suffixe: ' %' }); cpClasse(el, v, 0, 'haut'); });
dash.draw('r_emi', (el) => {
  const v = valeurCle(el, 'ecologie', cpProgDetail(), 'territoriales_hab_t', { d: 2 });
  const e = dash.data('ecologie');
  const sq = e.status === 'ok' ? e.data.find((x) => x.cle === `${CP_SQ}|${cpParams().scenario}|${cpParams().annee}`) : null;
  cpClasse(el, v, sq ? Number(sq.territoriales_hab_t) : null, 'bas', 0.005);
});
dash.draw('r_emi_sq', (el) => valeurCle(el, 'ecologie', CP_SQ, 'territoriales_hab_t', { d: 2 }));
dash.draw('r_pauv_annee', (el) => { el.textContent = String(cpProche([2029, 2032, 2037, 2050])); });
dash.draw('r_pauv', (el) => {
  const prog = cpProgDetail(), an = cpProche([2029, 2032, 2037, 2050]);
  const v = valeurCle(el, 'redistribution', prog, 'pauvrete_pct', { cle: `${prog}|${an}`, absent: 'non calculé' });
  const d = dash.data('redistribution');
  const r = d.status === 'ok' ? d.data.find((x) => x.cle === `${prog}|${an}`) : null;
  cpClasse(el, v, r ? Number(r.pauvrete_pct_sq) : null, 'bas', 0.1);
});
dash.draw('r_pauv_sq', (el) => { const prog = cpProgDetail(), an = cpProche([2029, 2032, 2037, 2050]); valeurCle(el, 'redistribution', prog, 'pauvrete_pct_sq', { cle: `${prog}|${an}` }); });
dash.draw('r_rang', (el) => valeurCle(el, 'rangs', cpProgDetail(), 'rang', { d: 0 }));
dash.draw('r_classes', (el) => valeurCle(el, 'rangs', cpProgDetail(), 'classes', { d: 0 }));

// écart de déficit et barres par poste
dash.calc('ecart_deficit', {
  inputs: ['traj'],
  title: 'Écart de déficit avec le statu quo',
  description: 'Déficit du statu quo moins déficit du programme, en points de PIB, par scénario et par année (+ = moins de déficit).',
  fn: (traj) => {
    const sq = new Map();
    for (const r of traj) if (r.programme === 'Statu quo') sq.set(r.scenario + '|' + r.annee, Number(r.deficit));
    return traj.filter((r) => r.programme !== 'Statu quo').map((r) => ({
      cle: r.programme + '|' + r.scenario + '|' + r.annee, programme: r.programme, scenario: r.scenario, annee: r.annee,
      ecart: sq.get(r.scenario + '|' + r.annee) - Number(r.deficit),
    }));
  },
});
dash.draw('l_ecart', (el) => valeurCle(el, 'ecart_deficit', cpProgDetail(), 'ecart', { signe: true }));
dash.draw('c_ecarts', (el) => {
  const d = dash.data('ecarts');
  if (!cpPret(el, d)) return;
  const p = cpParams(), prog = cpProgDetail();
  const rows = d.data.filter((r) => r.programme === prog && r.scenario === p.scenario && Number(r.annee) === p.annee)
    .map((r) => ({ nom: r.groupe, v: Number(r.part_pib), lab: `${cpSigne(Number(r.part_pib), 2)} pt (${cpSigne(Number(r.md), 0)} Md€)` }))
    .sort((a, b) => b.v - a.v);
  cpBarres(el, rows, {
    aria: `Écart au statu quo par poste, ${prog}, ${p.annee}`,
    clic: (r) => dash.setParams({ groupe: p.groupe === r.nom ? null : r.nom }),
    attenue: (r) => p.groupe && r.nom !== p.groupe,
  });
});

// mesures prises en compte
window.cpRecherche = '';
for (const i of document.querySelectorAll('.cp .f-cherche')) i.addEventListener('input', () => { cpRecherche = i.value.trim().toLowerCase(); dash.draw('t_mesures'); });
/* la recherche et le filtre ⚠ ne portent que sur la liste complète de la Vue d'ensemble */
window.cpAlerte = '';
for (const s of document.querySelectorAll('.cp .f-alerte')) s.addEventListener('change', () => { cpAlerte = s.value; dash.draw('t_mesures'); });
const ALERTES = { surestime: 'Chiffrage annoncé surestimé', tres_surestime: 'Chiffrage annoncé très surestimé' };
dash.draw('f_groupe', (sel) => {
  const d = dash.data('ecarts');
  const p = cpParams(), prog = cpProgDetail();
  const g = d.status === 'ok' ? [...new Set(d.data.filter((r) => r.programme === prog && r.scenario === p.scenario && Number(r.annee) === p.annee).map((r) => r.groupe))] : [];
  sel.replaceChildren(new Option('Tous les postes', ''), ...g.map((x) => new Option(x, x)));
  sel.value = p.groupe && g.includes(p.groupe) ? p.groupe : '';
  sel.onchange = () => dash.setParams({ groupe: sel.value || null });
});
const NATURES = { budget: 'mesure', mesure: 'mesure', classement: 'classement', methode: 'méthode', effet_macro: 'effet économique', perimetre: 'périmètre' };
// thème d'une mesure : un seul onglet par mesure. D'abord le code (LFI-EMP-01 → EMP), puis les mots du libellé, sinon économie.
const CODES_THEME = { population: /^(IMM|MIG|FAM|NAT)$/, emploi: /^(EMP|SAL|JEU)$/, ecologie: /^(ENE|CLI|AGR|TRA|INV)$/, menages: /^(PRE|SOC|LOG|RET)$/ };
const MOTS_THEME = {
  population: /immigr|migrat|séjour|naissance|natalit|fécondit|crèche|accueil du jeune|garde d.enfant|allocation familiale|quotient familial|asile|\bAME\b|nationalit|regroupement/i,
  emploi: /^emploi|chômage|smic|salaire|licenci|heures|32 h|temps de travail|apprenti|france travail|garantie d.emploi|contrat de travail|cotisations? (salari|patronal)/i,
  ecologie: /climat|énergi|nucléaire|\bepr|renouvelable|éolien|solaire|rénovation|carbone|fossile|fioul|rail|ferroviaire|transport|écolog|agricult|carburant|tva verte|électricité|vélo|véhicule|émission/i,
  menages: /\brsa\b|prime d.activité|pension|retraite|minimum vieillesse|\bapl\b|aide au logement|impôt sur le revenu|\bcsg\b|prestation|garantie d.autonomie|bourse|allocation/i,
};
const THEMES_ORDRE = ['population', 'emploi', 'ecologie', 'menages'];
window.cpThemeMesure = (r) => {
  const m = /^[A-Z0-9]+-([A-Z]+)-?\d*/.exec(r.mesure || '');
  const code = m ? m[1] : '';
  if (code) {
    for (const t of THEMES_ORDRE) if (CODES_THEME[t].test(code)) return t;
    return 'economie';
  }
  for (const t of THEMES_ORDRE) if (MOTS_THEME[t].test(r.mesure || '')) return t;
  return 'economie';
};
const THEMES_ONGLETS = ['economie', 'emploi', 'population', 'menages', 'ecologie'];
window.cpRedessinerMesures = () => { dash.draw('t_mesures'); for (const t of THEMES_ONGLETS) dash.draw('t_mesures_' + t); };
const dessinerMesures = (theme) => (tb) => {
  const d = dash.data('mesures');
  tb.replaceChildren();
  if (d.status !== 'ok') return;
  const p = cpParams(), prog = cpProgDetail();
  const rows = d.data.filter((r) => r.programme === prog && r.scenario === p.scenario && Number(r.annee) === p.annee
    && Math.abs(Number(r.md)) >= 0.05
    && (theme ? cpThemeMesure(r) === theme
      : ((!p.groupe || r.groupe === p.groupe)
        && (!cpRecherche || r.mesure.toLowerCase().includes(cpRecherche))
        && (!cpAlerte || (cpAlerte === 'alerte' ? !!r.alerte : r.alerte === cpAlerte)))))
    .sort((a, b) => Math.abs(Number(b.md)) - Math.abs(Number(a.md)));
  for (const r of rows) {
    const md = Number(r.md), c = md > 0.05 ? 'bon' : (md < -0.05 ? 'mauvais' : '');
    cpLigneTableau(tb, r.cle, [[r.mesure], [r.groupe], [NATURES[r.nature] || r.nature], [cpSigne(md, 1), c], [cpSigne(Number(r.part_pib), 2), c]]);
    if (r.alerte && ALERTES[r.alerte]) {
      const s = document.createElement('span');
      s.className = `alerte ${r.alerte}`;
      s.textContent = r.alerte === 'tres_surestime' ? '⚠\uFE0E⚠\uFE0E' : '⚠\uFE0E';
      const an = Number(r.annonce_md), es = Number(r.estime_md);
      s.title = `${ALERTES[r.alerte]} : ${cpFmt(an, 1)} Md€ par an annoncés, ${cpFmt(es, 1)} Md€ estimés par le modèle (médian, plein effet)`
        + (es > 0 ? `, soit ${cpFmt(an / es, 1)} fois` : '');
      s.setAttribute('aria-label', s.title);
      tb.lastElementChild.firstElementChild.prepend(s);
    }
  }
};
dash.draw('t_mesures', dessinerMesures(null));
for (const t of THEMES_ONGLETS) dash.draw('t_mesures_' + t, dessinerMesures(t));

// choix du programme : une pastille par candidat (le menu déroulant reste en dessous, masqué)
dash.draw('chips_prog', (el) => {
  const progs = cpProgrammes().filter((x) => x !== CP_SQ);
  const cur = cpProgDetail();
  el.closest('.cp')?.style.setProperty('--prog', cpCouleur(cur));
  el.replaceChildren(...progs.map((x) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.title = x;
    b.setAttribute('aria-pressed', String(x === cur));
    const pt = document.createElement('i');
    pt.style.background = cpCouleur(x);
    b.append(pt, document.createTextNode(x.replace(/\s*\(.*$/, '')));
    b.addEventListener('click', () => dash.setParams({ programme: x, groupe: null }));
    return b;
  }));
});

// textes longs repliés : un clic sur une note la déplie ; le résumé garde ses points forts et faibles derrière un bouton
document.addEventListener('click', (ev) => {
  if (ev.target.closest('a, button, input, select')) return;
  const n = ev.target.closest('.cp section.card > p.note, .cp .vue-intro > p.note, .cp #entete > p.note');
  if (n) n.classList.toggle('ouvert');
});
document.getElementById('resume-plus')?.addEventListener('click', (ev) => {
  const r = document.getElementById('resume');
  const ouvert = r.classList.toggle('ouvert');
  ev.currentTarget.setAttribute('aria-expanded', String(ouvert));
  ev.currentTarget.textContent = ouvert ? 'Replier' : 'Voir les points forts et les points faibles';
});
