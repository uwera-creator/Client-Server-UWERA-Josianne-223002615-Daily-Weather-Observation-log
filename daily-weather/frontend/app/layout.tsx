import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = {title: 'Daily Weather | Project 105', description: 'Client-server daily weather observation log', authors: [{name: 'UWERA Josiane (223002615)'}], creator: 'UWERA Josiane', publisher: 'UWERA Josiane'};
export default function RootLayout({children}: {children: React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
