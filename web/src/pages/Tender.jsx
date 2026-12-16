import { useState } from "react";
import { useApi } from "../api.js";
import { Stat, Status } from "../components.jsx";
import { eur, num, pct } from "../format.js";

export function TenderSearch() {
  const [id, setId] = useState("");
  const submit = (e) => {
    e.preventDefault();
    if (id.trim()) window.location.hash = `#/tenders/${encodeURIComponent(id.trim())}`;
  };
  return (
    <>
      <h1>Tender checker</h1>
      <p>Enter the publication number of an open TED contract notice from Germany, France or Poland.</p>
      <form className="filters" onSubmit={submit}>
        <label>Publication number<input value={id} onChange={(e) => setId(e.target.value)} placeholder="807191-2026" /></label>
        <button type="submit">Check</button>
      </form>
      <p className="muted">You can also pick a tender from <a href="#/opportunities">Open tenders</a>.</p>
    </>
  );
}

export function Tender({ id }) {
  const { data, error, loading } = useApi(`/tenders/${encodeURIComponent(id)}`);
  if (!data) return (<><p><a href="#/tenders">← Tender checker</a></p><Status error={error} loading={loading} /></>);
  const lot = data.lots_detail[0];
  return (
    <>
      <p><a href="#/opportunities">← Open tenders</a></p>
      <h1>{data.buyer_name || data.publication_number}</h1>
      <p>
        {data.label} · deadline {data.first_deadline} · {num(data.n_lots)} lot(s) ·{" "}
        <a href={data.url} target="_blank" rel="noreferrer">official notice {data.publication_number}</a>
      </p>
      <div className="stats">
        <Stat
          label="Estimated chance of a single bid"
          value={pct(data.probability)}
          meter={data.probability}
          note={data.lots_estimated > 1 ? `average of ${num(data.lots_estimated)} lots, ${pct(data.probability_min)} to ${pct(data.probability_max)}` : "for its one lot"}
        />
        <Stat
          label="Similar past lots with one bid"
          value={pct(data.single_share)}
          meter={data.single_share}
          note={data.single_share === null ? "not enough similar lots" : `of ${num(data.lots)} lots; median ${num(data.median_tenders)} tenders`}
        />
        <Stat label="Typical past value" value={eur(data.median_value_eur)} note={data.value_n ? `median of ${num(data.value_n)} lots with a value` : "no values published"} />
      </div>
      <h2>Main factors{data.lots_estimated > 1 ? ` (lot ${lot.lot_id}, highest estimate)` : ""}</h2>
      <div className="scroll">
        <table>
          <thead><tr><th>Factor</th><th>This tender</th><th>Effect on the estimate</th></tr></thead>
          <tbody>
            {lot.drivers.map((d) => (
              <tr key={d.factor}>
                <td>{d.factor}</td>
                <td>{d.value}</td>
                <td>{d.effect === "raises" ? "▲ raises" : "▼ lowers"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted">{data.about_the_estimate}</p>
    </>
  );
}
