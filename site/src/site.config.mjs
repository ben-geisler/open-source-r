// Facts about the site that are not data.
export const site = {
  name: 'Open-source R models for health economic evaluation',
  description: 'A catalogue of open-source decision-analytic models written in R, from a systematic review, with the evidence behind every extracted value.',
  unit: 'Department of Health Management and Health Economics, University of Oslo',
  unitUrl: 'https://www.med.uio.no/helsam/english/',
  contactEmail: 'b.p.geisler@medisin.uio.no',
  repoUrl: 'https://github.com/ben-geisler/open-source-r',
  // Named at the review lead's request. Interns are listed by full name (since 19 December 2026).
  people: {
    lead: 'Ben Geisler',
    with: ['Emily A. Burger'],
    cohorts: [
      ['Intern cohort 1', ['Alice Bertain', 'Elena Bonacorsi', 'Pietro Olmo Leone Negri', 'Virginia Ricci']],
      ['Intern cohort 2', ['Ayman Hamed', 'Filip Omarsson', 'Lucy Huongluu', 'Marina Patzecchini']],
    ],
  },
  indexable: false, // set to true when the catalogue is ready to be found by search engines
  status: 'Work in progress: values were extracted by AI models and scripts and have not yet been checked by a person.',
};
