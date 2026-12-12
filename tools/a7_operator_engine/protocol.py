"""Closed JSON contracts. A plan is data, never an execution grant."""
import graphlib
import json
from pathlib import Path
import re

from ..a7_execution_environment import adapters, probe, supervisor, workspace
from ..a7_execution_environment.workspace import canonical, digest, require

PLAN = "A7_TASK_PLAN_V1"
GRANT = "A7_OPERATOR_GRANT_V1"
LIMITS = {"memory_mib", "cpus", "pids", "tmpfs_mib", "timeout_seconds"}
# New adapters are not automatically authorized when the toolbox grows.
CHECKS = {"python.syntax": "syntax", "javascript.syntax": "syntax",
          "typescript.check": "type_check", "cpp.syntax": "compilation",
          "git.head": "revision"}


def decode(raw):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "duplicate field")
        return result

    def invalid(_):
        raise ValueError("invalid number")

    require(isinstance(raw, bytes) and len(raw) <= workspace.MAX_CONTROL, "bad record size")
    return json.loads(raw.decode("utf8"), object_pairs_hook=unique, parse_constant=invalid)


def fields(value, keys):
    require(type(value) is dict and set(value) == set(keys), "invalid contract fields")


def identifier(value):
    require(isinstance(value, str) and workspace.ID.fullmatch(value), "invalid identifier")
    return value


def positive(value):
    require(type(value) is int and 0 < value < 2**63, "invalid counter")
    return value


def request(step):
    return {"schema": adapters.SCHEMA, "operation": step["tool"], "parameters": step["parameters"]}


def capabilities(observation=None):
    """Display evidence from an administrator-supplied toolbox probe."""
    versions = {}
    if observation is not None:
        require(observation["schema"] == probe.SCHEMA, "wrong probe")
        versions = {item["tool"]: item for item in observation["tools"]}
    result = {}
    for tool in CHECKS:
        binary, _, extensions, count = adapters.SPECS[tool]
        dependency = Path(binary).name
        seen = versions.get(dependency, {})
        result[tool] = dict(binary=binary, dependency=dependency, version=seen.get("version"),
                            status=seen.get("status", "unobserved"), request=adapters.SCHEMA,
                            output=adapters.REPORT, extensions=list(extensions), max_files=count,
                            accept="revision_matches" if tool == "git.head" else "check_passed",
                            permission=tool, effects="read_only", network=False,
                            requires="isolated_snapshot", project_tests_verified=False)
    return result


def tool_list(value):
    require(isinstance(value, list) and all(isinstance(t, str) and t in CHECKS for t in value)
            and len(value) == len(set(value)), "unknown or duplicate tool")
    return set(value)


def validate(raw):
    plan = decode(raw)
    fields(plan, ("schema", "task_id", "objective", "project", "revision", "snapshot_sha256",
                  "steps", "permissions", "resources", "execution", "publication"))
    require(plan["schema"] == PLAN and plan["publication"] == "forbidden", "unsupported plan")
    identifier(plan["task_id"])
    identifier(plan["project"])
    require(isinstance(plan["objective"], str) and plan["objective"].strip(), "missing objective")
    plan["objective"].encode("utf8")
    require(isinstance(plan["revision"], str) and
            re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", plan["revision"]), "bad revision")
    workspace.binding(plan["task_id"], plan["snapshot_sha256"])
    execution = plan["execution"]
    fields(execution, ("checkpoint", "on_failure", "max_attempts", "retry", "stop"))
    require(execution["checkpoint"] == "each_step" and execution["stop"] == "first_failure"
            and execution["on_failure"] in ("failed", "decision_required")
            and execution["retry"] == "confirmed_timeout_only", "unsupported policy")
    positive(execution["max_attempts"])
    fields(plan["resources"], LIMITS)
    supervisor.Policy("sha256:" + "0" * 64, **plan["resources"]).validate()

    graph = {}
    catalog = capabilities()
    require(isinstance(plan["steps"], list) and plan["steps"], "missing steps")
    for step in plan["steps"]:
        fields(step, ("id", "tool", "parameters", "depends_on", "accept", "evidence"))
        name = identifier(step["id"])
        require(name not in graph, "duplicate step")
        deps = step["depends_on"]
        require(isinstance(deps, list) and len({identifier(d) for d in deps}) == len(deps),
                "invalid dependencies")
        graph[name] = deps
        adapters.prepare(request(step))
        require(step["tool"] in catalog and step["accept"] == catalog[step["tool"]]["accept"]
                and step["evidence"] == adapters.REPORT, "unsupported acceptance or evidence")
    require(tool_list(plan["permissions"]) == {s["tool"] for s in plan["steps"]},
            "tool permissions mismatch")
    require(all(d in graph for deps in graph.values() for d in deps), "missing dependency")
    graphlib.TopologicalSorter(graph).prepare()
    require(len(canonical(plan)) <= workspace.MAX_CONTROL, "plan too large")
    return plan


def authorize(plan, grant):
    """The supervisor provides this object out of band on *each* invocation."""
    fields(grant, ("schema", "task_id", "plan_sha256", "project", "revision", "snapshot_sha256",
                   "tools", "image_id", "limits", "max_attempts"))
    require(grant["schema"] == GRANT and grant["plan_sha256"] == digest(canonical(plan))
            and all(grant[k] == plan[k] for k in ("task_id", "project", "revision", "snapshot_sha256")),
            "unauthorized plan")
    require(set(plan["permissions"]) <= tool_list(grant["tools"]), "unauthorized tool")
    fields(grant["limits"], LIMITS)
    supervisor.Policy(grant["image_id"], **grant["limits"]).validate()
    require(all(plan["resources"][k] <= grant["limits"][k] for k in LIMITS)
            and plan["execution"]["max_attempts"] <= positive(grant["max_attempts"]),
            "budget exceeded")
    return supervisor.Policy(grant["image_id"], **plan["resources"])
