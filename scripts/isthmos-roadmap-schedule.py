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
  * human review capacity: at most REVIEWS_PER_WEEK agent pull requests are
    reviewed per week; a task ends on the day its review fits
  * DECISION_MARGIN gives the human business days to decide on the RFCs that
    block the critical path; the drafting lane is freed when the draft is
    done, but dependents wait for the decision

Usage
  python3 isthmos-roadmap-schedule.py            # print the plan only
  python3 isthmos-roadmap-schedule.py --apply    # write it to GitHub
  python3 isthmos-roadmap-schedule.py --reviews 3 --margin 5   # try other values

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
# the RFC chain and the Rust RFCs, then agent roles, protocol check, hooks,
# distribution, test protection and the role files the compiler needs first;
# the health-primitives RFC gates chapter 02. Everything else follows in ITEMS order.
FIRST = [
    "F-AGENTS", "S-OUTLINE", "S-MVP", "R-PROCESS", "R-BACKFILL", "S-TYPES",
    "R-COMPLANG", "R-RUSTV01",
    "A-ROLES", "A-PROTOCHECK", "A-PUSHGUARD", "A-DISTRIB", "A-QAGUARD",
    "A-ROLE-ORCH", "A-ROLE-GRAMMAR", "A-ADVISORS", "R-HEALTHPRIM",
]

# Epic -> window its tasks are scheduled in (their milestone does not change).
# The health specification (isthmos/spec#29) must be finished before the FHIR
# implementation (isthmos/isthmos#57) starts.
SCHEDULE_IN = {"E-SPEC03": "v0.2.0-alpha"}

# Agent pull requests the human can review per week (about 5 hours a week).
# None means unlimited. Override with --reviews N (0 = unlimited).
REVIEWS_PER_WEEK = 3

# Business days for the human decision after an RFC draft is ready, for RFCs on
# the critical path. Override every value with --margin N.
DECISION_MARGIN = {"R-PROCESS": 5, "R-COMPLANG": 5, "R-RUSTV01": 5, "R-HEALTHPRIM": 5,
                   "R-RUSTV02": 5}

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


def review_day(day, reviews):
    """First business day from `day` whose week still has review capacity."""
    if REVIEWS_PER_WEEK is None:
        return day
    while reviews.get(day.isocalendar()[:2], 0) >= REVIEWS_PER_WEEK:
        day += dt.timedelta(days=7 - day.weekday())        # next Monday
    week = day.isocalendar()[:2]
    reviews[week] = reviews.get(week, 0) + 1
    return day


def simulate(tasks, index, window_start, days_per_unit):
    """List-schedule tasks on LANES lanes; durations in business days.

    A task's end is when it is done for the human: its review fits in a week
    with capacity (agent tasks) and, for critical RFCs, the decision margin
    has passed. Its lane is free again as soon as the work itself is done.
    """
    lanes = [window_start] * LANES
    reviews = {}
    for task in tasks:                                   # tasks come in topological order
        ready = window_start
        for key in task["blocked_by"]:
            blocker = index[key]
            if blocker["kind"] != "epic" and blocker.get("end"):
                ready = max(ready, next_business_day(blocker["end"]))
        lane = min(range(LANES), key=lambda n: max(lanes[n], ready))
        start = max(lanes[lane], ready)
        days = max(2, round(SIZE_WEIGHT[task["size"]] * days_per_unit))
        work_end = add_business_days(start, days)
        end = review_day(work_end, reviews) if task["executor"] == "Agent" else work_end
        margin = DECISION_MARGIN.get(task["key"], 0)
        if margin:
            end = add_business_days(next_business_day(end), margin)
        task["start"], task["end"] = start, end
        lanes[lane] = next_business_day(work_end)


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


def option(name):
    if name in sys.argv:
        position = sys.argv.index(name)
        if position + 1 >= len(sys.argv):
            sys.exit(f"{name} needs a number")
        return int(sys.argv[position + 1])
    return None


if __name__ == "__main__":
    if option("--reviews") is not None:
        REVIEWS_PER_WEEK = option("--reviews") or None
    if option("--margin") is not None:
        DECISION_MARGIN = {key: option("--margin") for key in DECISION_MARGIN}
    schedule()
    print_plan()
    if "--apply" in sys.argv:
        apply()
