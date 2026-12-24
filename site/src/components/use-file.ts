'use client';

import { useEffect, useState } from 'react';

/** Loads one JSON file from /data once. */
export function useFile<T>(name: string): { data: T | null; error: string | null } {
  const [state, setState] = useState<{ data: T | null; error: string | null }>({ data: null, error: null });
  useEffect(() => {
    let alive = true;
    fetch(`/data/${name}`)
      .then((r) => (r.ok ? (r.json() as Promise<T>) : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => alive && setState({ data, error: null }))
      .catch((e: Error) => alive && setState({ data: null, error: `The data for this tool did not load (${e.message}). Reload the page to try again.` }));
    return () => {
      alive = false;
    };
  }, [name]);
  return state;
}
