import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = { title: 'SparshAI — Learn beyond sight', description: 'An accessible tactile learning workspace for science.' };
export default function RootLayout({ children }: Readonly<{children: React.ReactNode}>) { return <html lang="en"><body>{children}</body></html>; }
