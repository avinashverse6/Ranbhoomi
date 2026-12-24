"""Offline policy and capacity checks. No platform access, credentials or build launch."""
from pathlib import Path
import yaml

plan = Path(__file__).resolve().parents[1] / "docs"
rule, = yaml.safe_load((plan/"ue-secret-policy.example.yml").read_text())
assert rule == dict(pipeline_id="REPLACE_WITH_DEDICATED_PIPELINE_UUID",
                    cluster_queue_id="REPLACE_WITH_LINUX_LARGE_QUEUE_UUID",
                    cluster_queue_key="linux-large", build_source="ui",
                    build_branch="feasibility/ue427-armv7",
                    build_creator="REPLACE_WITH_OWNER_EMAIL")
assert not any("*" in value for value in rule.values())
capacity, = yaml.safe_load((plan/"buildkite-capacity.yml").read_text())["steps"]
assert capacity["agents"]["queue"] == rule["cluster_queue_key"]
assert "secrets" not in capacity and capacity["env"] == {"BUILDKITE_SKIP_CHECKOUT":"true"}
# Arithmetic screens only. No inference of entitlement, remaining credit or host identity.
def fits(remaining, minutes, free_bytes, ram_bytes, cores):
    return (remaining >= 3600 and 0 < minutes <= 420 and cores == 8
            and free_bytes >= 130_000_000_000 and ram_bytes >= 28_000_000_000)
baseline = [3600,420,130_000_000_000,28_000_000_000,8]
assert fits(*baseline)
assert fits(3600,420,168726310912,33717719040,8)  # #2 hardware with assumed quota
for i, value in enumerate([3599,421,129_999_999_999,27_999_999_999,16]):
    case = baseline.copy()
    case[i] = value
    assert not fits(*case)
assert 75+265+60+15+5 == 420 and 420*8 == 3360
print("PASS placeholder policy shape, capacity isolation and hosted budget boundaries")
