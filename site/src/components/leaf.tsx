import type { Day } from '@/lib/week';

/** One sheet of the calendar: both languages, both calendars. */
export function Leaf({ day, ask = false, hole }: { day: Day; ask?: boolean; hole?: string }) {
  return (
    <div className="leaf-shadow">
      <div className="leaf" style={hole ? { ['--hole' as string]: hole } : undefined}>
        <div className="names">
          <span>{day.name}</span>
          <span lang="ar" dir="rtl">
            {day.arabic}
          </span>
        </div>
        <div className="num" aria-hidden="true">
          {day.number}
        </div>
        <div className="dates">
          <span>December 2026</span>
          <span lang="ar" dir="rtl" title={day.hijri}>
            {day.hijriArabic}
          </span>
        </div>
        {ask && (
          <>
            <p className="team">{day.team}</p>
            <p className="ask">{day.question}</p>
          </>
        )}
      </div>
    </div>
  );
}
