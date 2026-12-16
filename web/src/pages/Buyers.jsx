import { useState } from "react";
import { useApi } from "../api.js";
import { CountryPicker, Stat, Status } from "../components.jsx";
import { COUNTRIES, num, pct } from "../format.js";

export function Buyers({ query }) {
  const [country, setCountry] = useState(query.country || "DEU");
  const [q, setQ] = useState("");
  const result = useApi("/buyers", { country, q, limit: 30 });
  return (
    <>
      <h1>Buyers</h1>
      <p className="muted">
        Only buyers with enough published lots in at least one category are listed. An organisation
        that publishes under several identifiers appears more than once.
      </p>
      <div className="filters">
        <CountryPicker value={country} onChange={setCountry} />
        <label>Name<input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="e.g. Universität" /></label>
      </div>
      <Status {...result} />
      {result.data && (
        <>
          <p className="muted">{num(result.data.total)} buyers, largest first</p>
          <div className="scroll">
            <table>
              <thead><tr><th>Buyer</th><th className="right">Lots</th><th className="right">Single-bid share</th></tr></thead>
              <tbody>
                {result.data.items.map((b) => (
                  <tr key={b.buyer_hash}>
                    <td><a href={`#/buyers/${b.buyer_hash}`}>{b.buyer_name}</a></td>
                    <td className="right">{num(b.n)}</td>
                    <td className="right">{b.n ? pct(b.k / b.n) : "–"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}

const VERDICT = { "above peers": "Above peers", "below peers": "Below peers", "in line": "In line", "not enough data": "Not enough data" };

export function Buyer({ id }) {
  const { data, error, loading } = useApi(`/buyers/${id}`);
  if (!data) return <Status error={error} loading={loading} />;
  return (
    <>
      <p><a href={`#/buyers?country=${data.country}`}>← Buyers in {COUNTRIES[data.country]}</a></p>
      <h1>{data.buyer_name}</h1>
      <div className="stats">
        <Stat label="Lots with a bid count" value={num(data.n)} />
        <Stat label="Single-bid share" value={data.n ? pct(data.k / data.n) : "–"} />
      </div>
      <h2>By category</h2>
      <p className="muted">
        “Peers” are other buyers of the same country and category. Being above them shows a
        difference, not its reason. Below 30 lots no share is given.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr><th>Category</th><th className="right">Single-bid</th><th className="right">Peers</th><th>Comparison</th><th className="right">Top supplier</th><th>Single-bid notices</th></tr>
          </thead>
          <tbody>
            {data.by_category.map((c) => (
              <tr key={c.cpv2}>
                <td>{c.label}</td>
                <td className="right">{c.reportable ? `${pct(c.rate)} (${num(c.k)}/${num(c.n)})` : "–"}</td>
                <td className="right">{c.reportable ? pct(c.peer_rate) : "–"}</td>
                <td>
                  <span className={`pill ${!c.reportable ? "none" : c.vs_peers === "above peers" ? "above" : ""}`}>
                    {c.reportable ? VERDICT[c.vs_peers] : "Not enough data"}
                  </span>
                </td>
                <td className="right">{c.reportable_c ? pct(c.top_share) : "–"}</td>
                <td>
                  {c.examples.map((url, i) => (
                    <a key={url} href={url} target="_blank" rel="noreferrer" className="ref">{i + 1}</a>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
