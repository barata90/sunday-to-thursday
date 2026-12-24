'use client';

import { useEffect, useState } from 'react';
import { download } from '@/lib/again';

/** Loads one JSON file from /data once. */
export function useFile<T>(name: string): { data: T | null; error: string | null } {
  const [state, setState] = useState<{ data: T | null; error: string | null }>({ data: null, error: null });
  useEffect(() => {
    let alive = true;
    download(`/data/${name}`, (response) => response.json() as Promise<T>)
      .then((data) => alive && setState({ data, error: null }))
      .catch((e: Error) => alive && setState({ data: null, error: e.message }));
    return () => {
      alive = false;
    };
  }, [name]);
  return state;
}
