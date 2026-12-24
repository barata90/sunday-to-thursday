/** Reading and planning an A/B test, with the formulas written out. */

/** The area under the normal curve left of z (Abramowitz and Stegun 7.1.26, error below 0.0000002) */
export function normal(z: number): number {
  const t = 1 / (1 + 0.3275911 * Math.abs(z) * Math.SQRT1_2);
  const tail = ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp((-z * z) / 2);
  return z >= 0 ? 1 - tail / 2 : tail / 2;
}

export interface Reading {
  rateA: number;
  rateB: number;
  change: number;
  low: number;
  high: number;
  p: number;
  /** Chance of a split this uneven if both groups were meant to be the same size */
  splitP: number;
}

export function read(a: { people: number; buyers: number }, b: { people: number; buyers: number }): Reading {
  const rateA = a.buyers / a.people;
  const rateB = b.buyers / b.people;
  const pooled = (a.buyers + b.buyers) / (a.people + b.people);
  const change = rateB - rateA;
  const error = Math.sqrt((rateA * (1 - rateA)) / a.people + (rateB * (1 - rateB)) / b.people);
  const pooledError = Math.sqrt(pooled * (1 - pooled) * (1 / a.people + 1 / b.people));
  const half = 1.959964 * error;
  const split = (a.people - b.people) / Math.sqrt(a.people + b.people);
  return { rateA, rateB, change, low: change - half, high: change + half, p: pooledError ? 2 * (1 - normal(Math.abs(change / pooledError))) : 1, splitP: 2 * (1 - normal(Math.abs(split))) };
}

/** People needed in each group to notice a change of this size four times out of five */
export function peopleNeeded(rate: number, change: number): number {
  const other = rate + change;
  if (!(rate > 0 && rate < 1 && other > 0 && other < 1) || change === 0) return Number.NaN;
  const z = 1.959964 + 0.841621;
  return Math.ceil((z * z * (rate * (1 - rate) + other * (1 - other))) / change ** 2);
}
