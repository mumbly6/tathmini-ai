import "./globals.css";
import RegisterServiceWorker from "./register-service-worker";

export const metadata = {
  title: "Tathmini AI",
  description: "Offline-first competency assessment for Kenyan classrooms"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body><RegisterServiceWorker />{children}</body></html>;
}
