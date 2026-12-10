#!/usr/bin/env python3
"""
Isthmos — roadmap schedule for 2027.

Spreads the roadmap tasks defined in isthmos-roadmap-setup.py over 2027 and
writes the result to GitHub:
  * project date fields "Start date" and "Target date" on every item
    (epics span their tasks)
  * milestone due dates in every repository

Planning assumptions (change them here and re-run):
  * human capacity: about 5 hours per week for review, RFC acceptance and
    decisions, with agents (Claude, Codex) doing the implementation
  * at most LANES tasks in flight at the same time
  * each milestone has a fixed window; task durations scale with Size so
    that the milestone's tasks fit in its window
  * durations are business days (Size weight x a per-milestone factor);
    a task starts the business day after every task that blocks it ends
  * tasks in FIRST (what blocks the compiler work, and the critical path to
    the type system chapter) take the lanes before the rest, always after
    their blockers
  * SCHEDULE_IN lets an epic's tasks run in an earlier window while keeping
    their milestone

Usage
  python3 isthmos-roadmap-schedule.py            # print the plan only
  python3 isthmos-roadmap-schedule.py --apply    # write it to GitHub

Safe to re-run: every value is set, never appended.
"""

import datetime as dt
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("roadmap", HERE / "isthmos-roadmap-setup.py")
roadmap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(roadmap)

ORG, REPOS, ITEMS, gh, gh_json = (roadmap.ORG, roadmap.REPOS, roadmap.ITEMS,
                                  roadmap.gh, roadmap.gh_json)

DAY = dt.date.fromisoformat
LANES = 2
SIZE_WEIGHT = {"XS": 0.5, "S": 1, "M": 3, "L": 6}

# Milestone windows: (first Monday, last Friday). Work is proportional to the
# summed task weight; the last weeks of December are buffer.
WINDOWS = {
    "Foundations": (DAY("2027-01-04"), DAY("2027-03-05")),
    "v0.1.0-alpha": (DAY("2027-03-08"), DAY("2027-07-30")),
    "v0.2.0-alpha": (DAY("2027-08-02"), DAY("2027-09-24")),
    "v0.3.0-alpha": (DAY("2027-09-27"), DAY("2027-12-10")),
}

# Scheduled first inside their window, in this order (decision of 2026-12-09):
# the RFC chain and the Rust RFC, then agent roles, protocol check, hooks,
# distribution, test protection and role files, which block the compiler; the
# health-primitives RFC gates chapter 02. Everything else follows in ITEMS order.
FIRST = [
    "F-AGENTS", "S-OUTLINE", "S-MVP", "R-PROCESS", "R-BACKFILL", "S-TYPES", "R-RUNTIME",
    "A-ROLES", "A-PROTOCHECK", "A-PUSHGUARD", "A-DISTRIB", "A-QAGUARD", "A-ROLEDOCS",
    "A-ADVISORS", "R-HEALTHPRIM",
]

# Epic -> window its tasks are scheduled in (their milestone does not change).
# The health specification (isthmos/spec#29) must be finished before the FHIR
# implementation (isthmos/isthmos#57) starts.
SCHEDULE_IN = {"E-SPEC03": "v0.2.0-alpha"}

DATE_FIELDS = ["Start date", "Target date"]

# ---------------------------------------------------------------- planning

def next_business_day(day):
    day += dt.timedelta(days=1)
    while day.weekday() >= 5:
        day += dt.timedelta(days=1)
    return day


def add_business_days(start, days):
    """Last business day of a task that starts on `start` and lasts `days` business days."""
    end = start
    for _ in range(days - 1):
        end = next_business_day(end)
    return end


def simulate(tasks, index, window_start, days_per_unit):
    """List-schedule tasks on LANES lanes; durations in business days."""
    lanes = [window_start] * LANES
    for task in tasks:                                   # ITEMS order is topological
        ready = window_start
        for key in task["blocked_by"]:
            blocker = index[key]
            if blocker["kind"] != "epic" and blocker.get("end"):
                ready = max(ready, next_business_day(blocker["end"]))
        lane = min(range(LANES), key=lambda n: max(lanes[n], ready))
        start = max(lanes[lane], ready)
        days = max(2, round(SIZE_WEIGHT[task["size"]] * days_per_unit))
        task["start"], task["end"] = start, add_business_days(start, days)
        lanes[lane] = next_business_day(task["end"])


def window_of(item):
    return SCHEDULE_IN.get(item.get("parent"), item["milestone"])


def priority_order(items):
    """Topological order that prefers FIRST (in its order), then the order of ITEMS."""
    index = {item["key"]: item for item in items}
    rank = {item["key"]: (0, FIRST.index(item["key"])) if item["key"] in FIRST else (1, n)
            for n, item in enumerate(items)}
    left, done, order = list(items), set(), []
    while left:
        ready = [item for item in left
                 if all(key in done or index[key]["kind"] == "epic" for key in item["blocked_by"])]
        if not ready:
            sys.exit("dependency cycle among: " + ", ".join(item["key"] for item in left))
        chosen = min(ready, key=lambda item: rank[item["key"]])
        order.append(chosen)
        done.add(chosen["key"])
        left.remove(chosen)
    return order


def schedule():
    index = {item["key"]: item for item in ITEMS}
    tasks = [item for item in priority_order(ITEMS) if item["kind"] != "epic"]
    for milestone, (first, last) in WINDOWS.items():
        group = [task for task in tasks if window_of(task) == milestone]
        best = None
        for tenth in range(5, 101):                      # 0.5 to 10 business days per unit
            simulate(group, index, first, tenth / 10)
            if max(task["end"] for task in group) <= last:
                best = tenth / 10
        if best is None:
            sys.exit(f"{milestone}: tasks do not fit in the window")
        simulate(group, index, first, best)
        print(f"{milestone}: {best} business days per size unit")
    for item in ITEMS:
        if item["kind"] == "epic":
            children = [task for task in tasks if task.get("parent") == item["key"]]
            item["start"] = min(task["start"] for task in children)
            item["end"] = max(task["end"] for task in children)


def print_plan():
    for milestone, (first, last) in WINDOWS.items():
        group = [item for item in ITEMS if item["kind"] != "epic" and window_of(item) == milestone]
        finish = max(item["end"] for item in group)
        print(f"\n{milestone}: window {first} → {last}, last task ends {finish}")
        for item in sorted(group, key=lambda entry: (entry["start"], entry["key"])):
            note = "" if item["milestone"] == milestone else f"  [milestone {item['milestone']}]"
            print(f"  {item['start']} → {item['end']}  {item['size']:>2}  {item['key']:<14} {item['title']}{note}")

# ------------------------------------------------------------------ apply

def apply():
    print("==> Milestone due dates")
    for repo in REPOS:
        milestones = gh_json("api", f"repos/{ORG}/{repo}/milestones?state=all&per_page=100")
        for milestone in milestones:
            window = WINDOWS.get(milestone["title"])
            if window:
                gh("api", "-X", "PATCH", f"repos/{ORG}/{repo}/milestones/{milestone['number']}",
                   "-f", f"due_on={window[1].isoformat()}T23:59:59Z", "--silent")
        print(f"    {repo} ok")

    print("==> Project date fields")
    projects = gh_json("project", "list", "--owner", ORG, "--format", "json")["projects"]
    project = next(p for p in projects if p["title"] == roadmap.PROJECT)
    number, project_id = str(project["number"]), project["id"]
    fields = gh_json("project", "field-list", number, "--owner", ORG, "--format", "json",
                     "--limit", "100")["fields"]
    names = {field["name"] for field in fields}
    for name in DATE_FIELDS:
        if name not in names:
            gh("project", "field-create", number, "--owner", ORG, "--name", name, "--data-type", "DATE")
    fields = gh_json("project", "field-list", number, "--owner", ORG, "--format", "json",
                     "--limit", "100")["fields"]
    field_id = {field["name"]: field["id"] for field in fields}

    print("==> Item dates")
    listing = gh_json("project", "item-list", number, "--owner", ORG, "--format", "json",
                      "--limit", "500")["items"]
    item_id = {}
    for entry in listing:
        content = entry.get("content") or {}
        repo = (content.get("repository") or "").split("/")[-1]
        item_id[(repo, content.get("number"))] = entry["id"]

    existing = roadmap.existing_issues()
    missing = 0
    for item in ITEMS:
        repo_number = existing.get(item["key"])
        project_item = item_id.get(repo_number) if repo_number else None
        if not project_item:
            roadmap.warn(f"{item['key']} not found in the project; skipped")
            missing += 1
            continue
        for name, value in (("Start date", item["start"]), ("Target date", item["end"])):
            gh("project", "item-edit", "--id", project_item, "--project-id", project_id,
               "--field-id", field_id[name], "--date", value.isoformat())
    print(f"    ok ({len(ITEMS) - missing} items dated, {missing} skipped)")


if __name__ == "__main__":
    schedule()
    print_plan()
    if "--apply" in sys.argv:
        apply()
