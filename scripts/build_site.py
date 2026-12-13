"""Build the static FDE case-study page into site/.

Reads committed docs/demo_summary.json and docs/batch_push.json.
Standard library only so Vercel can build with no install step.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from site_lib import code, flow, page, section, stats, table, write_site  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = json.loads((ROOT / "docs/demo_summary.json").read_text())
BATCH = json.loads((ROOT / "docs/batch_push.json").read_text())
assert SUMMARY.get("synthetic") is True
assert BATCH.get("synthetic") is True

cohort = SUMMARY["cohort"]
push = SUMMARY["push"]
crm = SUMMARY["crm"]
bands = cohort["bands"]

hero = stats(
    [
        (cohort["n_students"], "synthetic students scored in the demo cohort"),
        (push["n_contacts_created"] + push["n_contacts_updated"], "CRM contacts upserted in the batch"),
        (push["n_tasks_created"], "outreach tasks opened for Medium and High bands"),
        (push["n_rejected"], "rows rejected by the data contract"),
    ]
)

arch = flow(
    nodes={
        "sis": ("SIS / LMS features", "stay upstream", 0, 0),
        "score": ("Scoring service", "risk + top driver", 1, 0),
        "contract": ("Data contract", "validate, strip PII", 2, 0),
        "crm": ("Synthetic CRM", "Contact upsert", 1, 1),
        "task": ("Task create", "Medium / High only", 2, 1),
        "receipt": ("Push receipt", "batch_id + counts", 0, 1),
        "ops": ("Advisor queue", "handoff runbook", 0, 2),
    },
    edges=[
        ("sis", "score", None),
        ("score", "contract", None),
        ("contract", "crm", "upsert"),
        ("crm", "task", "band gate"),
        ("contract", "receipt", None),
        ("task", "ops", None),
        ("receipt", "ops", None),
    ],
    cols=3,
    mobile_order=["sis", "score", "contract", "crm", "task", "receipt", "ops"],
)

band_tbl = table(
    ["Risk band", "Students in demo cohort", "Tasks created"],
    [
        ["High (≥ 0.70)", bands["High"], bands["High"]],
        ["Medium (≥ 0.40)", bands["Medium"], bands["Medium"]],
        ["Low", bands["Low"], 0],
    ],
    numeric=(1, 2),
)

stages_html = """
<div class="stages" id="stage-nav" role="tablist">
  <button type="button" class="stage on" data-stage="0" role="tab" aria-selected="true"><div class="n">01</div><div class="t">Problem</div><div class="d">Scores sit in a dashboard, not the advisor queue.</div></button>
  <button type="button" class="stage" data-stage="1" role="tab" aria-selected="false"><div class="n">02</div><div class="t">Discovery</div><div class="d">Stakeholders, contract, PII boundary, KPIs.</div></button>
  <button type="button" class="stage" data-stage="2" role="tab" aria-selected="false"><div class="n">03</div><div class="t">Integration</div><div class="d">Validate, upsert Contacts, open Tasks.</div></button>
  <button type="button" class="stage" data-stage="3" role="tab" aria-selected="false"><div class="n">04</div><div class="t">Rollout</div><div class="d">Canary, monitor, hand off the runbook.</div></button>
</div>
<div id="stage-0" class="stage-panel on card">
  <h3>Customer problem</h3>
  <p>Leadership already has a churn view. Advisors still work from static lists. The ask is to put the risk score where advising already happens: the CRM, with a task when someone crosses Medium or High.</p>
  <p>Real pattern: at Collegis Education, Drake Talley shipped student outreach and churn pipelines on CRM, Google Analytics, and SIS data (target leakage removed, 0.81 test AUC, Looker Studio for leadership). Model output fed CRM outreach. This page walks a synthetic recreation of that integration path.</p>
</div>
<div id="stage-1" class="stage-panel card">
  <h3>Discovery</h3>
  <p>Week-one note covers stakeholders, current workflow, data sources, KPIs, risks, and scope. Full write-up: <code>docs/DISCOVERY.md</code>.</p>
  <ul class="tight">
    <li>Join on <code>External_Student_ID__c</code> only; no email, phone, or name in the score payload.</li>
    <li>Keep Looker for leadership; CRM is for advisors.</li>
    <li>Measure freshness, queue coverage, and rejection rate before claiming outcome lift.</li>
  </ul>
</div>
<div id="stage-2" class="stage-panel card">
  <h3>Integration</h3>
  <p>Runnable code in this repo generates synthetic scores, validates the data contract, upserts Contacts into a local Salesforce-style store, and creates Tasks for Medium and High bands. Contract: <code>docs/DATA_CONTRACT.md</code>.</p>
</div>
<div id="stage-3" class="stage-panel card">
  <h3>Rollout and handoff</h3>
  <p>Canary one advising team, watch rejection rate and queue depth, then expand. Handoff checklist and runbook: <code>docs/HANDOFF.md</code>, <code>docs/ROLLOUT.md</code>.</p>
</div>
"""

replay_html = f"""
<p class="sub">Replay the committed synthetic batch (<code>docs/batch_push.json</code>). Records appear in the CRM table as the push runs. Not live network calls.</p>
<div class="replay-bar">
  <button type="button" class="p" id="btn-replay">Replay batch push</button>
  <button type="button" id="btn-reset">Reset</button>
  <button type="button" id="btn-step">Step one</button>
  <span class="replay-meta" id="replay-meta">Ready · batch {BATCH["batch_id"]} · {len(BATCH["records"])} records</span>
</div>
<div class="tbl" id="crm-log">
<table>
<thead><tr><th>External ID</th><th class="n">Score</th><th>Band</th><th class="n">Priority</th><th>Driver</th><th>Task</th></tr></thead>
<tbody id="crm-body"><tr><td colspan="6">Press Replay batch push to write CRM rows.</td></tr></tbody>
</table>
</div>
"""

body = ""
body += section("plain", "In plain language", "<p>A university can have a model that says which students might drop out, but advisors keep working from static lists unless those scores reach the system they use every day. This project shows the full hand-off: agree on what is needed, check each score before it is accepted, write it into a stand-in for the CRM, and open follow-up tasks for medium- and high-risk students. In the synthetic demo, 48 students were scored, 48 contact records were written, 33 follow-up tasks were opened and no rows were rejected. A model only pays off when someone acts on its output, and this is the part that makes that happen.</p>")
body += section(
    "what",
    "What this is",
    "<p>An FDE case-study demo for Drake Talley: one customer engagement from problem through "
    "discovery, CRM integration, and handoff. The runnable path generates synthetic student risk "
    "scores, pushes them into a local Salesforce-style CRM, and writes a runbook.</p>"
    "<p><strong>Real (CV):</strong> Collegis Education churn / outreach pipelines; leakage removed; "
    "0.81 test AUC; Looker Studio for leadership; scores into CRM workflows.</p>"
    "<p><strong>Synthetic (this repo):</strong> Harborview Online cohort, local CRM store, and every "
    "count on this page.</p>",
)
body += section(
    "stages",
    "Four stages",
    stages_html,
    "Click a stage to step the engagement narrative.",
    synthetic=True,
)
body += section(
    "arch",
    "Integration diagram",
    arch,
    "Scores and a single top driver cross the boundary. Identity joins happen inside the CRM.",
)
body += section(
    "results",
    "Demo batch results",
    hero
    + f"<p>Seed {cohort['seed']}, model <code>{cohort['model_version']}</code>, contract "
    f"<code>{SUMMARY['contract_version']}</code>, batch <code>{push['batch_id']}</code>. "
    f"Mean risk {cohort['mean_risk']}. CRM store held {crm['n_contacts']} contacts, "
    f"{crm['n_tasks']} tasks, {crm['n_events']} write events.</p>"
    + band_tbl,
    "All figures from python -m crm_score_push demo on synthetic data.",
    synthetic=True,
)
body += section(
    "replay",
    "Interactive CRM replay",
    replay_html,
    synthetic=True,
)
body += section(
    "artifacts",
    "FDE artifacts in the repo",
    "<ul class='tight'>"
    "<li><code>docs/DISCOVERY.md</code> — week-one discovery note</li>"
    "<li><code>docs/DATA_CONTRACT.md</code> — field map, forbidden PII, versioning rules</li>"
    "<li><code>docs/ROLLOUT.md</code> — canary stages and exit gates</li>"
    "<li><code>docs/HANDOFF.md</code> — ownership and done checklist</li>"
    "<li><code>docs/HANDOFF_RUNBOOK.md</code> — generated ops runbook from the demo batch</li>"
    "</ul>",
)
body += section(
    "run",
    "Run it",
    code(
        "git clone https://github.com/cdtalley/crm-score-push.git\n"
        "cd crm-score-push\n"
        "python -m venv .venv && source .venv/bin/activate\n"
        'pip install -e ".[dev]"\n\n'
        "python -m crm_score_push demo --clean --commit-docs\n"
        "pytest\n"
        "python3 scripts/build_site.py"
    )
    + "<p>No API keys. The CRM is a JSON-backed local stand-in that records every write.</p>",
)

records_json = json.dumps(BATCH["records"])
scripts = f"""
<script>
const RECORDS = {records_json};
let idx = 0;
let timer = null;
const body = document.getElementById('crm-body');
const meta = document.getElementById('replay-meta');

function rowHtml(r) {{
  const task = r.task_id ? 'created' : '—';
  return `<tr class="fresh"><td class="mono">${{r.external_student_id}}</td>` +
    `<td class="n">${{r.risk_score.toFixed(3)}}</td><td>${{r.risk_band}}</td>` +
    `<td class="n">${{r.outreach_priority}}</td><td class="mono">${{r.top_driver}}</td>` +
    `<td>${{task}}</td></tr>`;
}}

function setMeta() {{
  meta.textContent = `Written ${{idx}} / ${{RECORDS.length}} · batch {BATCH["batch_id"]}`;
}}

function resetReplay() {{
  if (timer) {{ clearInterval(timer); timer = null; }}
  idx = 0;
  body.innerHTML = '<tr><td colspan="6">Press Replay batch push to write CRM rows.</td></tr>';
  setMeta();
}}

function stepOne() {{
  if (idx >= RECORDS.length) {{
    if (timer) {{ clearInterval(timer); timer = null; }}
    meta.textContent = `Done · ${{RECORDS.length}} CRM rows · batch {BATCH["batch_id"]}`;
    return false;
  }}
  if (idx === 0) body.innerHTML = '';
  body.insertAdjacentHTML('beforeend', rowHtml(RECORDS[idx]));
  idx += 1;
  setMeta();
  const log = document.getElementById('crm-log');
  log.scrollTop = log.scrollHeight;
  return true;
}}

function replayAll() {{
  resetReplay();
  timer = setInterval(() => {{ if (!stepOne()) clearInterval(timer); }}, 90);
}}

document.getElementById('btn-replay').addEventListener('click', replayAll);
document.getElementById('btn-reset').addEventListener('click', resetReplay);
document.getElementById('btn-step').addEventListener('click', () => {{
  if (timer) {{ clearInterval(timer); timer = null; }}
  stepOne();
}});

document.querySelectorAll('.stage').forEach((btn) => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.stage').forEach((b) => {{
      b.classList.remove('on');
      b.setAttribute('aria-selected', 'false');
    }});
    document.querySelectorAll('.stage-panel').forEach((p) => p.classList.remove('on'));
    btn.classList.add('on');
    btn.setAttribute('aria-selected', 'true');
    document.getElementById('stage-' + btn.dataset.stage).classList.add('on');
  }});
}});
setMeta();
</script>
"""

html_text = page(
    repo="crm-score-push",
    title="crm-score-push: FDE case study, score to CRM",
    tagline="From discovery to CRM handoff: push student risk scores where advisors already work.",
    lede=(
        "A forward-deployed engineering case study modeled on Collegis Education churn and outreach "
        "work: validate a score payload, upsert a synthetic Salesforce-style CRM, open outreach "
        "tasks, and leave a runbook. Every number on this page is synthetic."
    ),
    sections=body,
    desc=(
        "FDE case-study demo by Drake Talley: synthetic student risk scores pushed into a "
        "Salesforce-style CRM, with discovery notes, data contract, rollout plan, and handoff."
    ),
    kicker="crm-score-push / FDE case study",
    scripts=scripts,
)

out = ROOT / "site"
write_site(out, html_text)
favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect width="32" height="32" rx="6" fill="#0a0f1a"/>
<rect x="1" y="1" width="30" height="30" rx="5" fill="none" stroke="#1a2236"/>
<text x="16" y="21" text-anchor="middle" font-family="ui-monospace,Menlo,monospace"
 font-size="11" font-weight="700" fill="#6d9bff">CS</text>
</svg>
"""
(out / "favicon.svg").write_text(favicon, encoding="utf-8")
print("wrote site/index.html", len(html_text), "bytes")
