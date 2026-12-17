#!/usr/bin/env python3
"""Deterministic CLI for `pipelines/dep_maintenance.dot`.

Pure Python 3 stdlib (zero extra dependencies) designed to run inside a Resolve
worker container where `git`, `gh`, `uv` / `npm`, and any approved package-feed
environment configuration are already mounted.

Every subcommand writes structured state to `--state` and prints ONE final
routing token on the last line of stdout for fail-closed DOT routing
(`outcome=success && context.tool.last_line=<token>`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HANDLED_LABELS = {"ready-to-merge", "resolve:handled", "selfcare:handled", "do-not-merge", "dep-blocked"}
PRIVATE_FEED_PATTERNS = (
    re.compile(r"pkgs\.dev\.azure\.com", re.I),
    re.compile(r"artifacts\.dev\.azure\.com", re.I),
    re.compile(r"visualstudio\.com/.+/_packaging", re.I),
)


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout, check=False)


def load_json(path: Path) -> dict[str, Any]:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def emit(token: str) -> int:
    sys.stdout.write(f"{token}\n")
    sys.stdout.flush()
    return 0


def parse_semver_major(ver: str) -> int | None:
    m = re.match(r"^v?(\d+)", ver.strip())
    return int(m.group(1)) if m else None


def is_major_bump(old_ver: str, new_ver: str) -> bool:
    m1, m2 = parse_semver_major(old_ver), parse_semver_major(new_ver)
    return m1 is not None and m2 is not None and m2 > m1


def pypi_release_time(package: str, version: str) -> datetime | None:
    url = f"https://pypi.org/pypi/{package}/{version}/json"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        times = []
        for f in data.get("urls") or []:
            ts = f.get("upload_time_iso_8601")
            if ts:
                times.append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
        return min(times) if times else None
    except Exception:
        return None


def npm_release_time(package: str, version: str) -> datetime | None:
    url = f"https://registry.npmjs.org/{package}"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        ts = (data.get("time") or {}).get(version)
        return datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None
    except Exception:
        return None


def check_lockfile_portability(repo_dir: Path) -> list[str]:
    """Fail loudly if any tracked manifest or lockfile contains private feed URLs."""
    violations: list[str] = []
    for name in ("uv.lock", "pyproject.toml", "package-lock.json", "package.json", "pnpm-lock.yaml"):
        for path in repo_dir.rglob(name):
            if ".git" in path.parts or "node_modules" in path.parts or ".venv" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for pat in PRIVATE_FEED_PATTERNS:
                if pat.search(text):
                    violations.append(f"{path.relative_to(repo_dir)}: matched private feed pattern {pat.pattern}")
    return violations


def sanitize_npm_lock_urls(repo_dir: Path) -> bool:
    """Rewrite Azure Artifacts npm feed URLs back to canonical registry.npmjs.org when present."""
    changed = False
    for path in repo_dir.rglob("package-lock.json"):
        if "node_modules" in path.parts or ".git" in path.parts:
            continue
        raw = path.read_text(encoding="utf-8")
        updated = re.sub(
            r"https://pkgs\.dev\.azure\.com/[^\"'\s]+/npm/registry/",
            "https://registry.npmjs.org/",
            raw,
        )
        if updated != raw:
            path.write_text(updated, encoding="utf-8")
            changed = True
    return changed


def open_dependency_prs(repo_slug: str) -> list[dict[str, Any]]:
    res = run([
        "gh", "pr", "list", "-R", repo_slug, "--state", "open", "--limit", "50",
        "--json", "number,title,headRefName,headRefOid,isDraft,labels,author,mergeStateStatus,reviewDecision,url,files",
    ])
    if res.returncode != 0 or not res.stdout.strip():
        return []
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError:
        return []


def pr_is_already_handled(pr: dict[str, Any]) -> bool:
    labels = {str(lbl.get("name", "")).lower() for lbl in (pr.get("labels") or [])}
    return bool(labels & HANDLED_LABELS)


def detect_repo_slug(repo_dir: Path) -> str:
    res = run(["git", "remote", "get-url", "origin"], cwd=repo_dir)
    url = res.stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    return m.group(1) if m else ""


def closed_ignored_or_blocked_branches(repo_slug: str) -> set[str]:
    """Return headRefNames of recently closed/ignored dependency PRs (prevents cross-run re-escalation)."""
    if not repo_slug:
        return set()
    res = run([
        "gh", "pr", "list", "-R", repo_slug, "--state", "closed", "--limit", "50",
        "--json", "headRefName,mergedAt,labels",
    ])
    if res.returncode != 0 or not res.stdout.strip():
        return set()
    try:
        items = json.loads(res.stdout)
    except json.JSONDecodeError:
        return set()
    out: set[str] = set()
    for pr in items:
        if pr.get("mergedAt"):
            continue
        labels = {str(lbl.get("name", "")).lower() for lbl in (pr.get("labels") or [])}
        ref = str(pr.get("headRefName") or "")
        if ref and (labels & HANDLED_LABELS or ref.startswith("deps/")):
            out.add(ref)
    return out


def ensure_ai_excluded(repo_dir: Path) -> None:
    """Keep `.ai/` working files out of `git status` and PR diffs."""
    git_dir_res = run(["git", "rev-parse", "--git-dir"], cwd=repo_dir)
    if git_dir_res.returncode != 0 or not git_dir_res.stdout.strip():
        return
    git_dir = Path(git_dir_res.stdout.strip())
    if not git_dir.is_absolute():
        git_dir = (repo_dir / git_dir).resolve()
    exclude_file = git_dir / "info" / "exclude"
    try:
        exclude_file.parent.mkdir(parents=True, exist_ok=True)
        existing = exclude_file.read_text(encoding="utf-8") if exclude_file.exists() else ""
        if ".ai/" not in existing.splitlines():
            sep = "" if (not existing or existing.endswith("\n")) else "\n"
            exclude_file.write_text(f"{existing}{sep}.ai/\n", encoding="utf-8")
    except OSError:
        pass


def discover_repo_targets(workspace_root: Path, explicit_slug: str = "") -> list[dict[str, str]]:
    """Return list of {repo_slug, repo_path, repo_dir} for either a multi-repo Goal workspace or a single repo."""
    wm_path = workspace_root / ".ai" / "goal_workspace_manifest.json"
    if wm_path.exists():
        wm = load_json(wm_path)
        rows = wm.get("repositories")
        if isinstance(rows, list) and rows:
            targets: list[dict[str, str]] = []
            for row in rows:
                if not isinstance(row, dict):
                    continue
                rel = str(row.get("path") or "").strip()
                slug = str(row.get("repository") or "").strip()
                if not rel or not slug:
                    continue
                cdir = (workspace_root / rel).resolve()
                if cdir.is_dir() and (cdir / ".git").exists():
                    targets.append({"repo_slug": slug, "repo_path": rel, "repo_dir": str(cdir)})
            if targets:
                return targets
    return [{
        "repo_slug": explicit_slug or detect_repo_slug(workspace_root),
        "repo_path": ".",
        "repo_dir": str(workspace_root),
    }]


def find_project_subdirs(repo_dir: Path) -> list[Path]:
    """Return repo_dir plus any immediate subdirs (e.g., web/, viewport/) that host pyproject.toml or package.json."""
    dirs: list[Path] = [repo_dir]
    skip = {".git", ".ai", ".venv", "node_modules", "dist", "build", "__pycache__"}
    try:
        for child in sorted(repo_dir.iterdir()):
            if not child.is_dir() or child.name in skip or child.name.startswith("."):
                continue
            if (child / "package.json").exists() and (child / "package-lock.json").exists():
                dirs.append(child)
            elif (child / "pyproject.toml").exists() and (child / "uv.lock").exists():
                dirs.append(child)
    except OSError:
        pass
    return dirs


def scan_repo_candidates(
    repo_dir: Path,
    repo_slug: str,
    repo_path: str,
    cutoff: datetime,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], set[str]]:
    ensure_ai_excluded(repo_dir)
    prs = open_dependency_prs(repo_slug) if repo_slug else []
    closed_skip_refs = closed_ignored_or_blocked_branches(repo_slug)
    skipped_handled: list[dict[str, Any]] = []
    unhandled_prs: list[dict[str, Any]] = []
    other_open_prs: list[dict[str, Any]] = []
    for pr in prs:
        title_l = (pr.get("title") or "").lower()
        author = ((pr.get("author") or {}).get("login") or "").lower()
        is_dep = (
            "dep" in title_l
            or "bump" in title_l
            or author in ("app/dependabot", "dependabot", "app/amplifier-resolve", "amplifier-resolve")
        )
        if not is_dep:
            other_open_prs.append({
                "repo_slug": repo_slug,
                "number": pr["number"],
                "title": pr.get("title"),
                "branch": pr.get("headRefName"),
            })
            continue
        if pr_is_already_handled(pr):
            skipped_handled.append({
                "repo_slug": repo_slug,
                "number": pr["number"],
                "head_sha": pr.get("headRefOid"),
                "labels": [l["name"] for l in (pr.get("labels") or [])],
            })
            continue
        if not pr.get("isDraft"):
            changed_files = [
                str(f.get("path"))
                for f in (pr.get("files") or [])[:25]
                if isinstance(f, dict) and f.get("path")
            ]
            unhandled_prs.append({
                "kind": "existing_pr",
                "repo_slug": repo_slug,
                "repo_path": repo_path,
                "pr_number": pr["number"],
                "pr_url": pr.get("url"),
                "branch": pr.get("headRefName"),
                "head_sha": pr.get("headRefOid"),
                "title": pr.get("title"),
                "changed_files": changed_files,
                "merge_state": pr.get("mergeStateStatus"),
                "review_decision": pr.get("reviewDecision"),
            })

    outdated_candidates: list[dict[str, Any]] = []
    for pdir in find_project_subdirs(repo_dir):
        rel_sub = "" if pdir == repo_dir else str(pdir.relative_to(repo_dir))
        if (pdir / "pyproject.toml").exists() and (pdir / "uv.lock").exists():
            res = run(
                ["uv", "lock", "--upgrade", "--dry-run", "--exclude-newer", cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")],
                cwd=pdir,
                timeout=180,
            )
            for line in (res.stderr + "\n" + res.stdout).splitlines():
                m = re.search(r"Updated\s+([A-Za-z0-9_.-]+)\s+v?([^\s]+)\s+->\s+v?([^\s]+)", line)
                if not m:
                    continue
                pkg, old_v, new_v = m.group(1), m.group(2), m.group(3)
                if f"deps/{pkg}-{new_v}" in closed_skip_refs:
                    continue
                pub = pypi_release_time(pkg, new_v)
                if pub is not None and pub > cutoff:
                    continue
                outdated_candidates.append({
                    "kind": "uv_package",
                    "repo_slug": repo_slug,
                    "repo_path": repo_path,
                    "project_subdir": rel_sub,
                    "package": pkg,
                    "old_version": old_v,
                    "new_version": new_v,
                    "published_at_utc": pub.isoformat() if pub else None,
                    "is_major": is_major_bump(old_v, new_v),
                })
                if len(outdated_candidates) >= 15:
                    break
        if (pdir / "package.json").exists() and (pdir / "package-lock.json").exists():
            res = run(["npm", "outdated", "--json"], cwd=pdir, timeout=180)
            if res.stdout.strip():
                try:
                    outdated = json.loads(res.stdout)
                except json.JSONDecodeError:
                    outdated = {}
                for pkg, info in sorted(outdated.items()):
                    cur_v = str(info.get("current") or "")
                    want_v = str(info.get("wanted") or info.get("latest") or "")
                    if not cur_v or not want_v or cur_v == want_v:
                        continue
                    if f"deps/{pkg.replace('/', '-')}-{want_v}" in closed_skip_refs:
                        continue
                    pub = npm_release_time(pkg, want_v)
                    if pub is not None and pub > cutoff:
                        continue
                    outdated_candidates.append({
                        "kind": "npm_package",
                        "repo_slug": repo_slug,
                        "repo_path": repo_path,
                        "project_subdir": rel_sub,
                        "package": pkg,
                        "old_version": cur_v,
                        "new_version": want_v,
                        "published_at_utc": pub.isoformat() if pub else None,
                        "is_major": is_major_bump(cur_v, want_v),
                    })
                    if len(outdated_candidates) >= 15:
                        break
    return skipped_handled, unhandled_prs, other_open_prs, outdated_candidates, closed_skip_refs


def cmd_preflight(args: argparse.Namespace) -> int:
    workspace_root = Path(args.repo).resolve()
    ensure_ai_excluded(workspace_root)
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=args.cooldown_hours)
    targets = discover_repo_targets(workspace_root, explicit_slug=args.repo_slug)
    multi_repo = len(targets) > 1 or (workspace_root / ".ai" / "goal_workspace_manifest.json").exists()

    all_skipped_handled: list[dict[str, Any]] = []
    all_unhandled_prs: list[dict[str, Any]] = []
    all_other_open_prs: list[dict[str, Any]] = []
    all_outdated: list[dict[str, Any]] = []
    all_closed_refs: set[str] = set()

    for t in targets:
        sk, un, ot, od, cl = scan_repo_candidates(
            Path(t["repo_dir"]), t["repo_slug"], t["repo_path"], cutoff
        )
        all_skipped_handled.extend(sk)
        all_unhandled_prs.extend(un)
        all_other_open_prs.extend(ot)
        all_outdated.extend(od)
        all_closed_refs.update(cl)

    primary_slug = targets[0]["repo_slug"] if len(targets) == 1 else ""
    primary_dir = targets[0]["repo_dir"] if len(targets) == 1 else str(workspace_root)

    state: dict[str, Any] = {
        "checked_at_utc": now.isoformat(),
        "cooldown_hours": args.cooldown_hours,
        "cooldown_cutoff_utc": cutoff.isoformat(),
        "workspace_root": str(workspace_root),
        "multi_repo": multi_repo,
        "targets": targets,
        "repo_dir": primary_dir,
        "repo_slug": primary_slug,
        "project_subdir": "",
        "skipped_handled_prs": all_skipped_handled,
        "candidate": None,
    }

    snapshot = {
        "checked_at_utc": state["checked_at_utc"],
        "cooldown_cutoff_utc": state["cooldown_cutoff_utc"],
        "multi_repo": multi_repo,
        "repositories": [t["repo_slug"] for t in targets],
        "repo_slug": primary_slug,
        "has_pyproject": any((Path(t["repo_dir"]) / "pyproject.toml").exists() for t in targets),
        "has_package_json": any((Path(t["repo_dir"]) / "package.json").exists() for t in targets),
        "skipped_handled_prs": all_skipped_handled,
        "skipped_closed_refs": sorted(all_closed_refs),
        "other_open_prs": all_other_open_prs[:25],
        "unhandled_dependency_prs": all_unhandled_prs,
        "eligible_outdated_packages": all_outdated[:30],
    }
    if args.snapshot:
        save_json(Path(args.snapshot), snapshot)
    save_json(Path(args.state), state)

    if not all_unhandled_prs and not all_outdated:
        return emit("no_action")
    return emit("candidates_ready")


def cmd_check_triage(args: argparse.Namespace) -> int:
    """Fail-closed deterministic validator for Tier 2 `TriageCandidate` output."""
    state_path = Path(args.state)
    state = load_json(state_path)
    triage = load_json(Path(args.triage))
    route = str(triage.get("route") or "").strip()
    if route == "no_action":
        state["triage"] = triage
        save_json(state_path, state)
        return emit("no_action")
    if route not in ("small_deterministic", "large_goal_converge"):
        state["triage_error"] = f"invalid or missing route: {route!r}"
        save_json(state_path, state)
        return emit("blocked")
    cand = triage.get("candidate")
    if not isinstance(cand, dict) or not cand.get("kind"):
        state["triage_error"] = "missing valid candidate object in triage.json"
        save_json(state_path, state)
        return emit("blocked")
    # Resolve selected repo_dir / repo_slug for multi-repo workspaces
    ws_root = Path(state.get("workspace_root") or state.get("repo_dir") or ".").resolve()
    cand_slug = str(cand.get("repo_slug") or "").strip()
    cand_path = str(cand.get("repo_path") or "").strip()
    targets = state.get("targets") or []
    matched = None
    for t in targets:
        if cand_slug and t.get("repo_slug") == cand_slug:
            matched = t
            break
        if cand_path and t.get("repo_path") == cand_path:
            matched = t
            break
    if matched:
        state["repo_dir"] = matched["repo_dir"]
        state["repo_slug"] = matched["repo_slug"]
    elif cand_path:
        state["repo_dir"] = str((ws_root / cand_path).resolve())
        if cand_slug:
            state["repo_slug"] = cand_slug
    elif cand_slug:
        state["repo_slug"] = cand_slug
    state["project_subdir"] = str(cand.get("project_subdir") or "").strip()
    state["candidate"] = cand
    state["triage"] = {
        "route": route,
        "rationale": str(triage.get("rationale") or "")[:500],
    }
    save_json(state_path, state)
    return emit(route)


def cmd_apply(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    subdir = str(state.get("project_subdir") or "").strip()
    pdir = (repo_dir / subdir).resolve() if subdir else repo_dir
    cand = state.get("candidate") or {}
    kind = cand.get("kind")

    if kind == "existing_pr":
        branch = cand.get("branch")
        pr_num = cand.get("pr_number")
        if not branch:
            state["apply_error"] = "existing_pr missing branch"
            save_json(state_path, state)
            return emit("fail")
        r = run(["git", "fetch", "origin", branch], cwd=repo_dir)
        if r.returncode == 0:
            r = run(["git", "checkout", "-B", branch, f"origin/{branch}"], cwd=repo_dir)
        if r.returncode != 0 and pr_num:
            r = run(["git", "fetch", "origin", f"pull/{pr_num}/head:{branch}"], cwd=repo_dir)
            if r.returncode == 0:
                r = run(["git", "checkout", branch], cwd=repo_dir)
        if r.returncode != 0 and pr_num:
            r = run(["gh", "pr", "checkout", str(pr_num)], cwd=repo_dir)
        if r.returncode != 0:
            state["apply_error"] = (r.stdout + "\n" + r.stderr)[-1000:]
            save_json(state_path, state)
            return emit("fail")
    elif kind == "uv_package":
        pkg = cand["package"]
        cutoff = state["cooldown_cutoff_utc"]
        branch = f"deps/{pkg}-{cand['new_version']}"
        run(["git", "checkout", "-B", branch], cwd=repo_dir)
        r = run(
            ["uv", "lock", "--upgrade-package", pkg, "--exclude-newer", cutoff],
            cwd=pdir,
            timeout=240,
        )
        if r.returncode != 0:
            state["apply_error"] = r.stderr[-1000:]
            save_json(state_path, state)
            return emit("fail")
        cand["branch"] = branch
    elif kind == "npm_package":
        pkg = cand["package"]
        new_v = cand["new_version"]
        branch = f"deps/{pkg.replace('/', '-')}-{new_v}"
        run(["git", "checkout", "-B", branch], cwd=repo_dir)
        r = run(["npm", "install", f"{pkg}@{new_v}", "--package-lock-only"], cwd=pdir, timeout=240)
        if r.returncode != 0:
            state["apply_error"] = r.stderr[-1000:]
            save_json(state_path, state)
            return emit("fail")
        sanitize_npm_lock_urls(repo_dir)
        cand["branch"] = branch
    else:
        return emit("fail")

    violations = check_lockfile_portability(repo_dir)
    if violations:
        state["portability_violations"] = violations
        save_json(state_path, state)
        return emit("fail")

    save_json(state_path, state)
    return emit("applied")


def run_repo_tests(repo_dir: Path, subdir: str = "") -> tuple[bool, str]:
    pdir = (repo_dir / subdir).resolve() if subdir else repo_dir
    custom_cmd = os.environ.get("DEP_MAINT_TEST_CMD", "").strip()
    if custom_cmd:
        r = run(["sh", "-c", custom_cmd], cwd=pdir, timeout=600)
        return r.returncode == 0, (r.stdout + "\n" + r.stderr)[-2000:]
    if (pdir / "pyproject.toml").exists():
        r = run(["uv", "run", "--frozen", "pytest"], cwd=pdir, timeout=600)
        return r.returncode == 0, (r.stdout + "\n" + r.stderr)[-2000:]
    if (pdir / "package.json").exists():
        r = run(["npm", "test"], cwd=pdir, timeout=600)
        return r.returncode == 0, (r.stdout + "\n" + r.stderr)[-2000:]
    return True, "no test suite detected"


def cmd_check(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    subdir = str(state.get("project_subdir") or "").strip()
    violations = check_lockfile_portability(repo_dir)
    if violations:
        state["portability_violations"] = violations
        save_json(state_path, state)
        return emit("fail")
    ok, output = run_repo_tests(repo_dir, subdir=subdir)
    state["check_passed"] = ok
    state["check_output_tail"] = output
    save_json(state_path, state)
    return emit("pass" if ok else "fail")


def cmd_baseline(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    subdir = str(state.get("project_subdir") or "").strip()
    wt = repo_dir / ".ai" / "_baseline_wt"
    run(["git", "worktree", "remove", "--force", str(wt)], cwd=repo_dir)
    r = run(["git", "worktree", "add", "--detach", str(wt), "origin/main"], cwd=repo_dir)
    if r.returncode != 0:
        return emit("new_regression")
    try:
        base_ok, base_out = run_repo_tests(wt, subdir=subdir)
    finally:
        run(["git", "worktree", "remove", "--force", str(wt)], cwd=repo_dir)
    state["baseline_passed"] = base_ok
    state["baseline_output_tail"] = base_out
    save_json(state_path, state)
    return emit("new_regression" if base_ok else "baseline_also_fails")


def cmd_write_goal(args: argparse.Namespace) -> int:
    """Deterministically generate a focused single-candidate .ai/goal_condition.md
    for `$goal_core_path` from `.ai/dep_state.json`.
    """
    state = load_json(Path(args.state))
    cand = state.get("candidate") or {}
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pkg = cand.get("package") or cand.get("title") or "selected dependency"
    old_v = cand.get("old_version") or "current"
    new_v = cand.get("new_version") or "target"
    repo_slug = state.get("repo_slug") or "target repository"
    err_excerpt = (
        state.get("ci_failure_output")
        or state.get("apply_error")
        or state.get("check_output_tail")
        or "\n".join(state.get("portability_violations") or [])
        or (state.get("triage") or {}).get("rationale")
        or "Compatibility review required."
    )
    goal_md = (
        f"# Dependency Maintenance Escalation: {pkg} ({old_v} -> {new_v})\n\n"
        f"## Outcome\n"
        f"For the single selected candidate `{pkg}` (`{old_v}` -> `{new_v}`) in `{repo_slug}`, "
        f"either commit a verified dependency-only update with portable committed manifests/lockfiles "
        f"and passing repository checks, OR write an evidence-backed `ignore` decision to "
        f"`.ai/dep_decision.json` (`{{\"decision\": \"ignore\", \"reason\": \"...\", \"reconsider_when\": \"...\"}}`) "
        f"if upgrading requires breaking application changes beyond dependency-only scope, "
        f"OR write a `blocked` decision (`{{\"decision\": \"blocked\", \"reason\": \"...\", \"owner\": \"...\"}}`) "
        f"naming the exact external blocker.\n\n"
        f"## Context\n"
        f"- Cooldown cutoff (UTC): `{state.get('cooldown_cutoff_utc')}`\n"
        f"- State file: `{args.state}`\n"
        f"- Triggering deterministic failure / reason:\n\n"
        f"```\n{str(err_excerpt)[-1500:]}\n```\n\n"
        f"## Scope-outs\n"
        f"- Do not switch to a second dependency or modify unrelated source code.\n"
        f"- Keep private feed URLs and machine settings out of committed manifests and lockfiles.\n"
        f"- Do not merge or close PRs directly; the outer deterministic `VerifyIndependentGate` "
        f"independently verifies the committed candidate before PR publication or closure.\n"
    )
    out_path.write_text(goal_md, encoding="utf-8")
    return emit("ready")


def cmd_verify(args: argparse.Namespace) -> int:
    """Non-bypassable independent deterministic verification gate after LLM node."""
    state_path = Path(args.state)
    state = load_json(state_path)
    decision = load_json(Path(args.decision)) if args.decision else {}
    dec_val = str(decision.get("decision") or "").lower().strip()
    if dec_val == "ignore":
        state["decision"] = decision
        save_json(state_path, state)
        return emit("ignore")
    if dec_val == "blocked":
        state["decision"] = decision
        save_json(state_path, state)
        return emit("blocked")

    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    subdir = str(state.get("project_subdir") or "").strip()
    violations = check_lockfile_portability(repo_dir)
    if violations:
        state["verify_portability_violations"] = violations
        save_json(state_path, state)
        return emit("blocked")
    ok, output = run_repo_tests(repo_dir, subdir=subdir)
    state["verify_passed"] = ok
    state["verify_output_tail"] = output
    save_json(state_path, state)
    return emit("pass" if ok else "blocked")


def write_delivery_manifest(repo_dir: Path, state: dict[str, Any], outcome: str) -> None:
    """Write/merge `.ai/goal_delivery_manifest.json` at workspace_root (required by Resolve `delivery_mode=actor`)."""
    ws_root = Path(state.get("workspace_root") or repo_dir).resolve()
    manifest_path = ws_root / ".ai" / "goal_delivery_manifest.json"
    existing = load_json(manifest_path)
    cand = state.get("candidate") or {}
    payload: dict[str, Any] = {
        **existing,
        "schema_version": 1,
        "pipeline": "dep_maintenance.dot",
        "outcome": outcome,
        "repository": state.get("repo_slug") or existing.get("repository") or "",
        "checked_at_utc": state.get("checked_at_utc"),
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "candidate": cand or None,
        "triage": state.get("triage"),
        "skipped_handled_prs": state.get("skipped_handled_prs") or [],
        "ci_passed": state.get("ci_passed"),
        "ci_check_summary": state.get("ci_check_summary"),
        "merged": state.get("merged"),
        "decision": state.get("decision"),
        "ready_pr_reason": state.get("ready_pr_reason"),
        "error": (
            state.get("merge_error")
            or state.get("publish_error")
            or state.get("triage_error")
            or state.get("apply_error")
            or None
        ),
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def check_pr_ci(repo_slug: str, pr_num: int, fallback_sha: str) -> tuple[bool, str]:
    """Check PR CI via direct REST check-runs + combined status (broker-safe; avoids `gh pr checks --watch`)."""
    import time

    # Always resolve the PR's actual head SHA via REST so we inspect the PR head itself
    sha = ""
    pr_info = run(["gh", "api", f"repos/{repo_slug}/pulls/{pr_num}"])
    if pr_info.returncode == 0 and pr_info.stdout.strip():
        try:
            sha = str(json.loads(pr_info.stdout).get("head", {}).get("sha") or "")
        except json.JSONDecodeError:
            sha = ""
    sha = sha or fallback_sha
    if not sha:
        return False, f"Could not determine head SHA for PR #{pr_num}: {(pr_info.stdout + pr_info.stderr)[:400]}"

    deadline = time.monotonic() + 300.0
    last_summary = ""
    while True:
        details: list[str] = [f"REST CI check for PR #{pr_num} head {sha[:12]}:"]
        pending = False
        failed = False

        cr = run(["gh", "api", f"repos/{repo_slug}/commits/{sha}/check-runs"])
        if cr.returncode == 0 and cr.stdout.strip():
            try:
                runs = json.loads(cr.stdout).get("check_runs") or []
                in_prog = [r.get("name") for r in runs if r.get("status") != "completed"]
                bad = [
                    f"{r.get('name')}:{r.get('conclusion')}"
                    for r in runs
                    if r.get("status") == "completed" and r.get("conclusion") not in ("success", "neutral", "skipped")
                ]
                details.append(f"check_runs={len(runs)} in_progress={in_prog} bad={bad}")
                if bad:
                    failed = True
                elif in_prog:
                    pending = True
            except json.JSONDecodeError:
                details.append("check_runs=parse_error")
        else:
            details.append(f"check_runs_err={cr.returncode}:{(cr.stderr or cr.stdout).strip()[:200]}")

        st = run(["gh", "api", f"repos/{repo_slug}/commits/{sha}/status"])
        if st.returncode == 0 and st.stdout.strip():
            try:
                st_obj = json.loads(st.stdout)
                st_state = str(st_obj.get("state") or "")
                st_total = int(st_obj.get("total_count") or 0)
                details.append(f"combined_status={st_state} total={st_total}")
                if st_state in ("failure", "error"):
                    failed = True
                elif st_state == "pending" and st_total > 0:
                    pending = True
            except json.JSONDecodeError:
                details.append("status=parse_error")
        else:
            details.append(f"status_err={st.returncode}:{(st.stderr or st.stdout).strip()[:200]}")

        last_summary = " | ".join(details)
        if failed:
            return False, last_summary
        if not pending:
            return True, last_summary
        if time.monotonic() >= deadline:
            return False, last_summary + " (timed out waiting for pending checks)"
        time.sleep(10)


def cmd_publish(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    repo_slug = state.get("repo_slug") or detect_repo_slug(repo_dir)
    cand = state.get("candidate") or {}

    # Commit any dirty tracked lock/manifest changes cleanly (never staging .ai/)
    ensure_ai_excluded(repo_dir)
    run(["git", "add", "-u"], cwd=repo_dir)
    staged = run(["git", "diff", "--cached", "--quiet"], cwd=repo_dir)
    made_commit = False
    if staged.returncode != 0:
        title = cand.get("title") or f"chore(deps): update {cand.get('package', 'dependency')} to {cand.get('new_version', '')}".strip()
        run(["git", "commit", "-m", title], cwd=repo_dir)
        made_commit = True

    cur_branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_dir).stdout.strip()
    branch = cur_branch if (cur_branch and cur_branch != "HEAD") else (cand.get("branch") or "")
    head_sha = run(["git", "rev-parse", "HEAD"], cwd=repo_dir).stdout.strip()
    cand["tested_head_sha"] = head_sha
    # If this is an existing PR and we either made no commit on its head OR GoalConverge verified on a shared
    # workspace head_ref without modifying the existing PR branch, verify CI & merge/label the existing PR directly
    # rather than colliding on a shared branch push.
    existing_pr_direct = (
        cand.get("kind") == "existing_pr"
        and bool(cand.get("pr_number"))
        and (
            (not made_commit and bool(cand.get("head_sha")) and head_sha == cand.get("head_sha"))
            or (branch == "codex/resolve-dependency-maintenance")
        )
    )
    if not existing_pr_direct:
        push = run(["git", "push", "-u", "origin", branch], cwd=repo_dir)
        if push.returncode != 0:
            state["publish_error"] = push.stderr[-1000:]
            save_json(state_path, state)
            return emit("ci_fail")
        cand["branch"] = branch

    pr_num = cand.get("pr_number")
    if not pr_num and repo_slug:
        title = cand.get("title") or f"chore(deps): update {cand.get('package', 'dependency')} to {cand.get('new_version', '')}".strip()
        body = (
            f"Automated dependency update verified via deterministic preflight + lockfile portability check.\n\n"
            f"- Package: `{cand.get('package') or cand.get('title')}` (`{cand.get('old_version', 'current')}` -> `{cand.get('new_version', 'target')}`)\n"
            f"- Cooldown cutoff (UTC): `{state.get('cooldown_cutoff_utc')}`\n"
        )
        cr = run(["gh", "pr", "create", "-R", repo_slug, "--head", branch, "--title", title, "--body", body], cwd=repo_dir)
        if cr.returncode != 0:
            state["publish_error"] = cr.stderr[-1000:]
            save_json(state_path, state)
            return emit("ci_fail")
        m = re.search(r"/pull/(\d+)", cr.stdout)
        if m:
            cand["pr_number"] = int(m.group(1))
            cand["pr_url"] = cr.stdout.strip()
            pr_num = cand["pr_number"]

    if pr_num and repo_slug:
        ci_ok, ci_out = check_pr_ci(repo_slug, int(pr_num), cand.get("head_sha") if existing_pr_direct else head_sha)
        state["ci_passed"] = ci_ok
        state["ci_check_summary"] = ci_out[-1000:]
        if not ci_ok:
            state["ci_failure_output"] = ci_out[-2500:]
        else:
            state.pop("ci_failure_output", None)
        if existing_pr_direct and cand.get("head_sha"):
            cand["tested_head_sha"] = cand["head_sha"]
        save_json(state_path, state)
        return emit("ci_pass" if ci_ok else "ci_fail")

    save_json(state_path, state)
    return emit("ci_pass")


def cmd_merge_or_label(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    repo_slug = state.get("repo_slug") or ""
    cand = state.get("candidate") or {}
    pr_num = cand.get("pr_number")
    if not repo_slug or not pr_num:
        write_delivery_manifest(repo_dir, state, "BLOCKED")
        return emit("blocked")

    expected_sha = cand.get("tested_head_sha") or cand.get("head_sha") or ""
    merge_cmd = ["gh", "pr", "merge", str(pr_num), "-R", repo_slug, "--squash", "--delete-branch"]
    if expected_sha:
        merge_cmd.extend(["--match-head-commit", expected_sha])
    m = run(merge_cmd)
    if m.returncode != 0 and expected_sha:
        # Try exact-SHA REST merge directly (gh CLI can reject client-side before calling server API)
        rest_m = run([
            "gh", "api", "--method", "PUT", f"repos/{repo_slug}/pulls/{pr_num}/merge",
            "-f", f"sha={expected_sha}", "-f", "merge_method=squash",
        ])
        if rest_m.returncode == 0:
            m = rest_m
        else:
            m = subprocess.CompletedProcess(
                rest_m.args, rest_m.returncode,
                stdout=(m.stdout + "\n" + rest_m.stdout),
                stderr=(m.stderr + "\n" + rest_m.stderr),
            )
    if m.returncode == 0:
        state["merged"] = True
        state["terminal_outcome"] = "MERGED"
        save_json(state_path, state)
        write_delivery_manifest(repo_dir, state, "MERGED")
        return emit("merged")

    err = (m.stderr + "\n" + m.stdout).lower()
    if any(k in err for k in ("403", "405", "409", "review", "protected", "policy", "not permitted", "approval", "required status")):
        # Label once as ready-to-merge + resolve:handled so future runs skip it cleanly
        run(["gh", "pr", "edit", str(pr_num), "-R", repo_slug, "--add-label", "ready-to-merge,resolve:handled"])
        state["merged"] = False
        state["terminal_outcome"] = "READY_PR"
        state["ready_pr_reason"] = (m.stderr or m.stdout).strip()[:400]
        save_json(state_path, state)
        write_delivery_manifest(repo_dir, state, "READY_PR")
        return emit("ready_pr")

    state["merge_error"] = (m.stderr or m.stdout).strip()[:400]
    state["terminal_outcome"] = "BLOCKED"
    save_json(state_path, state)
    write_delivery_manifest(repo_dir, state, "BLOCKED")
    return emit("blocked")


def cmd_close_ignored(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    repo_slug = state.get("repo_slug") or ""
    pr_num = (state.get("candidate") or {}).get("pr_number")
    reason = (state.get("decision") or {}).get("reason") or "Declined after compatibility verification."
    if repo_slug and pr_num:
        run(["gh", "pr", "edit", str(pr_num), "-R", repo_slug, "--add-label", "resolve:handled"])
        run(["gh", "pr", "close", str(pr_num), "-R", repo_slug, "-c", f"Closing dependency PR: {reason}"])
    state["terminal_outcome"] = "IGNORED"
    save_json(state_path, state)
    write_delivery_manifest(repo_dir, state, "IGNORED")
    return emit("ignored")


def cmd_record(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = load_json(state_path)
    repo_dir = Path(state.get("repo_dir") or ".").resolve()
    if args.outcome == "BLOCKED":
        repo_slug = state.get("repo_slug") or ""
        pr_num = (state.get("candidate") or {}).get("pr_number")
        if repo_slug and pr_num:
            run(["gh", "pr", "edit", str(pr_num), "-R", repo_slug, "--add-label", "dep-blocked"])
    state["terminal_outcome"] = args.outcome
    state["recorded_at_utc"] = datetime.now(timezone.utc).isoformat()
    save_json(state_path, state)
    write_delivery_manifest(repo_dir, state, args.outcome)
    return emit(args.outcome.lower())


def main() -> int:
    p = argparse.ArgumentParser(description="Deterministic dependency-maintenance worker CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("preflight")
    sp.add_argument("--repo", default=".")
    sp.add_argument("--repo-slug", default="")
    sp.add_argument("--cooldown-hours", type=int, default=72)
    sp.add_argument("--state", required=True)
    sp.add_argument("--snapshot", default=".ai/dep_snapshot.json")
    sp.set_defaults(func=cmd_preflight)

    st = sub.add_parser("check-triage")
    st.add_argument("--state", required=True)
    st.add_argument("--triage", default=".ai/triage.json")
    st.set_defaults(func=cmd_check_triage)

    for name, fn in (
        ("apply", cmd_apply),
        ("check", cmd_check),
        ("baseline", cmd_baseline),
        ("publish", cmd_publish),
        ("merge-or-label", cmd_merge_or_label),
        ("close-ignored", cmd_close_ignored),
    ):
        s = sub.add_parser(name)
        s.add_argument("--state", required=True)
        s.set_defaults(func=fn)

    sw = sub.add_parser("write-goal")
    sw.add_argument("--state", required=True)
    sw.add_argument("--out", default=".ai/goal_condition.md")
    sw.set_defaults(func=cmd_write_goal)

    sv = sub.add_parser("verify")
    sv.add_argument("--state", required=True)
    sv.add_argument("--decision", default="")
    sv.set_defaults(func=cmd_verify)

    sr = sub.add_parser("record")
    sr.add_argument("--outcome", required=True)
    sr.add_argument("--state", required=True)
    sr.set_defaults(func=cmd_record)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
