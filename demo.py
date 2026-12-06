"""Walks through the main paths of ClearMatter AI. Run: python demo.py"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(ROOT, "state_demo")
shutil.rmtree(STATE, ignore_errors=True)


def run(user, *args):
    cmd = ["--user", user, "--state", STATE] + list(args)
    print("\n$ python -m clearmatter --user %s %s" % (user, " ".join(args)))
    out = subprocess.run([sys.executable, "-m", "clearmatter"] + cmd, cwd=ROOT,
                         capture_output=True, text=True).stdout
    print(out.rstrip())
    return out


def fact_id(out, text):
    return next(line.split()[0] for line in out.splitlines() if text in line)


print("== 1. Intake: process a folder of documents (including bad files) ==")
run("ivy", "process", "data/documents")
run("ivy", "exceptions")
print("\n== 2. Review queue: urgent items first; unclear document waits for a person ==")
queue = run("pat", "queue")
run("pat", "unassigned")
print("\n== 3. Source viewer, then approve the incident date ==")
date_id = fact_id(queue, "incident_date = 2026-03-14  (D-001")
run("pat", "show", date_id)
run("pat", "validate", date_id)
print("\n== 4. Access control ==")
run("ivy", "queue")
run("sam", "validate", fact_id(queue, "incident_location = Pine Ave"))
print("\n== 5. A later document contradicts an approved fact ==")
run("ivy", "process", "data/documents_later")
conflict = fact_id(run("pat", "queue"), "conflicting")
run("pat", "show", conflict)
run("pat", "validate", conflict)
print("\n== 6. Escalation: only the attorney resolves it ==")
run("pat", "escalate", conflict)
run("pat", "reject", conflict)
run("alex", "reject", conflict)
print("\n== 7. Confirm the unclear document's matter ==")
run("pat", "assign", "D-008", "M-002")
print("\n== 8. Correct a fact, approve others, print the chronology ==")
bill = fact_id(queue, "amount = $4,280.00")
run("pat", "correct", bill, "$4,820.00")
run("pat", "history", bill)
for text in ("treatment = ER visit", "deadline = Send signed", "treatment = Follow-up"):
    run("pat", "validate", fact_id(queue, text))
run("pat", "report", "M-001")
print("\n== 9. Gap list and follow-up drafts (M-002 has only some documents approved) ==")
run("pat", "validate", fact_id(queue, "incident_date = 2026-05-02  (D-005"))
run("pat", "report", "M-002")
run("pat", "approve-draft", "DR-001")
print("\nAudit log: %d entries in %s" % (sum(1 for _ in open(os.path.join(STATE, "audit.log"))),
                                        os.path.join("state_demo", "audit.log")))
