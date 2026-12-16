import { useApi } from "../api.js";
import { Status } from "../components.jsx";
import { num, pct } from "../format.js";

export default function About() {
  const meta = useApi("/meta");
  if (!meta.data) return <Status {...meta} />;
  const { model } = meta.data;
  return (
    <div className="card">
      <h1>Method and limits</h1>
      <h2>Data</h2>
      <p>{meta.data.source} Award and contract notices of Germany, France and Poland, {meta.data.data_from} to {meta.data.data_to}. Only notices in the official journal are authentic.</p>
      <h2>Model test</h2>
      <p>
        The estimate was tested once on {num(model.test.n)} lots awarded {model.test_period[0]} to {model.test_period[1]},
        which it had not seen. Log loss {model.test.log_loss.toFixed(3)} against {model.baseline_log_loss.toFixed(3)} for
        the buyer’s past rate (lower is better); PR-AUC {model.test.pr_auc.toFixed(3)}, where random guessing
        would give {pct(model.test.positive_rate)}. The gain over simple rates is real but modest.
      </p>
      <h2>Limits</h2>
      <ul>
        <li>Estimates above about 70% were too high on the test months, by about 4 to 7 points.</li>
        <li>France is predicted less well than Germany or Poland.</li>
        <li>Bid counts are sometimes only the electronic submissions.</li>
        <li>Lots without a usable bid count or a linked contract notice are not modelled.</li>
        <li>The data does not refresh by itself.</li>
      </ul>
    </div>
  );
}
