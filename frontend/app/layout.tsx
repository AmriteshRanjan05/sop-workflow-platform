import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "SOP Workflow Reviewer", description: "Extract and review structured business workflows from SOP documents." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
