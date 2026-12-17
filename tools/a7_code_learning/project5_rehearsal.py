"""Read-only-proposal rehearsal for the built-in inventory project families."""
import argparse
import json
from pathlib import Path
import re

from ..a7_execution_environment.supervisor import DOCKER, Policy
from ..a7_execution_environment.workspace import canonical, digest, require
from . import campaign, dataset_project5 as forge
from .validation import Validator

SCHEMA = "A7_PROJECT5_REHEARSAL_V1"


def _binding(project, revision, image_id):
    require(re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", revision), "revision pin required")
    require(re.fullmatch("sha256:[a-f0-9]{64}", image_id), "immutable image required")
    return dict(schema=SCHEMA, family=project.family, index=project.index, revision=revision,
                image=image_id, sources_sha256=digest(canonical(dict(project.broken))),
                requirements_sha256=digest(project.broken[-1][1].encode()),
                oracle_sha256=digest(project.oracle.encode()), production_training_started=False,
                promoted=False)


def _verify_image(reports, image_id):
    require(all(r["image"]==image_id for r in reports), "rehearsal image drift")


def prepare(directory, project, validator, *, revision, image_id):
    """Run the broken fixture once, write a pinned checkpoint, and halt."""
    binding = _binding(project, revision, image_id)
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    reports = forge.verify(validator, project, project.broken, expected=False)
    _verify_image(reports, image_id)
    doc = dict(**binding, stage="baseline-recorded", baseline=reports, model_used=False)
    pin = campaign.save(directory/"checkpoint.json", doc)
    return dict(checkpoint_pin=pin, **doc)


def resume(directory, pin, project, validator, *, revision, image_id):
    """Verify the same task; test the supplied reference in a private copy."""
    require(isinstance(pin,str) and re.fullmatch("[a-f0-9]{64}",pin), "checkpoint pin required")
    binding = _binding(project, revision, image_id)
    directory = Path(directory)
    checkpoint = campaign.load(directory/"checkpoint.json", pin)
    require(all(checkpoint.get(k)==v for k,v in binding.items())
            and checkpoint["stage"]=="baseline-recorded"
            and checkpoint["model_used"] is False, "rehearsal checkpoint does not match task")
    out = directory/"result.json"
    if out.exists():
        doc = campaign.load(out)
        require(all(doc.get(k)==v for k,v in binding.items())
                and doc.get("checkpoint_pin")==pin and doc.get("stage")=="candidate-verified",
                "rehearsal result does not match task")
        return dict(**doc, already_recorded=True)

    # Exclusive attempt across processes. If an attempt is interrupted after
    # it has claimed this file, refuse to run it again automatically.
    try:
        campaign.save(directory/"resume.claim",dict(checkpoint_pin=pin))
    except FileExistsError as exc:
        raise ValueError("rehearsal already claimed; inspect before retrying") from exc
    changes = [path for path, content in project.clean if dict(project.broken)[path]!=content]
    require(changes==[project.broken[1][0]], "candidate changed unexpected files")
    reports = forge.verify(validator, project, project.clean, expected=True)
    _verify_image(reports, image_id)
    result = dict(**binding, stage="candidate-verified", checkpoint_pin=pin,
                  source="known-reference", changed_files=changes, model_used=False,
                  baseline_replayed=False, candidate=reports)
    campaign.save(out, result)
    return dict(**result, already_recorded=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", choices=("prepare","resume"), required=True)
    p.add_argument("--directory", type=Path, required=True)
    p.add_argument("--family", choices=[name for _,name in forge.FAMILIES],required=True)
    p.add_argument("--revision",required=True)
    p.add_argument("--image",required=True)
    p.add_argument("--docker", default=DOCKER)
    p.add_argument("--checkpoint-pin")
    a = p.parse_args()
    if bool(a.checkpoint_pin) != (a.stage=="resume"):
        p.error("--checkpoint-pin is required only for resume")
    policy = Policy(a.image, 256, 1, 32, 45, 32)
    policy.validate()
    project = next(p for p in forge.projects(1) if p.family=="python-project5-"+a.family)
    validator = Validator(policy, frozenset({"python.compile","python.project_behavior"}), a.docker)
    opts = dict(revision=a.revision, image_id=a.image)
    if a.stage=="prepare":
        result = prepare(a.directory,project,validator,**opts)
    else:
        result = resume(a.directory,a.checkpoint_pin,project,validator,**opts)
    print(json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
