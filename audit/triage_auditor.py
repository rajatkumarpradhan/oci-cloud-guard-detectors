"""Cloud Guard finding triage auditor (dependency-free).

Checks a Cloud Guard posture document (JSON) against triage guardrails: every
HIGH and CRITICAL detector rule has a responder rule, the target covers the
whole compartment tree, responder rules are enabled, and no problem is
silenced without an expiry. Runs offline; input shape:

  {"target": {"scope": "COMPARTMENT", "covers_subtree": true},
   "detector_rules": [{"name": "open-security-group", "risk": "HIGH",
                       "enabled": true},
                      {"name": "public-bucket", "risk": "CRITICAL",
                       "enabled": true}],
   "responder_rules": [{"name": "open-security-group", "risk": "HIGH",
                        "enabled": true}],
   "silenced": [{"problem": "public-bucket", "expires": "2027-01-31"}]}

NOTE: this tool does not call OCI. The bundled sample is simulated,
hand-written data, clearly labeled.
"""

import json
import sys

HIGH_RISKS = ("HIGH", "CRITICAL")
VALID_SCOPES = ("COMPARTMENT", "TENANCY")


def validate_target(target):
    """Return problems with the target block."""
    if not isinstance(target, dict):
        return ["target must be a JSON object"]
    problems = []
    if target.get("scope") not in VALID_SCOPES:
        problems.append("target scope must be one of %s" % (VALID_SCOPES,))
    if target.get("covers_subtree") is not True:
        problems.append("target must cover the compartment subtree, not one compartment")
    return problems


def validate_detector_rules(rules):
    """Return problems with the detector rule list."""
    if not isinstance(rules, list) or not rules:
        return ["detector_rules must be a non-empty JSON array"]
    problems = []
    for rule in rules:
        if not isinstance(rule, dict):
            problems.append("every detector rule must be a JSON object")
            continue
        if not rule.get("name"):
            problems.append("every detector rule must have a name")
        if rule.get("risk") not in HIGH_RISKS + ("MEDIUM", "LOW", "MINOR"):
            problems.append("detector rule %r has an unknown risk level" % rule.get("name"))
        if rule.get("enabled") is False and rule.get("risk") in HIGH_RISKS:
            problems.append("high-risk detector rule %r must stay enabled" % rule.get("name"))
    return problems


def validate_responders(detectors, responders):
    """Return problems where a high-risk detector has no responder."""
    problems = []
    if not isinstance(responders, list):
        return ["responder_rules must be a JSON array"]
    covered = {r.get("name") for r in responders if isinstance(r, dict)}
    for rule in detectors:
        if not isinstance(rule, dict):
            continue
        if rule.get("risk") in HIGH_RISKS and rule.get("name") not in covered:
            problems.append("high-risk detector %r has no responder rule" % rule.get("name"))
    for rule in responders:
        if isinstance(rule, dict) and rule.get("enabled") is not True:
            problems.append("responder rule %r must be enabled" % rule.get("name"))
    return problems


def validate_silenced(silenced):
    """Return problems with silenced problems."""
    if not isinstance(silenced, list):
        return ["silenced must be a JSON array"]
    problems = []
    for item in silenced:
        if not isinstance(item, dict):
            problems.append("every silenced entry must be a JSON object")
            continue
        if not item.get("expires"):
            problems.append("silenced problem %r must carry an expiry date" % item.get("problem"))
    return problems


def audit_config(cfg):
    """Audit a parsed posture document and return a list of findings."""
    detectors = cfg.get("detector_rules", [])
    findings = []
    findings.extend(validate_target(cfg.get("target", {})))
    findings.extend(validate_detector_rules(detectors))
    findings.extend(validate_responders(detectors if isinstance(detectors, list) else [],
                                        cfg.get("responder_rules", [])))
    findings.extend(validate_silenced(cfg.get("silenced", [])))
    return findings


def handle(raw):
    """Entry point: raw JSON document -> result dict."""
    try:
        cfg = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(cfg, dict):
        return {"ok": False, "error": "document must be a JSON object"}
    findings = audit_config(cfg)
    return {
        "ok": True,
        "verdict": "pass" if not findings else "fail",
        "findings": findings,
    }


if __name__ == "__main__":
    data = sys.stdin.read()
    print(json.dumps(handle(data), indent=2, sort_keys=True))
