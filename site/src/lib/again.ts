const wait = (ms: number) => new Promise((done) => setTimeout(done, ms));

/** One download that fails, on a train or behind an office proxy, must not end a visit. It is tried three times more. */
export async function again<T>(work: () => Promise<T>, pauses: readonly number[] = [300, 1000, 3000]): Promise<T> {
  for (const ms of pauses) {
    try {
      return await work();
    } catch {
      await wait(ms);
    }
  }
  return work();
}

/** Reads a file of this site completely, and calls anything but a full answer a failure. */
export const download = <T>(url: string, read: (response: Response) => Promise<T>): Promise<T> =>
  again(async () => {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`${url.split('/').at(-1)} did not load (HTTP ${response.status}). Reload the page to try again.`);
    return read(response);
  });
