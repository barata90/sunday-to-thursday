import NextLink from 'next/link';
import type { ComponentProps } from 'react';

/** Next.js would fetch every linked page in advance, about fifteen requests per visit. The pages are small, so a click is early enough. */
export default function Link(props: ComponentProps<typeof NextLink>) {
  return <NextLink prefetch={false} {...props} />;
}
