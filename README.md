# oci-cloud-guard-detectors

Posture management on **OCI Cloud Guard**: a baseline detector recipe, a
responder recipe cloned from it, a target that covers the whole compartment
subtree with both recipes attached, and an **Events rule** that routes every
`problemdetected` event to an ONS topic and email. Plus a dependency-free
Python auditor that checks a Cloud Guard posture document against triage
guardrails.

## Deployment status (read this first)

Nothing in this repo has been applied to a live OCI tenancy. What has actually
run, in CI and locally:

- 20 Python unit + hygiene tests (`python -m unittest discover -s tests`)
- `terraform fmt -check -recursive`, `init -backend=false`, `validate`
- 5 offline `terraform test` runs against a mocked provider (no cloud calls)

The Python auditor runs offline against JSON documents. The bundled
`audit/sample_cloud_guard_config.json` is a SIMULATED, hand-written sample,
clearly labeled as such. Real deployment waits on tenancy credentials and
explicit approval; see the bottom of this README.

## Architecture

```
Detector recipe (baseline)  -->  Responder recipe (cloned from detector)
                 \                    /
                  v                  v
        Cloud Guard target (COMPARTMENT subtree)
                        |
     Events rule (problemdetected) -> ONS topic -> email
```

| Module | Resources |
|---|---|
| `recipes` | detector recipe + responder recipe |
| `target` | Cloud Guard target, ONS topic + email subscription, problem Events rule |

## Python tool: triage auditor

`audit/triage_auditor.py` validates a posture document: target covers the
subtree, HIGH and CRITICAL detectors stay enabled, every high-risk detector has
an enabled responder, and silenced problems carry an expiry. Pure standard
library, no OCI SDK.

```sh
python audit/triage_auditor.py < audit/sample_cloud_guard_config.json
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs the Python test matrix
(3.10-3.12) and the Terraform gates above. Everything runs with no cloud
credentials.

## Real deployment path (not done yet)

1. Fill `terraform/environments/dev/terraform.tfvars` from `.example` (never commit it).
2. `terraform -chdir=terraform/environments/dev init && apply` with your own tenancy.
3. Confirm the target is enabled and problems start flowing to the topic.
4. Only after a verified `apply` may anyone claim this is deployed. No Oracle
   confidential code or customer data is used anywhere in this repo.
