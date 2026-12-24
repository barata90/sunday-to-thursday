/** How long people wait, and how many counters keep the wait short (Erlang C, for visitors who arrive at random). */

export function averageWait(perHour: number, minutes: number, counters: number): number {
  const load = (perHour * minutes) / 60; // how many counters would be busy if nobody ever waited
  if (counters <= load) return Number.POSITIVE_INFINITY;
  let blocked = 1;
  for (let n = 1; n <= counters; n++) blocked = (load * blocked) / (n + load * blocked);
  const mustWait = blocked / (1 - (load / counters) * (1 - blocked));
  return (mustWait * minutes) / (counters - load);
}

export function countersNeeded(perHour: number, minutes: number, acceptable: number): number {
  if (!(perHour > 0 && minutes > 0 && acceptable > 0)) return 0;
  let counters = Math.max(1, Math.ceil((perHour * minutes) / 60));
  while (averageWait(perHour, minutes, counters) > acceptable) counters++;
  return counters;
}
