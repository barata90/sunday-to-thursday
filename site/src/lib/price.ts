/** The price check, the same steps as week/tuesday.py. Real deals nearby, the newest and most similar ones weigh most. */

export type Deal = [day: number, area: number, price: number];

export interface Kind {
  kind: string;
  deals: number;
  typical_miss: number;
  inside: number;
  low: number;
  high: number;
  look_back: number;
  size: number;
  memory: number;
  likeness: number;
}

export interface Weighted {
  day: number;
  area: number;
  price: number;
  /** The price per square metre moved to the size that was asked for */
  adjusted: number;
  /** Share of the total weight */
  weight: number;
}

export interface Fair {
  perM2: number;
  low: number;
  high: number;
  deals: Weighted[];
}

export function weightedMedian(items: Array<{ value: number; weight: number }>): number {
  const sorted = [...items].sort((a, b) => a.value - b.value);
  const half = sorted.reduce((sum, i) => sum + i.weight, 0) / 2;
  let running = 0;
  for (const item of sorted) {
    running += item.weight;
    if (running >= half) return item.value;
  }
  return Number.NaN;
}

export function fairPrice(deals: Deal[], kind: Kind, area: number, today: number): Fair {
  const size = Math.log(area);
  const raw = deals.map(([day, a, price]) => {
    const other = Math.log(a);
    return { day, area: a, price, value: Math.log(price) + kind.size * (size - other), weight: Math.exp(-(today - day) / kind.memory - 0.5 * ((size - other) / kind.likeness) ** 2) + 1e-9 };
  });
  const total = raw.reduce((sum, d) => sum + d.weight, 0);
  const perM2 = Math.exp(weightedMedian(raw));
  return {
    perM2,
    low: perM2 * (1 + kind.low),
    high: perM2 * (1 + kind.high),
    deals: raw.map((d) => ({ day: d.day, area: d.area, price: d.price, adjusted: Math.exp(d.value), weight: d.weight / total })).sort((a, b) => b.weight - a.weight),
  };
}
