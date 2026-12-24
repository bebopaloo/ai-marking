import { useEffect, useState } from 'react';

/** Loads one data file when the screen opens. */
export function useData<T>(file: string): { data: T | null; error: string | null } {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let open = true;
    fetch(`./data/${file}`)
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<T>; })
      .then((d) => { if (open) setData(d); })
      .catch((e: unknown) => { if (open) setError(String(e)); });
    return () => { open = false; };
  }, [file]);
  return { data, error };
}
