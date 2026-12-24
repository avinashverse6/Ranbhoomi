# Private retrieval check · no build or source download

[Run #1](https://buildkite.com/avinash/ran-ue-private/builds/1) stopped in the private retrieval child after the public project stage. The [pinned controller](https://github.com/avinashverse6/Ranbhoomi/blob/525fcc706c2b1d7ec01dc297eaa60b76d25a3173/ci/host.py) redirects both child output streams to null and reports a single failure for CLI, credential format, API, archive and release checks. Nine seconds alone cannot identify the failure. Do not rotate the token or loosen policy based on that message.

## One optional manual diagnostic

1. Open the existing [private pipeline](https://buildkite.com/avinash/ran-ue-private) → Settings → Steps. Keep GitHub activity and all automation disabled. Preserve your current reviewed build settings privately. **Replace all steps**, do not append, with [this diagnostic YAML](buildkite-diagnose.yml). Save. No edits, new credentials or new pipeline needed.
2. Verify the pipeline remains owner-only, checkout skipped, queue linux-large, no debug tracing and no external log forwarding. Check available trial minutes before choosing to run. One step is capped at two minutes on 8 vCPUs (16 nominal vCPU-minutes plus possible overhead). No automatic or manual retry button. Do not rebuild #1.
3. Choose **New Build** in the same pipeline. Set the three fields below. No environment overrides.

Branch

```
feasibility/ue427-armv7
```

Commit

```
ac4b6a6515f4eb6a3f1a03e93b48fee0195ec14b
```

Message

```
CHECK UE ACCESS
```

4. If authorizing this short trial check, select Create Build once. Report only the single line starting with `UE_CHECK`. Do not share full logs, screenshots, identities, URLs from responses or credentials. Leave the long build disabled pending diagnosis.

## Read the result

* SECRET_DENIED means the agent reported an access denial. SECRET_UNAVAILABLE can mean absent or hidden. SECRET_CLI_FAILED means the agent returned an unclassified failure. Check the actual secret key RAN_UE_READ and the cluster. In [Agents](https://buildkite.com/avinash/agents), check the secret Access tab. Preserve the existing single AND rule. Compare the dedicated pipeline UUID, queue key linux-large, source ui, exact branch and triggering user's **Buildkite account email** privately with the saved values. The GitHub commit author is not the identity to use. The documented policy does not require an additional queue UUID when the queue key is used. Do not remove a claim or add a second rule. Check the cluster admin's audit history if available.
* SECRET_UNSET indicates an empty or placeholder value. SECRET_FORMAT indicates an unexpected single-key response. Check that the approved token was entered directly without quotes or prefixes and the CLI's secret output format is default. Never send the value. [Agent CLI](https://buildkite.com/docs/agent/cli/reference/secret) · [Access policy](https://buildkite.com/docs/pipelines/security/secrets/buildkite-secrets/access-policies)
* REPO_AUTH indicates rejected GitHub authentication. Check token status and expiration in [GitHub settings](https://github.com/settings/personal-access-tokens). REPO_FORBIDDEN, REPO_SSO or REPO_NOT_FOUND can indicate policy, membership, approval or repository visibility restrictions. GitHub can mask private resources with 404. Confirm the approved owner and selected repository, Contents read and mandatory Metadata read. Never request broader access.
* REF, TAG and COMMIT identify the exact [reference](https://docs.github.com/en/rest/git/refs), annotated tag or commit check. RELEASE identifies the [official release](https://github.com/EpicGames/UnrealEngine/releases/tag/4.27.2-release). RELEASE_TARGET indicates the release metadata's explicit full target differs from the peeled commit. MANIFEST checks the unique corrected Commit.gitdeps.xml listing. ASSET requests [JSON metadata only](https://docs.github.com/en/rest/releases/assets). A stage suffix NOT_FOUND means missing or inaccessible, FORBIDDEN means refused, RATE_LIMIT means rate limiting, and REDIRECT means a redirect was rejected without forwarding credentials. Unexpected schema, transport and timeout failures are reported without response text.
* METADATA_OK confirms the metadata path only. It does not test Build.version, binary download redirects, manifest bytes, archive integrity, Android tools or compilation. Do not repeat the full build solely because this check passed.

The diagnostic does not follow redirects, fetch raw files, request binary assets, install software, run project code, print exceptions or upload artifacts. Test with `python3 -B ci/test_diagnose.py` using PyYAML. Tests intercept subprocess and HTTPS calls and compare the entire output against fixed codes.
