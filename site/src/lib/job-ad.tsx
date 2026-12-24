import Link from '@/components/link';
import type { ReactNode } from 'react';
import { N } from '@/components/proof';
import { file, GITHUB, REPO } from './week';

/** The advertisement, line by line, and what answers each line. The lines are shortened. */
export type Line = [asked: string, answer: ReactNode];

const repo = (path: string, words: string) => <a href={file(path)}>{words}</a>;

export const DUTIES: Line[] = [
  [
    'Explore data to answer questions about customers, the product, operations and the business',
    <>
      Five questions, one page each: <Link href="/sunday">customers</Link>, <Link href="/monday">product</Link>, <Link href="/tuesday">money</Link>, <Link href="/wednesday">operations</Link>, <Link href="/thursday">the market</Link>.
    </>,
  ],
  [
    'Turn raw data into insight with Python, SQL and statistics',
    <>
      The {repo('sql/', 'SQL')} cleans and answers, {repo('week/', 'Python')} does the statistics, and {repo('notebooks/', 'five notebooks')} explain the thinking.
    </>,
  ],
  [
    'Prepare, clean and validate data from several sources',
    <>
      Five sources with 1.2 million rows. <Link href="/saturday#rows">Every row that is left out keeps its reason</Link>, a {repo('week/quality.py', 'data contract')} checks each new file, and {repo('data/official_totals.csv', '25 official totals')} check the result.
    </>,
  ],
  [
    'Find trends, relationships, outliers and changes',
    <>
      The {repo('notebooks/', 'notebooks')} look at the data before they model anything. They show <N id="double_lines" /> order lines that stand in the file twice, a label that changed its meaning, and <N id="missing_weeks" /> weeks that never arrived.
    </>,
  ],
  [
    'Build and maintain reports, dashboards, KPIs and metrics',
    <>
      A <a href="/report">live report</a> with six pages in NusaBI, a report tool that I built myself. Its 17 key figures are <Link href="/saturday#definitions">defined once</Link> and written for Power BI, Tableau and Looker as well.
    </>,
  ],
  [
    'Watch the data and flag what needs a closer look',
    <>
      A <Link href="/thursday#watch">watch list of districts</Link> that move differently from the country, with a guard against false alarms. On Saturday the <Link href="/saturday">check of the new file</Link> reports silent weeks and labels that jump.
    </>,
  ],
  [
    'Run statistical analyses and hypothesis tests',
    <>
      <Link href="/monday">Monday</Link> reads a test with Welch&rsquo;s method, after checking that the groups were drawn fairly. <Link href="/thursday#watch">Thursday</Link> tests 19 districts at once and holds the share of false alarms at 5%.
    </>,
  ],
  [
    'Design, analyse and interpret experiments and A/B tests',
    <>
      An email test with <N id="rows_email" /> people, read in full. The next one is <Link href="/monday#next">designed</Link>: <N id="call_test_size" /> customers in each half, <N id="call_test_sundays" /> Sundays, one look at the end.
    </>,
  ],
  [
    'Make visualisations that people without a technical background understand',
    <>
      This site. Each chart says in one sentence what it shows and keeps its numbers in a table below. The same week fits on <a href="/thursday-board-paper.pdf">one page for the board</a>.
    </>,
  ],
  [
    'Forecast, segment customers, analyse trends, model',
    <>
      A <Link href="/wednesday">forecast for Ramadan 2027</Link>, tried on <N id="moon_tests" /> past Ramadans. <Link href="/sunday#groups">Four groups of customers</Link> with four different actions. A <Link href="/thursday">price index</Link> that compares like with
      like.
    </>,
  ],
  [
    'Use basic machine learning where it adds value',
    <>
      Boosted trees were tried twice. On <Link href="/sunday">Sunday</Link> a formula that fits into one query did slightly better (<N id="list_per_call" /> against <N id="trees_per_call" /> per call). On <Link href="/tuesday">Tuesday</Link> they were about equal for land and
      houses. I kept the simple methods, because a colleague can read them.
    </>,
  ],
  [
    'Turn findings into practical recommendations and explain what they mean',
    <>
      Every day ends with what I would tell the team, step by step. The five days together make <a href="/thursday-board-paper.pdf">one page for the board</a>.
    </>,
  ],
  [
    'Agree with stakeholders on requirements, metrics and success',
    <>
      {repo('docs/briefs/README.md', 'Five example briefs')}: the decision, the measure, what counts as success, and what is left out on purpose. The teams in them are imagined.
    </>,
  ],
  [
    'Improve data processes, reporting and workflows',
    <>
      {repo('docs/better-processes.md', 'Seven things that could run better')}, with their size where I could measure it. One command now does the whole week in about a minute.
    </>,
  ],
  [
    'Work with Product, Commercial, Finance, Operations and Engineering',
    <>
      One page for each, in the words of the team. {repo('docs/working-with-teams.md', 'My plan for the first month')} says what each team gets and what I would need from it.
    </>,
  ],
  [
    'Document approaches, assumptions, methods and findings',
    <>
      {repo('docs/methods/', 'A card for each method')}, {repo('docs/assumptions.md', 'the assumptions')} with what happens if one is wrong, {repo('docs/decisions.md', 'the decisions')}, and a {repo('docs/data-dictionary.md', 'data dictionary')} that a test keeps complete.
    </>,
  ],
];

export const REQUIRED: Line[] = [
  ['A bachelor’s degree in a quantitative subject', <>Statistics, at Politeknik Statistika STIS in Jakarta. Since 2026 I have been studying for a master&rsquo;s in artificial intelligence at Universitas Syiah Kuala.</>],
  [
    'Strong Python and SQL',
    <>
      {repo('week/', 'Python')}, {repo('sql/', 'SQL')}, and <Link href="/numbers">every query</Link>, which you can change and run on this site.
    </>,
  ],
  [
    'Statistics, probability and quantitative analysis',
    <>
      More than ten years at Statistics Indonesia. Here: a range next to every estimate, methods tried on the past before they are used, a <Link href="/wednesday">waiting-line model</Link>, and a <Link href="/monday">simulation</Link> of what happens when somebody looks at a
      test too early.
    </>,
  ],
  [
    'Data preparation, exploration and quality',
    <>
      <Link href="/saturday">Break the ministry&rsquo;s file yourself</Link> and see what the check says.
    </>,
  ],
  [
    'Finding trends, relationships and anomalies',
    <>
      <Link href="/thursday">Four headlines</Link> that the file offers and that are wrong.
    </>,
  ],
  [
    'pandas, NumPy and other Python libraries',
    <>
      pandas, NumPy, SciPy, scikit-learn, LightGBM, Matplotlib and PyArrow, in {repo('week/', 'the analysis')} and {repo('notebooks/', 'the notebooks')}.
    </>,
  ],
  [
    'The basics of machine learning',
    <>
      Learn from the past, test on what came later, and beat a simple rule first. {repo('docs/methods/sunday.md', 'Sunday’s card')} says how, and when the model has to be fitted again.
    </>,
  ],
  [
    'Power BI, Tableau, Looker or a similar tool',
    <>
      A {repo('bi/power-bi', 'Power BI project')}, a {repo('bi/tableau', 'Tableau workbook')} and a {repo('bi/looker', 'Looker project')} from one catalogue, and the <a href="/report">report in NusaBI</a>. The first three pass automatic checks. I have not opened them in the
      programs.
    </>,
  ],
  [
    'Clear and concise communication',
    <>
      <Link href="/">The first page</Link> answers all five questions in a few sentences each.
    </>,
  ],
  ['Strong written and spoken English', <>The writing is on this site. The speaking is best judged in a call. Pick any of the five days and I will walk you through it.</>],
  [
    'At ease with technical teams and with business people',
    <>
      Each page starts with the answer for the team and ends with the files for the colleague who has to maintain it. {repo('docs/briefs/README.md', 'The briefs')} are for the first group, {repo('docs/runbook.md', 'the runbook')} is for the second.
    </>,
  ],
  [
    'Attention to detail and structured problem solving',
    <>
      <Link href="/numbers">Every underlined number has its query</Link>. The money in the open file agrees with the ministry&rsquo;s own totals for July and August 2026 <Link href="/thursday#totals">to the riyal</Link>.
    </>,
  ],
];

export const PREFERRED: Line[] = [
  [
    'Experience from studies, projects or work',
    <>
      More than ten years of official statistics, and <a href={GITHUB}>other projects on GitHub</a>.
    </>,
  ],
  ['Customer, commercial, financial, product or operational data', <>Customers and their orders on Sunday, a product test on Monday, prices and loans on Tuesday, a service counter on Wednesday, a market on Thursday.</>],
  [
    'Experiments, A/B tests and statistical models',
    <>
      <Link href="/monday">Monday</Link>. Put in the numbers of your own test and it tells you what you can say.
    </>,
  ],
  [
    'Excel next to Python and SQL',
    <>
      {repo('excel/week.xlsx', 'A workbook')} with 13,791 live formulas and no macros. Twelve of its results are compared with this site, and all of them agree.
    </>,
  ],
  [
    'Git and GitHub',
    <>
      <a href={REPO}>The repository</a>, with its history, and <a href={`${REPO}/actions`}>checks</a> that run on every change. The last of them opens this site from another computer and uses it as you would.
    </>,
  ],
  ['Jupyter notebooks', <>{repo('notebooks/', 'Five of them')}, one per day. Each ends by comparing its own numbers with this site.</>],
  [
    'A cloud: AWS, Azure or Google Cloud',
    <>
      {repo('aws/README.md', 'The Saturday pipeline on AWS')}, written as code and run in an emulator with the real functions. Not deployed to a paid account yet.
    </>,
  ],
  [
    'A warehouse: BigQuery, Snowflake, Redshift or Databricks',
    <>
      <Link href="/saturday#warehouses">One set of queries, five engines</Link>, the same answers. {repo('snowflake/README.md', 'The Snowflake side')} has roles, budgets, tests and a safe way to publish. It ran on emulators and open-source engines.
    </>,
  ],
  [
    'Predictive analytics and machine learning projects',
    <>
      <Link href="/sunday">Who will stop ordering</Link>, <Link href="/tuesday">what a plot is likely to cost</Link>, <Link href="/wednesday">how busy Ramadan will be</Link>. Each was tested on data it had never seen.
    </>,
  ],
  [
    'Generative AI and tools that use it',
    <>
      <Link href="/saturday#assistant">Seven tools for AI assistants</Link>, among them one that marks <Link href="/saturday#draft">numbers an assistant made up</Link>, and a {repo('snowflake/6_ask_in_words.sql', 'semantic view')} for questions in plain English.
    </>,
  ],
  ['A portfolio', <>You are looking at it.</>],
];

export const SKILLS: Line[] = [
  [
    'Business analytics',
    <>
      <Link href="/sunday">Fifty calls</Link> that reach <N id="list_share" /> of the sales that are about to stop.
    </>,
  ],
  [
    'Finance',
    <>
      <Link href="/tuesday">A fair price</Link> with a range, and what it means for a loan. <Link href="/thursday#totals">Money paid</Link>, reconciled with the ministry to the riyal.
    </>,
  ],
  ['Business insights', <>Matching the email to past purchases added nothing we could measure. <Link href="/monday">Send the better one to everybody</Link>.</>],
  [
    'Trend analysis',
    <>
      <Link href="/thursday">Land since 2020</Link>, like for like, next to the average that misleads.
    </>,
  ],
  [
    'Computer science',
    <>
      A <Link href="/numbers">database that runs inside this page</Link>, a <Link href="/saturday">state machine</Link>, an <Link href="/saturday#assistant">interface for AI assistants</Link>, and {repo('tests/', 'tests')} for all of it.
    </>,
  ],
  [
    'Visualization',
    <>
      The charts here are drawn by hand in code. Those in the <a href="/report">live report</a> come from my own tool.
    </>,
  ],
  ['Snowflake', <>{repo('snowflake/README.md', 'Seven scripts')} from the first role to questions in plain English, and all queries in its language.</>],
  ['Amazon Web Services', <>{repo('aws/README.md', 'S3, Lambda, Step Functions, a schedule and alarms')}, as code.</>],
  [
    'Relationship development',
    <>
      Sunday finds the customers whose relationship is cooling. {repo('docs/working-with-teams.md', 'The first month')} is about the one with the teams, and {repo('docs/letter-to-the-ministry.md', 'a draft letter')} about the one with the owner of the data.
    </>,
  ],
  [
    'Business',
    <>
      Each answer has a price tag: <N id="list_per_call" /> at stake per call, <N id="men_per_1000" /> per 1,000 emails, <N id="never_paid" /> that was counted and never paid.
    </>,
  ],
];
