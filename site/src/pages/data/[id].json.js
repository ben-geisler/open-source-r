// One JSON file per record, used by the review page.
import details from '../../data/details.json';

export function getStaticPaths() {
  return Object.keys(details).map((id) => ({ params: { id } }));
}

export function GET({ params }) {
  const d = details[params.id];
  const units = [];
  for (const p of d.papers) {
    if (Object.keys(p.fields).length) units.push({ unit: 'paper', unit_id: p.id, name: `Paper: ${p.first_author} ${p.year}`, doi: p.doi, fields: p.fields });
  }
  if (Object.keys(d.repo_fields).length) {
    const prim = d.code.find((c) => c.role === 'primary') || d.code[0] || {};
    units.push({ unit: 'repo', unit_id: d.repo_unit, name: `Code: ${prim.repo || d.repo_unit}`, repo: prim.repo || '', commit: prim.commit || '', fields: d.repo_fields });
  }
  return new Response(JSON.stringify({ id: d.id, label: d.label, title: d.title, units }), { headers: { 'Content-Type': 'application/json' } });
}
