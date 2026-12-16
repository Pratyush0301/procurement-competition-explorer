export const COUNTRIES = { DEU: "Germany", FRA: "France", POL: "Poland" };

export const pct = (x, digits = 0) =>
  x === null || x === undefined ? "–" : `${(100 * x).toFixed(digits)}%`;

export const num = (x) =>
  x === null || x === undefined ? "–" : Math.round(x).toLocaleString("en-GB");

export const eur = (x) => (x === null || x === undefined ? "–" : `EUR ${num(x)}`);

// "#/buyers/abc?country=DEU" -> { parts: ["buyers", "abc"], query: { country: "DEU" } }
export function parseHash(hash) {
  const [path, search = ""] = hash.replace(/^#\/?/, "").split("?");
  return {
    parts: path.split("/").filter(Boolean).map(decodeURIComponent),
    query: Object.fromEntries(new URLSearchParams(search)),
  };
}

export function toQuery(params) {
  const kept = Object.entries(params).filter(([, v]) => v !== "" && v !== undefined && v !== null);
  return new URLSearchParams(kept).toString();
}
