import "./style.css";

export const metadata = {
  title: "NutriGenius · Recipe Search",
  description: "Explore Indian recipes and compare two search rankers.",
};

export default function Layout({ children }) {
  return <html lang="en"><body>{children}</body></html>;
}
