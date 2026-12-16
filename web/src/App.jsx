import { useEffect, useState } from "react";
import { parseHash } from "./format.js";
import About from "./pages/About.jsx";
import { Buyer, Buyers } from "./pages/Buyers.jsx";
import Opportunities from "./pages/Opportunities.jsx";
import Overview from "./pages/Overview.jsx";
import { Tender, TenderSearch } from "./pages/Tender.jsx";

const LINKS = [["", "Overview"], ["buyers", "Buyers"], ["opportunities", "Open tenders"], ["tenders", "Tender checker"], ["about", "Method"]];

function Logo() {
  return (
    <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
      <rect width="28" height="28" rx="7" fill="#f5b301" />
      <path d="M7 20v-6M14 20V8M21 20v-9" stroke="#0d1b3d" strokeWidth="3.5" strokeLinecap="round" />
    </svg>
  );
}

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
      <header className="topbar">
        <div className="wrap">
          <a className="brand" href="#/">
            <Logo />
            Tender Competition Explorer
          </a>
          <nav>
            {LINKS.map(([to, name]) => (
              <a key={to} href={`#/${to}`} aria-current={section === to ? "page" : undefined}>{name}</a>
            ))}
          </nav>
        </div>
      </header>
      <main>{section === "" ? page : <div className="wrap">{page}</div>}</main>
      <footer>
        <div className="wrap">
          Risk indicators from published EU notices. They are not findings or accusations about any
          buyer or company. Source: TED, Publications Office of the European Union.
        </div>
      </footer>
    </>
  );
}
