/** The five working days, plus the Saturday on which the pipeline runs. The week is the one in which this was built. */

export interface Day {
  slug: string;
  name: string;
  arabic: string;
  number: number;
  /** 11 Rajab 1448, written the way a calendar in Doha writes it */
  hijri: string;
  hijriArabic: string;
  team: string;
  question: string;
}

const hijri = (day: number) => ({ hijri: `${day} Rajab 1448`, hijriArabic: `${day.toLocaleString('ar-EG')} رجب` });

export const DAYS: Day[] = [
  { slug: 'sunday', name: 'Sunday', arabic: 'الأحد', number: 20, ...hijri(11), team: 'Commercial', question: 'Which fifty customers do we call this week?' },
  { slug: 'monday', name: 'Monday', arabic: 'الاثنين', number: 21, ...hijri(12), team: 'Product and marketing', question: 'Did the email work, and who gets the next one?' },
  { slug: 'tuesday', name: 'Tuesday', arabic: 'الثلاثاء', number: 22, ...hijri(13), team: 'Finance', question: 'Is this a fair price?' },
  { slug: 'wednesday', name: 'Wednesday', arabic: 'الأربعاء', number: 23, ...hijri(14), team: 'Operations', question: 'How many people do we need in Ramadan?' },
  { slug: 'thursday', name: 'Thursday', arabic: 'الخميس', number: 24, ...hijri(15), team: 'Leadership', question: 'Is the market up or down?' },
];

export const SATURDAY: Day = { slug: 'saturday', name: 'Saturday', arabic: 'السبت', number: 26, ...hijri(17), team: 'Engineering', question: 'What runs when nobody is at work?' };

export const day = (slug: string): Day => {
  const found = [...DAYS, SATURDAY].find((d) => d.slug === slug);
  if (!found) throw new Error(`There is no day called ${slug}`);
  return found;
};

export const REPO = 'https://github.com/barata90/sunday-to-thursday';
export const file = (path: string) => `${REPO}/${path.endsWith('/') || !path.includes('.') ? 'tree' : 'blob'}/main/${path.split('/').map(encodeURIComponent).join('/')}`;
export const LINKEDIN = 'https://www.linkedin.com/in/barata-a-81b051b6/';
export const GITHUB = 'https://github.com/barata90';
