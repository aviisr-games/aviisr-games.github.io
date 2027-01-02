# Public website context
Static HTML/CSS site at repository root; index.html and style.css are entry points.
Product landing, privacy and support pages inherit these rules. There is no package or
build step; do not invent npm commands. Tests are Python unittest (commands below). Preview with python3 -m http.server 8000
and inspect changed pages at desktop/mobile sizes and Hebrew RTL where relevant.
Check relative links and assets for changed pages. Privacy statements must agree with
the corresponding app and SDK behavior; primary reviews those changes.
This repository is public. Never copy private app context, account details or internal
handoffs here. The agent toolkit is generic and may bootstrap other repositories.
Canonical studio identity: email aviisr@aviisrgames.com and domain https://aviisrgames.com/ (Root `https://aviisrgames.com/`, Support `https://aviisrgames.com/support/`, Privacy `https://aviisrgames.com/privacy/`, Seller files `https://aviisrgames.com/app-ads.txt` & `https://aviisrgames.com/ads.txt`); never use legacy @gmail.com or .github.io endpoints.
Past handoffs are history in `.agent/HANDOFF.md`. To verify, run `python3 -m unittest discover -s tools -p "test_*.py" -v` plus `python3 tools/agent_workflow.py check`.

## Standing site rules (tests enforce most of them)
- Publishing: GitHub Actions deploys only what `tools/pages_manifest.py` lists as PUBLISHED. Add every new top-level folder to PUBLISHED or INTERNAL.
- Allowlist: studio pages, homepage and sitemap list only the allowlisted titles (`tools/test_allowlist.py`).
- `/mila/**`: no counter, ads, cross-promotion or third-party requests, and no script from outside `/mila/`.
- `/pagetease/` is an 18+ age-gated section (indexed in the sitemap per OD-06), kept away from Mila, Mispar, game cards, ads, and visit counters.
- No casino wording on served pages. Ad network domains are allowed only on the AdSense pages; turning ads on needs the owner.
- App Store badges only for apps that are public. Store names match the store listings (`tools/check_store_listings.py`).
- No social profile links without the exact URL from the owner.
- Generators, rerun after editing sources: `tools/build_sitemap.py`, `tools/build_site.py`, `tools/generate_mila_pack.py`; daily puzzles: `tools/pack_generator/README.md`.
