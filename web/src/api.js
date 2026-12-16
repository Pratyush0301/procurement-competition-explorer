import { useEffect, useState } from "react";
import { toQuery } from "./format.js";

const BASE = import.meta.env.VITE_API_URL || "/api";

// Returns { data, error, loading } for one GET request; reloads when the address changes.
export function useApi(path, params) {
  const query = params ? toQuery(params) : "";
  const url = path ? `${BASE}${path}${query ? `?${query}` : ""}` : null;
  const [state, setState] = useState({ url: null });
  useEffect(() => {
    if (!url) return undefined;
    const controller = new AbortController();
    fetch(url, { signal: controller.signal })
      .then(async (r) => {
        const body = await r.json().catch(() => ({}));
        if (!r.ok) throw new Error(typeof body.detail === "string" ? body.detail : `Error ${r.status}`);
        setState({ url, data: body });
      })
      .catch((e) => {
        if (e.name !== "AbortError") setState({ url, error: e.message });
      });
    return () => controller.abort();
  }, [url]);
  const current = state.url === url;
  return { data: current ? state.data : null, error: current ? state.error : null, loading: !current };
}
