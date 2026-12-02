import { readFileSync } from "node:fs";
import { join } from "node:path";
import "./style.css";

export const metadata = {
  title: "NutriGenius · Recipe Search",
  description: "Explore Indian recipes and compare two search rankers.",
  icons: { icon: "/brand/logo.webp" },
};

const navigation = readFileSync(join(process.cwd(), "public/brand/nav.html"), "utf8")
  .replace('data-nav="search"', 'aria-current="page"');

export default function Layout({ children }) {
  return (
    <html lang="en">
      <head><link rel="stylesheet" href="/brand/theme.css" /></head>
      <body>
        <div className="site-navigation" dangerouslySetInnerHTML={{ __html: navigation }} />
        {children}
      </body>
    </html>
  );
}
