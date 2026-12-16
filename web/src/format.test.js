import assert from "node:assert/strict";
import { test } from "node:test";
import { eur, num, parseHash, pct, toQuery } from "./format.js";

test("missing values show as a dash, zero does not", () => {
  assert.equal(pct(null), "–");
  assert.equal(pct(0), "0%");
  assert.equal(num(undefined), "–");
  assert.equal(eur(1234.4), "EUR 1,234");
});

test("hash routes carry path parts and a query", () => {
  assert.deepEqual(parseHash("#/buyers/abc?country=DEU"), {
    parts: ["buyers", "abc"],
    query: { country: "DEU" },
  });
  assert.deepEqual(parseHash(""), { parts: [], query: {} });
});

test("empty filters are left out of the query", () => {
  assert.equal(toQuery({ country: "POL", cpv2: "", region: undefined }), "country=POL");
});
