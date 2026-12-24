'use client';

import { useEffect, useState } from 'react';

/** Any mark in a chart that carries data-tip explains itself under the pointer. */
export function Tips() {
  const [tip, setTip] = useState<{ text: string; x: number; y: number } | null>(null);
  useEffect(() => {
    const move = (e: PointerEvent) => {
      const mark = (e.target as Element | null)?.closest?.('[data-tip]');
      setTip(mark ? { text: mark.getAttribute('data-tip')!, x: e.clientX, y: e.clientY } : null);
    };
    const hide = () => setTip(null);
    addEventListener('pointermove', move, { passive: true });
    addEventListener('pointerdown', move, { passive: true });
    addEventListener('scroll', hide, { passive: true });
    return () => {
      removeEventListener('pointermove', move);
      removeEventListener('pointerdown', move);
      removeEventListener('scroll', hide);
    };
  }, []);
  if (!tip) return null;
  const left = Math.min(Math.max(8, tip.x + 14), Math.max(8, innerWidth - 300));
  const below = tip.y < 110;
  return (
    <div id="tip" role="presentation" style={{ left, top: below ? tip.y + 20 : undefined, bottom: below ? undefined : innerHeight - tip.y + 14 }}>
      {tip.text}
    </div>
  );
}
