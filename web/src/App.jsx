import { useEffect, useState } from "react";
import { parseHash } from "./format.js";
import About from "./pages/About.jsx";
import { Buyer, Buyers } from "./pages/Buyers.jsx";
import Opportunities from "./pages/Opportunities.jsx";
import Overview from "./pages/Overview.jsx";
import { Tender, TenderSearch } from "./pages/Tender.jsx";

const LINKS = [["", "Overview"], ["buyers", "Buyers"], ["opportunities", "Open tenders"], ["tenders", "Tender checker"], ["about", "Method"]];

export default function App() {
  const [route, setRoute] = useState(() => parseHash(window.location.hash));
  useEffect(() => {
    const change = () => {
      setRoute(parseHash(window.location.hash));
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  const [section = "", id] = route.parts;
  let page = <Overview />;
  if (section === "buyers") page = id ? <Buyer key={id} id={id} /> : <Buyers query={route.query} />;
  else if (section === "opportunities") page = <Opportunities />;
  else if (section === "tenders") page = id ? <Tender key={id} id={id} /> : <TenderSearch />;
  else if (section === "about") page = <About />;
  return (
    <>
      <header>
        <span className="brand">Tender Competition Explorer</span>
        <nav>
          {LINKS.map(([to, name]) => (
            <a key={to} href={`#/${to}`} aria-current={section === to ? "page" : undefined}>{name}</a>
          ))}
        </nav>
      </header>
      <main>{page}</main>
      <footer>
        Risk indicators from published EU notices. They are not findings or accusations about any
        buyer or company. Source: TED, Publications Office of the European Union.
      </footer>
    </>
  );
}
