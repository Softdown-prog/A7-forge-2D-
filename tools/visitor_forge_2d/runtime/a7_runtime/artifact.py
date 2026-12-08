"""Produce only the two versioned manifests consumed by the host."""

import argparse
import os
from pathlib import Path
import sys

from .contract import SHA, Rejected, dumps, validate
from .github import IMAGE, number, release


def request_from_environment(env):
    operation = env["A7_OPERATION"]
    request = {"version": 1, "operation": operation, "preset": env["A7_PRESET"], "key": env["A7_KEY"]}
    if operation == "search":
        request["query"] = env["A7_QUERY"]
        if env["A7_LIMIT"]:
            limit = env["A7_LIMIT"]
            if limit not in {str(value) for value in range(1, 21)}:
                raise Rejected("search limit must be an integer from 1 to 20")
            request["limit"] = int(limit)
    elif env["A7_QUERY"] or env["A7_LIMIT"]:
        raise Rejected("query and limit apply only to search")
    return validate(request)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("request", "release"))
    args = parser.parse_args()
    try:
        sha = os.environ["GITHUB_SHA"]
        if not SHA.fullmatch(sha):
            raise Rejected("invalid build commit")
        identity = {"version": 1, "sha": sha, "run": number(os.environ["GITHUB_RUN_ID"])}
        if args.kind == "request":
            data = {**identity, "request": request_from_environment(os.environ)}
        else:
            data = release({**identity, "image": IMAGE + "@" + os.environ["A7_IMAGE_DIGEST"],
                            "platform": "linux/amd64"})
        with Path(args.kind + ".json").open("x", encoding="utf-8") as stream:
            stream.write(dumps(data) + "\n")
    except Rejected as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
