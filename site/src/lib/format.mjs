// Turn codebook level names into words a reader recognises.
const WORDS = {
  cohort_stm: 'Cohort state-transition', individual_stm: 'Individual state-transition', psm: 'Partitioned survival',
  des: 'Discrete-event simulation', decision_tree: 'Decision tree', transmission: 'Transmission', hybrid: 'Hybrid',
  cost_utility: 'Cost-utility', cost_effectiveness: 'Cost-effectiveness', cost_benefit: 'Cost-benefit',
  health_care_payer: 'Health care payer', societal: 'Societal', both: 'Both', qaly: 'QALY', daly: 'DALY',
  life_years: 'Life years', natural_units: 'Natural units', government_or_hta: 'Government or HTA', nonprofit: 'Non-profit',
  not_reported: 'Not reported', not_applicable: 'Not applicable', unclear: 'Unclear', none: 'None',
  cheers_2022: 'CHEERS 2022', cheers_2013_only: 'CHEERS 2013 only', creative_commons: 'Creative Commons',
  base_r: 'Base R', data_table: 'data.table', tidyverse: 'tidyverse', rmarkdown_or_quarto: 'R Markdown or Quarto',
  renv_lockfile: 'renv lockfile', github_actions: 'GitHub Actions', testthat: 'testthat', tinytest: 'tinytest',
  rm_list_ls: 'rm(list = ls())', install_packages: 'install.packages()', setwd: 'setwd()', absolute_paths: 'Absolute paths',
  darth: 'DARTH', tidyverse_style: 'tidyverse style', evpi: 'EVPI', evppi: 'EVPPI', evsi: 'EVSI', rcpp: 'Rcpp', cpp: 'C++',
  stan_or_jags: 'Stan or JAGS', excel_inputs: 'Excel inputs', r_and_packages: 'R and packages', r_only: 'R only',
  packages_only: 'Packages only', on_request: 'On request', github: 'GitHub', gitlab: 'GitLab', osf: 'OSF', zenodo: 'Zenodo',
  cran: 'CRAN', paper_links_repo: 'Paper links to the code', repo_cites_paper: 'Code cites the paper', link_resolves: 'Link works',
  snake_case: 'snake_case', camelCase: 'camelCase', 'dot.case': 'dot.case', half_cycle: 'Half-cycle', simpsons: "Simpson's",
  life_table: 'Life-table', zenodo_doi: 'Zenodo DOI', citation_cff: 'CITATION.cff', r_citation_file: 'R CITATION file',
  several_scripts: 'Several scripts', single_script: 'Single script', package: 'R package', pipeline: 'Pipeline',
  quarto_or_rmarkdown: 'Quarto or R Markdown', true: 'Yes', false: 'No', yes: 'Yes', no: 'No',
};
const ICD = { I: 'Infectious diseases', II: 'Neoplasms', III: 'Blood and immune', IV: 'Endocrine and metabolic', V: 'Mental and behavioural',
  VI: 'Nervous system', VII: 'Eye', VIII: 'Ear', IX: 'Circulatory', X: 'Respiratory', XI: 'Digestive', XII: 'Skin',
  XIII: 'Musculoskeletal', XIV: 'Genitourinary', XV: 'Pregnancy and childbirth', XVI: 'Perinatal', XVII: 'Congenital',
  XVIII: 'Symptoms and signs', XIX: 'Injury and poisoning', XX: 'External causes', XXI: 'Health services', XXII: 'Special purposes (incl. COVID-19)' };

export function word(v) {
  const s = String(v);
  if (s in WORDS) return WORDS[s];
  const m = s.match(/^([IVX]+)_[a-z_]+$/);
  if (m && ICD[m[1]]) return ICD[m[1]];
  if (/^[a-z]+(_[a-z0-9]+)*$/.test(s)) { const t = s.replace(/_/g, ' '); return t[0].toUpperCase() + t.slice(1); }
  return s;
}
export function show(v) {
  if (v === undefined || v === null || v === '') return '';
  if (Array.isArray(v)) return v.map(word).join(', ');
  if (typeof v === 'object') return Object.entries(v).map(([k, x]) => `${word(k)}: ${Array.isArray(x) ? x.join(', ') : x}`).join('; ');
  return word(v);
}
export function parts(s) { return String(s || '').split(';').map((x) => x.trim()).filter(Boolean); }
export const STATUS = {
  agreed: ['agreed', 'Two AI extractors agreed'], adjudicated: ['adjudicated', 'Decided by AI adjudicator'], unresolved: ['unresolved', 'Unresolved, needs a person'],
  computed: ['computed', 'Computed by script'], reviewed: ['reviewed', 'Checked by a person'], single: ['adjudicated', 'One AI extractor only'],
};
export function num(n) { return n === '' || n === undefined || n === null ? '' : String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
let counter = 0;
export function nextId(prefix = 'v') { counter += 1; return `${prefix}-${counter}`; }
// Short, familiar names for the catalogue table (full names are used everywhere else).
const SHORT = { cohort_stm: 'Cohort Markov', individual_stm: 'Microsimulation', psm: 'Partitioned survival', des: 'Discrete-event', decision_tree: 'Decision tree' };
export function short(v) { return SHORT[v] || word(v); }
