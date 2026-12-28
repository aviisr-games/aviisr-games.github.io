# aviisrgames.com agent guidance

## Studio Identity & Canonical Endpoints (Hard Invariant)
- **Developer & Support Email:** `aviisr@aviisrgames.com` (never use legacy `@gmail.com` addresses in code, docs, store metadata, or scripts).
- **Canonical Domain:** `https://aviisrgames.com/` (never use legacy `.github.io` URLs).
- **Studio Website (aviisrgames.com) Canonical URLs:** Root `https://aviisrgames.com/`, Support `https://aviisrgames.com/support/`, Privacy `https://aviisrgames.com/privacy/`, Seller files `https://aviisrgames.com/app-ads.txt` & `https://aviisrgames.com/ads.txt`.
- **Git Commit Identity:** Repo-local `user.name = aviisr-games`, `user.email = aviisr@aviisrgames.com`.
- **Studio name style (owner decision 2026-11-12):** always lower case, `aviisr games`, in page copy, titles, metadata and structured data. Never a capital A. The logo is the wordmark with the two coloured letters i (see `assets/logo/README.md`). The Google Play developer name and URLs are unchanged.
- **Canonical Brand — `RayVane` (owner decision 2026-11-23):** **`RayVane`** is the official consumer brand for the `one-spark` light-beam puzzle game (formerly `Beamwise` / internal codename `One Spark`; `Beamwise` was retired due to trademark/title collision with LIVE US Reg. `4,694,291` and Northwise Games' `Beamwise`). Use **`RayVane`** in all new user-facing copy, titles, and metadata. **URL Compatibility Rule:** Keep `/beamwise/privacy.html` and `/beamwise/` live and working (titled `RayVane (formerly Beamwise)`) until App Store Connect, Google Play Console, and app binaries (`com.aviisrgames.beamwise`) are migrated to `/rayvane/` and `/rayvane/privacy.html`.
- **Canonical Brand — `PageTease` (owner decision 2026-11-23):** **`PageTease`** is the canonical consumer brand for `AVIISR Romance` (replacing retired `AMORUSH`, owner decision `2026-11-23`).
- **COPPA & Privacy Safety:** Never place third-party ads or analytics trackers on `/mila/` or privacy pages.

<!-- aviisr-agent-workflow:v1 -->
- **App updates ship in every language (owner rule 2026-12-14):** when an app gets an update, update its pages here (hub, features, what's new) in every language the site offers for that app, in the same release cycle as the store update. Store listings, What's New and screenshots are updated in every app language too (done outside this repo). Privacy wording changes still need owner approval.

## Split apps: one spec, same calculation tests, release together (owner rule 2026-12-24)
Studio rule for every app, current and future, that has separate native versions per store (Swift for the App Store,
Kotlin for Google Play), and for every session, agent and outside tool that works on it:
1. **One shared spec.** Game rules, numbers, texts, prices, event names and behaviour are written once, in one place both
   versions follow. A change goes into the spec first, then into both versions.
2. **The same calculation tests for both versions.** Both run the same reference files (inputs and expected results:
   economy, scores, rewards, save conversion). A copy per platform is not allowed to drift; a changed value fails both.
3. **A feature ships only when it is ready in both.** Ready = built, tested and checked on a real phone on each platform.
   Until then it stays off in the version that is ahead. Store-only differences (billing, sign-in, system screens) are
   listed in the spec as deliberate.
**The split itself is not covered (owner, 2026-12-24):** the first native release that replaces the Unity version goes out
per store when that version is ready. Swift does not wait for Kotlin, or the other way round. Rule 3 is for features.
A fix for a crash, lost purchase, lost progress or privacy problem that exists on one platform only may be proposed for
that store alone; the owner decides.

- **"Report a bug" button in every app (owner rule 2026-12-28):** every studio app, current and new, has a "Report a bug" button from its next version on (new apps: from the first version), in all of its languages. An expert for that app designs it first. It opens the player's own mail app to the studio address, with details the player can see and delete, and no identifiers. Children's apps: only behind the parent gate. Privacy wording changes still need owner approval.

## Agent execution standard
- The primary reasoning agent owns architecture, planning, shared contracts, ambiguous bugs,
  security/privacy, monetization, persistence, and final integration. Use a short plan only
  when the work has dependencies or meaningful risk.
- Delegate bounded boilerplate, focused unit tests, lint fixes and behavior-preserving local
  refactors to `workhorse`; use `flow-checker` for independent scenario/edge-case review.
  Spawn only when the saved work exceeds the handoff overhead. Do trivial/dependent work
  directly. Prefer one worker; at most three at once, each owning disjoint files.
- Codex workers use gpt-6-luna; Claude workers use haiku. Primary: gpt-6.1-sol / opus.
  Workers do not delegate. Escalate ambiguous requirements, shared-contract changes,
  security/payments/save migrations, or two unsuccessful attempts to the primary.
  If a configured model is unavailable, report it and use an available model explicitly;
  do not silently claim cheap routing. Runtime/user settings can override project defaults.
- Each assignment includes goal, exact write scope, relevant context paths, invariants,
  acceptance checks, and stop conditions. Use fresh worker context where supported, not
  the full chat. Worker returns changed files, checks/results, uncertainties and next step
  in at most 250 words; keep long logs in artifacts. Never edit another worker's files.
- Read `.agent/context.md` and the affected app's local AGENTS.md; then search with rg and
  read only relevant code and current decisions. Do not preload archives, assets, generated
  files, vendor SDKs, entire logs or whole repository listings. Persist important decisions
  in existing decision/handoff documents; do not duplicate them into every prompt.
- Run deterministic tools before asking a model to diagnose formatting or test failures.
  Verify changed behavior with focused tests; broaden only for shared changes or failures.
  Configuration/docs-only work runs `python3 tools/agent_workflow.py check`; this does not
  prove app compilation or gameplay. Existing release/runtime test requirements remain.
- For user flows map states, transitions, cancellation, offline/denied permissions and
  recovery. Use executable checks and metrics for behavior, screenshots for layout, and
  human review for game feel. Preserve identifiers, schemas and product constraints.
- Before finalizing, inspect the combined diff and evidence. Distinguish passed, failed,
  skipped and not-run checks. Record a concise handoff and any real usage measurements;
  never invent token savings or equate lower model price with fewer tokens.
- Future apps: run `python3 tools/agent_workflow.py scaffold PATH --kind KIND --name NAME`.
  This registers the app and creates local context with inherited rules. New independent
  repositories: use `bootstrap TARGET --kind KIND --name NAME` from this toolkit.
  GitHub accounts do not automatically propagate these files to new repositories.
<!-- /aviisr-agent-workflow:v1 -->

## Simulators live on the DevSSD (owner rule 2026-12-24)
Every iOS simulator and Android emulator, for every app, session and tool, is created and run on `/Volumes/DevSSD`, never on the
internal disk. Before starting one, check that `readlink ~/Library/Developer/CoreSimulator/Devices` points to the DevSSD. If the
DevSSD is not mounted, do not start a simulator: tell the owner. Shut it down when the check is finished.
