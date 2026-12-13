"""Opt-in real Docker checks. Only the fixed synthetic examples enter work/."""
import argparse
import json

from ..a7_execution_environment import supervisor
from . import pilot
from .validation import Validator


def run(validator, languages):
    for row in pilot.fixtures(languages):
        lang = row["language"]
        src = row["artifacts"]["source"]
        receipt = validator.check(lang, {src["path"]:src["text"]})
        expected = row["artifacts"]["classification"]["text"] == "valid"
        yield dict(case=row["sample_id"], matched=receipt["passed"] is expected, **receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--docker", default=supervisor.DOCKER)
    parser.add_argument("languages", choices=list(pilot.SOURCES), nargs="+")
    args = parser.parse_args()
    validator = Validator(supervisor.Policy(args.image,768,1,64,60,32),
                          frozenset(l+".compile" for l in args.languages), args.docker)
    passed = True
    for item in run(validator, args.languages):
        print(json.dumps(item), flush=True)
        passed &= item["matched"]
    raise SystemExit(0 if passed else 1)
