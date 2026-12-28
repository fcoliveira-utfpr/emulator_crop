// Pieces shared by the analysis tabs.

import { download, toCsv } from '../engine/io.js';
import { GROUP_ORDER, groupLabel, LEVEL_COLORS, levelLabel } from '../engine/units.js';
import { t } from '../i18n.js';
import { h, auto, fmt } from './dom.js';

/** <select> of every output of the emulator, grouped. */
export function variableSelect(ctx, onChange = (v) => ctx.setVariable(v)) {
  const { emu } = ctx, groups = {};
  for (const m of Object.values(emu.meta)) (groups[m.group] ??= []).push(m);
  const sel = h('select.variable', { 'aria-label': t('Output analysed', 'Variável analisada'), onchange: (e) => onChange(e.target.value) },
    GROUP_ORDER.filter((g) => groups[g]).map((g) => h('optgroup', { label: groupLabel(g) },
      groups[g].map((m) => h('option', { value: m.name }, `${m.label} (${m.unit})${m.level === 'not recommended' ? ' ⚠' : ''}`)))));
  sel.value = ctx.variable;
  return h('label.inline', h('span', t('Output', 'Variável')), sel);
}

/** Panel header: title, lead text, controls and the CSV export. */
export function header(title, lead, controls = [], exportFn = null) {
  return h('header.panel-head',
    h('div.titles', h('h1', title), lead ? h('p.lead', lead) : null),
    h('div.controls', controls, exportFn ? h('button.secondary.export', { type: 'button', onclick: exportFn }, t('Download CSV', 'Baixar CSV')) : null));
}

export const exporter = (name, rows, columns) => () => download(name, toCsv(rows, columns));

/** Level badge of an output. */
export function levelBadge(level) {
  return h('span.badge', { style: { '--c': LEVEL_COLORS[level] ?? LEVEL_COLORS.unknown }, title: t('Acceptance level in the 5° spatial block validation', 'Nível de aceitação na validação por blocos espaciais de 5°') }, h('i'), levelLabel(level));
}

/** Warning when the analysed output is not reliable. */
export function levelNote(ctx, name) {
  const m = ctx.emu.meta[name];
  if (m.level === 'not recommended') return h('p.note.warn', t(`“${m.label}” is “not recommended” in the validation (R² ${fmt(m.r2, 2)}): use it only as a rough indication.`, `“${m.label}” tem nível de aceitação não recomendado na validação (R² ${fmt(m.r2, 2)}): use apenas como indicação grosseira.`));
  if (m.level === 'caution') return h('p.note', t(`“${m.label}” has the acceptance level “caution” in the validation (RMSE ${auto(m.rmse * m.scale)} ${m.unit}).`, `“${m.label}” tem nível de aceitação “com cautela” na validação (RMSE ${auto(m.rmse * m.scale)} ${m.unit}).`));
  return null;
}

/** AquaCrop: warning when yields are too close to zero to tell from a crop failure. The emulator always
 * returns a yield and dates, also for seasons in which the crop would not emerge; below its own error
 * (validation RMSE) the yield is not distinguishable from zero. `rows`: rainfed or irrigated seasons;
 * `minShare`: smallest share of seasons that raises the warning. */
export function failureNote(emu, rows, minShare = 0.1) {
  if (emu.family !== 'aquacrop') return null;
  const m = emu.meta[emu.keys.yield], limit = m.rmse * m.scale;
  const y = rows.map((r) => r.outputs[emu.keys.yield] * m.scale).filter(Number.isFinite);
  const low = y.filter((v) => v < limit).length;
  if (!low || low / y.length < minShare) return null;
  const lim = `${fmt(limit, 2)} ${m.unit}`;
  return h('p.note.warn', y.length === 1
    ? t(`Possible crop failure: the yield is below the error of the AquaCrop emulator (${lim}), so it cannot be told from zero. The emulator does not identify seasons in which the crop would not emerge or would be lost; disregard the dates of this season.`,
      `Possível perda total: a produtividade está abaixo do erro do emulador do AquaCrop (${lim}) e não se distingue de zero. O emulador não identifica safras em que a cultura não emergiria ou seria perdida; desconsidere as datas desta safra.`)
    : t(`Possible crop failure in ${low} of ${y.length} seasons (${fmt(100 * low / y.length, 0)} %): their yield is below the error of the AquaCrop emulator (${lim}), so it cannot be told from zero. The emulator does not identify seasons in which the crop would not emerge or would be lost; disregard their dates.`,
      `Possível perda total em ${low} de ${y.length} safras (${fmt(100 * low / y.length, 0)} %): a produtividade delas está abaixo do erro do emulador do AquaCrop (${lim}) e não se distingue de zero. O emulador não identifica safras em que a cultura não emergiria ou seria perdida; desconsidere as datas delas.`));
}

/** Domain flags of a set of predicted seasons. */
export function domainSummary(rows) {
  const out = rows.filter((r) => r.outOfDomain?.length), rare = rows.filter((r) => !r.outOfDomain?.length && r.rare?.length), bad = rows.filter((r) => !r.ok);
  const list = (names) => `${names.slice(0, 6).join(', ')}${names.length > 6 ? '…' : ''}`;
  const items = [];
  if (bad.length) items.push(h('li.err', t(`${bad.length} season(s) not computed: ${bad[0].reason}.`, `${bad.length} safra(s) sem cálculo: ${bad[0].reason}.`)));
  if (out.length) {
    const names = [...new Set(out.flatMap((r) => r.outOfDomain))];
    items.push(h('li.err', t(`${out.length} season(s) with inputs outside the training domain (${list(names)}): extrapolation, do not base conclusions on them.`, `${out.length} safra(s) com entradas fora do domínio de treino (${list(names)}): extrapolação, não tire conclusões delas.`)));
  }
  if (rare.length) {
    const names = [...new Set(rare.flatMap((r) => r.rare))];
    items.push(h('li.warn', t(`${rare.length} season(s) with inputs rare in training (outside 0.5–99.5 %: ${list(names)}).`, `${rare.length} safra(s) com entradas raras no treino (fora de 0,5–99,5 %: ${list(names)}).`)));
  }
  if (items.length) return h('ul.flags', items);
  return h('ul.flags', h('li.ok', rows.length === 1 ? t('Season inside the training domain.', 'Safra dentro do domínio de treino.') : t(`All ${rows.length} seasons inside the training domain.`, `Todas as ${rows.length} safras dentro do domínio de treino.`)));
}

/** Simple data table. `cols`: [[label, fn | key, align?]] */
export function table(rows, cols, cls = '') {
  return h(`div.table-wrap${cls}`, h('table.data',
    h('thead', h('tr', cols.map(([label, , align]) => h('th', { class: align ?? '' }, label)))),
    h('tbody', rows.map((r) => h('tr', cols.map(([, f, align]) => h('td', { class: align ?? '' }, typeof f === 'function' ? f(r) : r[f])))))));
}

export const grid = (...cards) => h('div.grid', cards);
