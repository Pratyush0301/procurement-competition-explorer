import { useState } from "react";
import { useApi } from "../api.js";
import { CountryPicker, Status } from "../components.jsx";
import { num, pct } from "../format.js";

const PAGE = 25;

export default function Opportunities() {
  const [filters, setFilters] = useState({ country: "DEU", cpv2: "", region: "", sort: "probability" });
  const [offset, setOffset] = useState(0);
  const set = (key) => (value) => {
    setFilters({ ...filters, [key]: value });
    setOffset(0);
  };
  const meta = useApi("/meta");
  const result = useApi("/opportunities", { ...filters, limit: PAGE, offset });
  const total = result.data?.total ?? 0;
  return (
    <>
      <h1>Open tenders</h1>
      <p>
        Tenders still open when the data was built{meta.data ? ` (${meta.data.open_as_of})` : ""}.
        The estimate is the chance that a lot receives only one tender: higher means less
        competition is expected. Check deadlines and conditions in the official notice.
      </p>
      <div className="filters">
        <CountryPicker value={filters.country} onChange={set("country")} />
        <label>Category
          <select value={filters.cpv2} onChange={(e) => set("cpv2")(e.target.value)}>
            <option value="">All categories</option>
            {Object.entries(meta.data?.categories || {}).sort((a, b) => a[1].localeCompare(b[1])).map(([code, name]) => (
              <option key={code} value={code}>{name}</option>
            ))}
          </select>
        </label>
        <label>Region code<input value={filters.region} onChange={(e) => set("region")(e.target.value)} placeholder="e.g. DE3, PL9, FR1" /></label>
        <label>Order by
          <select value={filters.sort} onChange={(e) => set("sort")(e.target.value)}>
            <option value="probability">Least expected competition</option>
            <option value="past">Past single-bid share</option>
            <option value="deadline">Deadline</option>
          </select>
        </label>
      </div>
      <Status {...result} />
      {result.data && (
        <>
          <p className="muted">{num(total)} tenders</p>
          <div className="scroll">
            <table>
              <thead>
                <tr><th>Buyer</th><th>Category</th><th>Deadline</th><th className="right">Lots</th><th className="right">Estimate</th><th className="right">Similar past lots</th></tr>
              </thead>
              <tbody>
                {result.data.items.map((t) => (
                  <tr key={t.publication_number}>
                    <td><a href={`#/tenders/${t.publication_number}`}>{t.buyer_name || t.publication_number}</a></td>
                    <td>{t.label}</td>
                    <td className="nowrap">{t.first_deadline}</td>
                    <td className="right">{num(t.n_lots)}</td>
                    <td className="right"><span className="pill">{pct(t.probability)}</span></td>
                    <td className="right">{t.single_share === null ? "–" : `${pct(t.single_share)} of ${num(t.lots)}`}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="pager">
            <button type="button" disabled={offset === 0} onClick={() => setOffset(offset - PAGE)}>Previous</button>
            <span className="muted">{total ? `${offset + 1}–${Math.min(offset + PAGE, total)}` : "0"}</span>
            <button type="button" disabled={offset + PAGE >= total} onClick={() => setOffset(offset + PAGE)}>Next</button>
          </div>
        </>
      )}
    </>
  );
}
