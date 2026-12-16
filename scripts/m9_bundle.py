"""Milestone 9: assemble deploy/bundle/, everything the hosted service needs and nothing else.

Run `npm run build` in web/ and scripts/m7_build_store.py first.
"""

import shutil

from tedrisk.config import ROOT, load_config, resolve

out = ROOT / "deploy" / "bundle"
web, store = ROOT / "web" / "dist", resolve(load_config()["serving"]["dir"])
for needed in (web / "index.html", store / "meta.json"):
    if not needed.exists():
        raise SystemExit(f"missing {needed}: build the website and the serving store first")

# Keep a .git folder, so the bundle can be its own repository that is pushed again after a refresh.
out.mkdir(parents=True, exist_ok=True)
for item in out.iterdir():
    if item.name != ".git":
        shutil.rmtree(item) if item.is_dir() else item.unlink()

for name in ["Dockerfile", "render.yaml", "requirements.txt"]:
    shutil.copy(ROOT / "deploy" / name, out / name)
shutil.copy(ROOT / "deploy" / "BUNDLE_README.md", out / "README.md")
(out / "src" / "tedrisk").mkdir(parents=True)
for name in ["__init__.py", "api.py", "cpv.py", "site.py"]:
    shutil.copy(ROOT / "src" / "tedrisk" / name, out / "src" / "tedrisk" / name)
shutil.copytree(web, out / "web" / "dist")
shutil.copytree(store, out / "data" / "serving")
size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file() and ".git" not in p.parts)
print(f"bundle ready: {out} ({size / 1e6:.1f} MB)")
