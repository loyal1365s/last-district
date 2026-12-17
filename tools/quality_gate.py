"""Internal release check. Supply a reviewed JSON record for the exact build."""
import hashlib
import json
import pathlib
import sys

AREAS = "characters environment animation vehicles collision interface combat narrative audio performance".split()
CHECKS = "headless traversal graphics windows10 windows11 reference_gpu soak".split()


def blockers(record, build_hash):
    if not isinstance(record, dict):
        return ["invalid report"]
    errors = []
    if not build_hash or record.get("sha256") != build_hash:
        errors.append("missing or different build")
    scores = []
    for key in AREAS + CHECKS:
        item = record.get(key)
        if not isinstance(item, dict) or not str(item.get("reviewer") or "").strip():
            errors.append(key + " unreviewed")
            continue
        evidence = item.get("evidence")
        if not isinstance(evidence, str) or not pathlib.Path(evidence).is_file() or not pathlib.Path(evidence).stat().st_size:
            errors.append(key + " missing evidence")
        if key in CHECKS:
            if item.get("passed") is not True:
                errors.append(key + " pending or failed")
        else:
            score = item.get("score")
            if type(score) not in (int, float) or not 6 <= score <= 10:
                errors.append(key + " missing or below threshold")
            else:
                scores.append(score)
    if len(scores) != len(AREAS) or sum(scores) < 7 * len(AREAS):
        errors.append("incomplete scores or average below 7")
    return errors


if __name__ == "__main__":
    report, archive = map(pathlib.Path, sys.argv[1:])
    digest = hashlib.sha256(archive.read_bytes()).hexdigest() if archive.is_file() else None
    reasons = blockers(json.loads(report.read_text()) if report.is_file() else {}, digest)
    print("BLOCKED" if reasons else "Evidence recorded. Human review still required.", *reasons, sep="\n")
    sys.exit(bool(reasons))
