import { useState } from "react";
import { COUNTRIES, num, pct } from "./format.js";

export function Status({ error, loading }) {
  if (error) return <p className="error" role="alert">{error}</p>;
  if (loading) return <p className="muted">Loading…</p>;
  return null;
}

export function CountryPicker({ value, onChange }) {
  return (
    <label>
      Country
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {Object.entries(COUNTRIES).map(([code, name]) => (
          <option key={code} value={code}>{name}</option>
        ))}
      </select>
    </label>
  );
}

export function Stat({ label, value, note, meter }) {
  return (
    <div className="stat">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {meter != null && <span className="meter"><span style={{ width: pct(meter, 1) }} /></span>}
      {note && <div className="muted">{note}</div>}
    </div>
  );
}

// One-series horizontal bars for shares (0 to 1), with a table view of the same rows.
export function ShareBars({ rows, label, caption }) {
  const [asTable, setAsTable] = useState(false);
  return (
    <figure>
      <figcaption>
        <span>{caption}</span>
        <button type="button" onClick={() => setAsTable(!asTable)}>
          {asTable ? "Show chart" : "Show table"}
        </button>
      </figcaption>
      {asTable ? (
        <div className="scroll">
          <table>
            <thead>
              <tr><th>{label}</th><th className="right">Share</th><th className="right">95% interval</th><th className="right">Lots</th></tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.key}>
                  <td>{r.name}</td>
                  <td className="right">{pct(r.rate, 1)}</td>
                  <td className="right">{pct(r.lo, 1)} – {pct(r.hi, 1)}</td>
                  <td className="right">{num(r.n)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <ul className="bars">
          {rows.map((r) => (
            <li key={r.key} title={`${r.name}: ${pct(r.rate, 1)} of ${num(r.n)} lots (95% interval ${pct(r.lo, 1)} – ${pct(r.hi, 1)})`}>
              <span className="bar-name">{r.name}</span>
              <span className="track"><span className="bar" style={{ width: pct(r.rate, 2) }} /></span>
              <span className="bar-value">{pct(r.rate)}</span>
            </li>
          ))}
        </ul>
      )}
    </figure>
  );
}
