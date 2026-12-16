import { useState } from "react";
import { useApi } from "../api.js";
import { CountryPicker, ShareBars, Stat, Status } from "../components.jsx";
import { COUNTRIES, num, pct } from "../format.js";

export default function Overview() {
  const [country, setCountry] = useState("DEU");
  const countries = useApi("/countries");
  const categories = useApi("/categories", { country });
  const meta = useApi("/meta");
  const rows = (categories.data || [])
    .filter((c) => c.reportable)
    .slice(0, 20)
    .sort((a, b) => b.rate - a.rate)
    .map((c) => ({ ...c, key: c.cpv2, name: c.label }));
  return (
    <>
      <h1>How much competition do public tenders attract?</h1>
      <p>
        A <strong>single-bid lot</strong> is a contract part that received exactly one tender. It is
        a sign of weak competition, not of wrongdoing: niche products often have one supplier.
      </p>
      <Status {...countries} />
      <div className="stats">
        {(countries.data || []).map((c) => (
          <Stat
            key={c.country}
            label={COUNTRIES[c.country]}
            value={pct(c.rate)}
            note={`single-bid lots, of ${num(c.n)}. Per notice: ${pct(c.notice_weighted)}; without medical supplies: ${pct(c.without_medical)}`}
          />
        ))}
      </div>
      <h2>By category</h2>
      <div className="filters"><CountryPicker value={country} onChange={setCountry} /></div>
      <Status {...categories} />
      {rows.length > 0 && (
        <ShareBars rows={rows} label="Category" caption="Single-bid share in the 20 categories with the most lots" />
      )}
      {meta.data && (
        <p className="muted">
          Award notices published {meta.data.data_from} to {meta.data.data_to}. Competitive
          procedures, lots with at least one tender.
        </p>
      )}
    </>
  );
}
