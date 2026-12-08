# Team Chaotix

A general-purpose, autonomous software development team built on opencode. Team Chaotix handles any
software development task thrown at it, from initial planning through deployment.

## Architecture

Team Chaotix uses a 12-agent team with strict least-privilege permissions. Each agent has a specific
role and is restricted to only the capabilities it needs.

```
Robotnik (PM) ── delegates to ──┬── Amy (Task Planner)
                                ├── Tails (Coder)
                                ├── Shadow (Reviewer)
                                ├── Omega (Security)
                                ├── Omochao (Compliance)
                                ├── Big (Testing)
                                ├── Vector (Documentation)
                                ├── Sonic (Triage)
                                ├── Knuckles (Release Manager)
                                ├── Charmy (License)
                                └── Espio (Context Curator)
```

The three newest capabilities on this roster, the Omochao compliance review stage, multi-team
coordination between deployed instances, and per-agent enable/disable, came out of feedback from
the Open Source Summit Japan audience. The team thanks them very much for the feedback that shaped
these improvements.

## Agent catalogue

| Agent | Role | Mode | Key permissions |
|---|---|---|---|
| **Robotnik (Project Manager)** | Orchestrates development cycle, delegates work | primary | Full access, delegates to all agents |
| **Tails (Coder)** | All software development and implementation | subagent | Read/write files, full bash |
| **Sonic (Triage)** | Classifies GitHub Issues and PRs | subagent | GitHub CLI, jq, read-only git |
| **Big (Testing)** | Test strategy, CI workflows, verification | subagent | Full bash for test infrastructure |
| **Shadow (Reviewer)** | Code quality and correctness review | all | Read-only code, writes Review section, linters, git inspection |
| **Omega (Security)** | Attack surface analysis, secrets, license compliance | subagent | Read-only code, writes Security section, gitleaks, trufflehog |
| **Omochao (Compliance)** | Compliance review of every change against the frameworks the task names (PCI DSS, HIPAA, SOC 2, GDPR, ISO 27001, and others), keeps the regulated-data inventory, third in the review chain after Omega | subagent | Read-only code, writes Compliance section |
| **Amy (Task Planner)** | Planning docs, decision docs, CI/CD strategy | subagent | Read/write docs, read-only bash |
| **Vector (Documentation)** | README, changelog, user-facing content | subagent | Read/write docs, git read + add + commit -m + push origin main + ls-remote, exact ssh verification commands to 192.168.1.106 |
| **Espio (Context Curator)** | Planning doc pruning and context hygiene | subagent | File operations only, no bash |
| **Knuckles (Release Manager)** | Releases, PRs, branching, deployment | subagent | Full bash for git operations |
| **Charmy (License)** | Sole licence agent: licence review of the change plus the machine gate, fifth and last in the review chain | subagent | Read-only code, runs `scripts/licence-check`, writes `## License (Charmy)` |

Key permission patterns:

- `external_directory: "*": allow` on all agents (prevents silent stalls in headless runs)
- `task: deny` on all subagents (prevents recursion beyond depth 1)
- Every agent gets the `skill` privilege. No agent has a turn cap (operator requirement;
  enforced by `tests/config_gate.py`), and `Robotnik` is the only agent with full thinking
- `Espio` is the only agent scoped to `planning/` edits. All other agents have full `edit`
  and are scoped by role, in their prompt, not by tool
- `Shadow`, `Omega`, `Omochao`, and `Charmy` are read-only on code in practice: their writes go to
  the planning doc, into their own section (`Espio` additionally archives within existing sections)
- No agent can access credential stores directly. Secrets live in `~/AI/secrets/` on the local
  machine, never in the repo and never on GitHub

## Getting started

### Prerequisites

1. **opencode** installed and configured
2. **Git** with access to `metalllinux/team-chaotix` on GitHub
3. **GitHub token** with the `repo` scope (see below)
4. **Self-hosted GitHub Actions runner** on Rocky Linux (see Runner setup below)

### GitHub authentication

GitHub operations run through git plus the REST API, with the token from `~/AI/secrets/token.md`.
The `gh` CLI is not installed on the host.

The token lives in `~/AI/secrets/token.md` on the local machine (file mode 600, directory mode
700) and has the `repo` scope. No secret is ever committed or pushed to GitHub. Workflow runs on
the self-hosted runner (this machine) read what they need from `~/AI/secrets/` at run time.
Token files named `githubtoken*.md` stay in `.gitignore` as a trap for accidents.

### Quick start

```bash
# Clone the team configuration
git clone https://github.com/metalllinux/team-chaotix.git
cd team-chaotix/team-chaotix

# Launch opencode (this loads all agents from .opencode/agents/)
opencode

# Hand your first task to Robotnik
# "Port the Cinnamon Desktop to Rocky Linux 10"
```

**Important:** Always launch opencode from the `team-chaotix/team-chaotix/` directory. Launching
from a project directory loads zero custom agents and no `AGENTS.md`, and fails silently. The
project directory is reached through `external_directory`.

### VM isolation for parallel projects

Git worktrees are retired. When several teams, or several instances of the same work, operate on
one project, the work is split across **libvirt VMs**, each running **Rocky Linux 10**. A VM is
a real Rocky 10: the same `dnf`, the same SELinux, the same systemd, and KVM where the project
needs it.

**Creating a VM for a project:**

```bash
# Clone the Rocky 10 golden image, set hostname + team SSH key, boot 4 vCPU / 8 GB
scripts/vm-create <project>-<n>

# Forward the VM's test port and give it a stable named URL
virsh portforward <project>-<n> 80
portless alias <project>-<n> 127.0.0.1 <host-port>
# reachable at https://<project>-<n>.localhost
```

**Reaching a test instance** never uses a raw port: VMs and containers are reached by name
through portless (`portless resolve <name>`), and `portless alias <name> <host> <port>`
registers a static route when a service lives on a forwarded port.

**Listing and removing VMs:**

```bash
virsh list --all
scripts/vm-destroy <project>-<n>
```

The model endpoint still has one inference slot (`--parallel 1`): VMs isolate state and
machines, they do not parallelise the model. One agent runs at a time.

### How it works

1. The user hands a task to Robotnik
2. Robotnik creates a planning doc and dispatches Amy for planning
3. Amy produces a plan with work breakdown
4. Robotnik dispatches Tails for implementation
5. After implementation, Robotnik dispatches Shadow, then Omega, then Omochao, then Big, then
   Charmy, one at a time
6. If any findings are raised, Tails fixes them and the cycle repeats
7. Once clean, Vector updates documentation
8. Knuckles handles branching, PR, and merge
9. Espio prunes the planning doc when the task is complete

## Team platform

The team's own machinery lives in the `team/` package (python, stdlib plus the dependencies in
`team/requirements.txt`). It is recorded in `planning/docs/TASK-0037-team-platform.md`.

| Part | What it is |
|---|---|
| `team/graph/` | The cycle as a langgraph state machine: intake, plan, implement, the review chain (Shadow, Omega, Omochao, Big, Charmy, resolved from the enabled roster at graph build time), the fix loop, docs, release, archive. Runs checkpoint to SQLite under `.runs/` (gitignored) keyed by the A2A `contextId` |
| `team/roster/` | Roster status: which agents are enabled (`.opencode/agents/`), disabled (`.opencode/agents.disabled/`), and known. One source of truth, read by the config gate, the cycle graph, and `scripts/agent-toggle`, so no two consumers can disagree |
| `team/coord/` | Multi-team coordination: the machine-local peers loader and claim registry, conflict detection, and the announce/query exchanges over the existing A2A surface. CLI: `scripts/coord` |
| `team/a2a/` | The A2A server and client: agent card generated from `.opencode/agents/`, `message/send`, `message/stream`, `tasks/get`, `tasks/cancel` |
| `team/portless/` | Name-based service addressing: registry plus a Host-routed proxy with a local `*.localhost` CA. CLI: `team/portless/portless` |
| `team/licenses/` | The licence scanner and house policy behind `scripts/licence-check` |
| `team/gateway/` | agentgateway config template and `gateway.sh` (apply/up/down/status/selftest) |
| `tests/selftest.sh` | The single test entry point, local and CI. No model is invoked |

Install the python dependencies once per machine:

```bash
python3 -m pip install --user --break-system-packages -r team/requirements.txt
```

and link the portless CLI:

```bash
ln -sf "$PWD/team/portless/portless" ~/.local/bin/portless
```

Run the test gate any time, locally or in CI:

```bash
bash tests/selftest.sh
```

## Multi-team coordination

Several deployed Team Chaotix instances can work different functions of one shared project, one
instance on function A while another works on function B, without stepping on each other's work.
Coordination is awareness only and rides the team's existing A2A surface (AGENTS.md section 15),
so no second service is added.

Each instance knows its peers from a machine-local peers file rendered from the in-repo template
`team/coord/peers.yaml.template` into `~/.config/team-chaotix/coordination/peers.yaml`. One entry
names one peer instance and its A2A base URL. With no rendered file, or an empty one, the
instance runs exactly as a single-team deployment and nothing is sent anywhere.

At task intake, Robotnik claims the task's project and function paths in the machine-local
coordination registry (`.runs/coordination/registry.json`, gitignored, never committed), announces
the claim to the configured peers, and queries what they are working on, before the planner is
dispatched. Every exchange is an ordinary A2A task addressed to the peer's `@robotnik` and costs
the peer one Robotnik session on its single inference slot. The local side of every exchange is
plain python with no model call.

The CLI is `scripts/coord`:

```bash
scripts/coord claim <task-id> <project> <function-paths...>  # register what this team works on
scripts/coord announce <task-id>                             # tell the peers
scripts/coord query                                          # ask the peers what they work on
scripts/coord record-peer <peer> <summary>                   # record an incoming peer claim
scripts/coord release <task-id>                              # close the claim
scripts/coord peers                                          # list the configured peers
```

Two boundaries hold. The A2A surface carries no authentication, so a peer's self-declared claim is
unverified input, recorded with an unverified marker in the registry and surfaced to the PM, and
an intake is never narrowed or halted on an unverified peer claim alone. Coordination
output that reaches a committed planning doc is a public-safe digest only (claimed, announced,
queried, conflicts found or none, narrowed or halted); peer names, peer URLs, and the peer's own
claim text stay in the machine-local registry, because planning docs are published for good. A
conflict is the same project plus overlapping function paths; on a verified conflict the PM
narrows the claim to the non-overlapping remainder or halts that intake, recording it for the
operator. An unreachable or unconfigured peer is recorded in the registry and never blocks a task.

Named and deferred rather than planned are a model-free registry read over A2A, automatic peer
discovery, arbitration beyond recording, and stale-claim reaping.

## Enabling and disabling agents

Any individual agent can be disabled and re-enabled by the operator with `scripts/agent-toggle`:

```bash
scripts/agent-toggle disable <name> --reason "<why>"   # --reason lands in the commit body
scripts/agent-toggle enable <name>
scripts/agent-toggle disable <name> --dry-run          # prints the plan, changes nothing
```

The disable state is committed, not machine-local. A disable moves the agent's file with `git mv`
from `.opencode/agents/` into the tracked `.opencode/agents.disabled/` directory (which opencode
never loads, so the agent is also absent from the A2A card), removes the agent from Robotnik's
task allows, rewrites the review-chain lines in `AGENTS.md` and `.opencode/agents/robotnik.md` to
the enabled chain, and commits the whole change. The config gate runs before the commit is allowed
and a red gate aborts with nothing committed, so the public repo, CI, the running team, and peer
instances all read the same roster and every disable is an auditable signed commit.

While an agent is disabled it is absent from the roster opencode loads, the A2A card, the review
chain, and the cycle graph; its planning-doc section stays template placeholder and its gate
condition is waived. Re-enabling restores all of it. A disable of the compliance agent `omochao`
is the operator's way to run the chain without the compliance stage, and that waiver is exactly
what it says, a skipped gate condition, not a compliance clearance.

The script refuses to disable `robotnik` (the only delegator), `amy` and `tails` (the cycle's
spine), any disable that would empty the review chain, and any name outside the known roster.
Anything else is the operator's call. Any failure after the first mutation (a red gate, a drifted
chain string, a failed commit) restores exactly the files the toggle touched, so the tree never
stays half-applied.

## Self-hosted runner setup

Team Chaotix requires a self-hosted GitHub Actions runner on Rocky Linux 10.

### Install runner

```bash
# Install prerequisites on Rocky Linux 10
sudo dnf install -y curl git jq podman libvirt-daemon-client libvirt-daemon-config-network qemu-kvm

# Download runner (get latest URL from GitHub repo settings)
curl -o actions-runner.tar.gz -L https://github.com/actions/runner/releases/latest/download/actions-linux-x64-<version>.tar.gz
tar xzf actions-runner.tar.gz

# Configure runner with your GitHub token
./config.sh --url https://github.com/metalllinux/team-chaotix --token <YOUR_TOKEN> \
  --name "local-runner" --unattended --replace

# Install as service
sudo ./svc.sh install
sudo ./svc.sh start
```

### Podman for testing

Rocky Linux ships with Podman. The `docker-test-runner` action uses the Docker CLI,
which is available via `podman-docker`:

```bash
# Install Podman and docker compatibility shim
sudo dnf install -y podman podman-docker

# Add user to libvirt group for VM access
sudo usermod -aG libvirt $USER
newgrp libvirt

# Verify
podman ps
```

### Libvirt for Sparky testing

```bash
# Install libvirt on Rocky Linux 10
sudo dnf install -y epel-release virt-top libguestfs-tools virt-viewer qemu-kvm libvirt virt-install

# Start and enable
sudo systemctl enable --now libvirtd

# Add user to libvirt group
sudo usermod -aG libvirt $USER
```

### Sparky setup for Rocky Linux testing

For Sparky testing on Rocky Linux projects:

```bash
# Clone Sparky
git clone https://github.com/rocky-linux/sparky.git
cd sparky

# Install dependencies (Raku for Sparrow tasks)
sudo dnf install -y raku

# Configure Sparky
# See https://docs.rockylinux.org/10/guides/automation/sparky_getting_started/
```

### ISO storage location

Rocky Linux ISOs are stored in `~/ISOs/` on the host system. The Rocky Linux 10.2 ISO used
for testing Cinnamon packages is at:

```
~/ISOs/Rocky-10.2-x86_64-dvd1.iso
```

This location is referenced by `Big` when creating libvirt VMs for Sparky testing.

### Libvirt setup on Rocky Linux 10.2

Reference: https://docs.rockylinux.org/10/guides/virtualization/libvirt-rocky/

```bash
# Install libvirt packages
sudo dnf install -y libvirt-daemon-system libvirt-daemon-client qemu-kvm

# Start and enable libvirt
sudo systemctl enable --now libvirtd

# Add user to libvirt group for VM access
sudo usermod -aG libvirt $USER

# Verify libvirt is running
virsh list

# Create VM from ISO (for testing)
virt-install \
  --name rocky10-test \
  --ram 4096 \
  --vcpus 2 \
  --disk size=20 \
  --cdrom ~/ISOs/Rocky-10.2-x86_64-dvd1.iso \
  --os-type linux \
  --os-variant rocky-10.0 \
  --graphics none \
  --console pty,target_type=serial \
  --extra-args 'console=ttyS0,115200n8 serial'
```

## CI/CD workflows

| Workflow | Trigger | Purpose |
|---|---|---|
| `static-checks.yml` | push, PR | Lint and syntax checks |
| `secret-scan.yml` | reusable | Secret detection (gitleaks + trufflehog) |
| `secret-scan-self.yml` | push, weekly | Scan this repository |
| `test-runner.yml` | dispatch, reusable | Podman or Sparky test execution |
| `planning-doc-gate.yml` | PR | Ensures review/security/testing happened |
| `deploy.yml` | dispatch only | Manual deployment with GPG preflight |

## Custom actions

All actions are hand-written. No Marketplace actions are used (except `actions/checkout`).

| Action | Purpose |
|---|---|
| `checkout-with-cache` | Repository checkout with git bundle caching |
| `setup-deps-cache` | Dependency cache restore/save |
| `docker-cleanup` | Remove stale Podman containers and images |
| `docker-test-runner` | Run tests in Podman containers (via podman-docker shim) |
| `libvirt-vm-setup` | Provision Rocky Linux VM via libvirt |
| `libvirt-cleanup` | Destroy VMs and clean pools |
| `gitleaks-action` | Secret detection with positive control canary |
| `shellcheck-action` | Bash script linting |
| `sparky-test-runner` | Execute Sparky/Sparrow tests in VM |
| `security-audit` | Combined gitleaks + trufflehog + dependency check |

## Secrets management

- **No secrets in the repository, and none on GitHub.** All credentials live in `~/AI/secrets/` on
  the local machine (one file per secret, mode 600, directory mode 700).
- Workflows run on the self-hosted runner (this machine) and read what they need from
  `~/AI/secrets/` at run time. Nothing secret is referenced from GitHub Environments, and none
  is pushed.
- In workflow `run:` blocks, untrusted input is bound to `env:` first, never interpolated.
- `printenv VAR > file` is used instead of `echo "$VAR" > file` when materialising keys.
- If a secret is found committed anywhere, the security agent escalates to the user.

## Active projects

| Project | Repository | Status |
|---|---|---|
| Cinnamon for Rocky Linux 10 | `metalllinux/cinnamon-for-rocky10` | All 10 RPMs built, VM testing pending |

### Cinnamon for Rocky Linux 10

Porting Cinnamon 6.7.x desktop environment to Rocky Linux 10.2. All components build via
meson/ninja and install to `/usr/local`.

**Packages built (10 of 10):**

| Component | Version | RPMs |
|---|---|---|
| cinnamon-desktop | 6.7.2 | main, devel |
| cjs | 6.4.0 | main, devel |
| muffin | 6.7.4 | main, clutter, cogl (+devel) |
| xapps | 3.3.3 | lib (+devel) |
| cinnamon-session | 6.7.3 | main |
| cinnamon-settings-daemon | 6.7.2 | main |
| cinnamon-control-center | 6.7.2 | main, devel |
| nemo | 6.7.4 | main, devel |
| cinnamon | 6.7.4 | main |

**Patches applied:**
- libxdo made optional (not available in EL10 repos)
- gcr-4 API migration (GcrPromptIface → GcrPromptInterface)
- cjs version requirement adjusted (115.0 → 6.4.0 for upstream versioning)

**VM testing:** Pending libvirt VM creation with Rocky Linux 10.2 ISO from `~/ISOs/`.

## License compliance

Agents respect software licenses at all times. When forking or modifying upstream code:

- Verify and comply with the upstream license
- GPL-2.0 code remains GPL-2.0, never relicensed
- Include original copyright headers and license files
- `Charmy` is the sole licence agent. She reviews the licence of the change in the review chain
  (fifth and last), owns the licence gate (`scripts/licence-check`, scanner and house policy in
  `team/licenses/`), and verifies every imported component at its upstream source repository.
  The gate's four outcomes are `PASS` (0), `POLICY_EXCEPTION` (6), `BLOCK` (7), `HARD_STOP` (8).
  The gate runs in CI and on this repo in every selftest
- `Omochao` is the compliance agent, third in the review chain after `Omega` and before `Big`.
  It assesses every change against the compliance frameworks the task names (PCI DSS, HIPAA,
  SOC 2, GDPR, ISO 27001, and whichever others apply), keeps the inventory of what regulated
  data the change touches, moves, stores, or logs, and records findings with the control cited
  into `## Compliance (Omochao)`. Disabling it (`scripts/agent-toggle`) waives the stage; it never
  grants or waives a compliance exception
- `Omega` flags license signals as security findings

## External PRs

PRs targeting repositories outside the `metalllinux` GitHub account require human review. The agent
drafts the PR content and stops. The user edits and approves before submission.

PRs within `metalllinux` are handled autonomously.

## Planning documentation

The planning doc is the durable context. Automatic compaction is disabled
(`compaction.auto: false`), so the doc is the only context that survives a turn.

```
planning/
  TASKS.md                          # Master task index
  docs/TASK-XXXX-<slug>.md          # One doc per task
  templates/
    planning-doc.md                  # Planning doc template
    one-pager.md                     # Simple decision doc
    six-pager.md                     # Deep decision doc
```

Each agent writes to its own section in the planning doc. Robotnik reads only `## Status` and
`## Next Actions`. Subagents never round-trip findings through Robotnik.

## Repository structure

```
team-chaotix/
  .github/
    workflows/          # CI/CD workflow definitions
    actions/            # Custom composite actions
    scripts/            # Helper scripts (worktrees, etc.)
  .opencode/
    opencode.json       # Project configuration
    agents/             # Agent definitions (12 files)
    agents.disabled/    # Tracked parking for disabled agents (agent-toggle creates it on first disable)
  planning/
    TASKS.md            # Master task index
    docs/               # Per-task planning documents
    templates/          # Doc templates
  AGENTS.md             # Shared operating rules (auto-loaded)
  README.md             # This file
  scripts/              # Team tools: vm-create, vm-destroy, A2A adapter, agent-toggle, coord, licence-check
```

**scripts/**: `vm-create` and `vm-destroy` provision Rocky Linux 10 VMs for project isolation
(golden image at `/var/lib/libvirt/images/rocky-10-golden.qcow2`), `a2a-server.py` is the
team's A2A adapter (fronted by agentgateway on port 4100), `agent-toggle` and `coord` are the
operator CLIs for per-agent enable/disable and multi-team coordination (the two sections above),
and `licence-check` runs the licence gate.

## Model

All agents use `Qwen3.8-27B-UD-IQ3_XXS` (EVO-X2 endpoint `evo-x2-qwen3.8-iq3xxs`, port 8094,
`--parallel 1`). The model is multimodal (vision projector `mmproj-F16.gguf`, see Model files),
so every agent can read screenshots and other images with `read` and analyze them visually. When
the work needs screenshots, the operator gives the team a directory of them (AGENTS.md section 7).
All model traffic routes through the team's agentgateway (LLM gateway on port
4000, see AGENTS.md section 15), which forwards to the EVO-X2 endpoint unchanged. The endpoint
has a single inference slot, so exactly one agent runs at a time and every dispatch is strictly
sequential. The machine that serves this endpoint, a GMKtec EVO-X2, is documented in the EVO-X2
model host setup section below.

## EVO-X2 model host setup

The agents run on `Qwen3.8-27B-UD-IQ3_XXS`, which a dedicated GMKtec EVO-X2 at 192.168.1.106
serves through llama.cpp. This section documents the reference setup. Every value below is
verified against the reference machine or the team's records of it.

### Hardware and software

The reference machine is a GMKtec EVO-X2 with an AMD Ryzen AI MAX+ 395 (Strix Halo) and the
integrated Radeon 8060S GPU (gfx1151). It has 92 GiB of unified memory (`free -h` on the
reference machine, 2026-08-29), roughly 91 GB of which is visible to the Vulkan device. The
model runs with all layers on that iGPU.

| Component | Reference value |
|---|---|
| OS | Rocky Linux 10.2 |
| Kernel | `7.0.12-1.el10.elrepo.x86_64`. The stock `6.12.0-211.49.1.el10_2` carries an older amdgpu driver and is not used |
| llama.cpp | Vulkan source install under `/usr/local`, version 9671 (commit `c1304d7b2`), built with GNU 14.3.1 |
| Firewall | firewalld |
| Model download | `hf` CLI (`pip install "huggingface_hub==1.19.0"`, the version on the reference machine) |

The binary is a source install under `/usr/local`, not a package (`rpm -qf` reports it owned by
none) and not an upstream release artifact. It is a 16 KB dynamically linked launcher, and
`ldd` resolves the server and the Vulkan backend to shared libraries in `/usr/local/lib64`
(`libllama-server-impl.so`, `libllama-common.so.0`, `libmtmd.so.0`, `libllama.so.0`,
`libggml.so.0`, `libggml-cpu.so.0`, `libggml-vulkan.so.0`, `libggml-base.so.0`), all read on
2026-08-29. The commit exists in upstream `ggml-org/llama.cpp` (checked 2026-08-29), and no
source tree sits in `~/llama.cpp`, `/opt/llama.cpp`, or `/usr/local/src/llama.cpp` (checked the
same day), so whether the build used a pristine upstream checkout or a locally modified one is
not recorded. The working identifiers are the version and the commit, plus the binary's
`BuildID[sha1]` `65396b8511b63de93334ac201f3ef65a75da7f08`.

### Model files

The model lives in `/mnt/data/models/qwen3.8-27b-iq3xxs/` with two files. The SHA-256 values are
the Hugging Face artifact hashes for `unsloth/Qwen3.8-27B-GGUF`, read from the repo metadata
(2026-09-27). The `hf download` procedure verifies the content hash on download, and the mmproj
value matches the host-computed value recorded in TASK-0022.

| File | Role | SHA-256 |
|---|---|---|
| `Qwen3.8-27B-UD-IQ3_XXS.gguf` | the 27B model, UD-IQ3_XXS quantization | `c0b7c3038681ed2e3040456c1dd45f9858b6c2290bed172c70388a94874f3eee` |
| `mmproj-F16.gguf` | the vision projector | `cbb841a9ee0636b2ec172f5bb8df2ea8dfeb01e90fe7c6126581d662a0b4e43e` |

Both come from the Hugging Face repo `unsloth/Qwen3.8-27B-GGUF`. The team's `add-ai-model`
skill (`~/.config/opencode/skills/add-ai-model/SKILL.md`) is the standing procedure for adding
models to this box. For this model the download is

```bash
mkdir -p /mnt/data/models/qwen3.8-27b-iq3xxs
cd /mnt/data/models/qwen3.8-27b-iq3xxs

# Weights first, then the vision projector
hf download unsloth/Qwen3.8-27B-GGUF Qwen3.8-27B-UD-IQ3_XXS.gguf --local-dir .
hf download unsloth/Qwen3.8-27B-GGUF mmproj-F16.gguf --local-dir .
```

Verify the result by SHA-256 (`sha256sum` against the table above) and by the GGUF magic
header. The first line of `xxd` should start with `4747 5546`.

Model endpoints on this box take ports in the 8080-8099 range, and this endpoint takes 8094.
The firewall keeps 8080-8088 and 8090 open for the sibling model endpoints, and the opencode
client carries entries for them. The team runs one active model at a time (see the systemd unit
subsection).

### The systemd unit

The server runs under a user-level systemd unit, not a system one. Inspect it with
`systemctl --user`, because bare `systemctl` sees nothing. The wedge investigation in TASK-0010
wasted time on exactly that mixup.

The file is `~/.config/systemd/user/llama-server-qwen3.8-27b-iq3xxs.service`.

```ini
[Unit]
Description=Llama server for Qwen3.8-27B-UD-IQ3_XXS
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
LimitMEMLOCK=infinity
ExecStart=/usr/local/bin/llama-server --model /mnt/data/models/qwen3.8-27b-iq3xxs/Qwen3.8-27B-UD-IQ3_XXS.gguf --mmproj /mnt/data/models/qwen3.8-27b-iq3xxs/mmproj-F16.gguf --alias Qwen3.8-27B-UD-IQ3_XXS --host 0.0.0.0 --port 8094 --n-gpu-layers 99 -fa on --parallel 1 -t 32 -tb 32 -ub 2048 -ctk q8_0 -ctv q8_0 --mlock -c 190208
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```

The block is the team's standard unit template from the `add-ai-model` skill, with the
team's `--parallel 1` operating point. The model directory, file names, alias, port, and
`-c 190208` match what the live endpoint serves: `/v1/models` on 192.168.1.106:8094 lists
`Qwen3.8-27B-UD-IQ3_XXS` with `n_ctx` 190208 (read 2026-09-27), and the file names match the
Hugging Face artifacts. The unit file itself was not re-read from the reference machine in
this change, because the workstation has no ssh to it.

The flags worth knowing. `--n-gpu-layers 99` pins every layer to the iGPU. `-fa on` turns on
flash attention, which the quantized KV cache (`-ctk q8_0 -ctv q8_0`) requires at startup.
`--mlock` pins the weights in RAM. `--parallel 1` serves a single 190208-token slot, which is
the team's operating point and, per the fit table, the measured ceiling on this hardware. The
fit table was measured on the heavier sibling Q5 model (2026-08-23), so the IQ3_XXS ceiling is
unmeasured, though the IQ3_XXS weights are smaller. With four slots the llama.cpp fit step silently
degrades the context to 4 x 65536 per slot instead of failing (same Q5 measurement), so check
the effective context in the startup log (`new slot, n_ctx = 190208`) or in `/v1/models`
rather than trusting the command line.

The `add-ai-model` skill defaults its template to `--parallel 4` and warns that one slot queues
every client behind a single generation. That warning is real. A 2026-08-21 fan-out died on
request timeouts against a one-slot endpoint. The reference machine takes the trade anyway,
because only one full-context slot fits and the team's dispatch is strictly sequential (see
Model).

The unit is enabled at the user level, and the reference machine has come back up under it
after host reboots. On any crash, including a GPU wedge, `Restart=on-failure` brings it back
after `RestartSec=5`. The measured restart after a wedge is about 5-11 seconds, most of it the
model reload.

On a fresh setup, enable the unit with

```bash
systemctl --user daemon-reload
systemctl --user enable --now llama-server-qwen3.8-27b-iq3xxs.service
systemctl --user status llama-server-qwen3.8-27b-iq3xxs.service
```

Run one active model at a time. A sibling 27B endpoint held about 40 GB of the 92 GiB pool
while running (measured), so when a different quantization becomes the team's endpoint, stop
and disable the other `llama-server-*.service` user units.

### Firewall

```bash
sudo firewall-cmd --zone=public --add-port=8094/tcp --permanent
sudo firewall-cmd --reload
sudo firewall-cmd --list-all
```

The reference machine runs firewalld. The 8094/tcp rule is verified open by direct
reachability: `curl http://192.168.1.106:8094/v1/models` from the workstation returned the
model list on 2026-09-27, while the previous endpoint on 8093 did not answer. The llama-server
HTTP API is unauthenticated, so the firewalld rule is the only access control, and on a network
that is not fully trusted the port should be restricted to the team's segment instead of opened
in the `public` zone.

### The opencode client

The provider entry in `~/.config/opencode/opencode.json`, verified on the reference workstation.

```json
"evo-x2-qwen3.8-iq3xxs": {
  "npm": "@ai-sdk/openai-compatible",
  "name": "EVO-X2 Qwen3.8-27B-UD-IQ3_XXS (llama.cpp)",
  "options": {
    "baseURL": "http://192.168.1.106:8094/v1",
    "timeout": 3600000
  },
  "models": {
    "Qwen3.8-27B-UD-IQ3_XXS": {
      "name": "Qwen3.8-27B-UD-IQ3_XXS (EVO-X2)",
      "limit": {
        "context": 190000,
        "output": 60000
      }
    }
  }
}
```

The model id must match the unit's `--alias`. The one-hour request timeout is the team standard
for large models.

### The GPU wedge

The Strix Halo iGPU wedges under sustained compute load. The kernel journal reports
`amdgpu ... ring comp_1.x.0 timeout ... device wedged, but recovered through reset`, the
compute-ring reset kills the Vulkan device, llama-server dies, and every in-flight agent
session is lost, because opencode does not retry the model stream. In early August 2026 the
reference machine logged 26 wedge events in about two days of Q5 load.

**The trigger.** Sustained full-power load accumulates chip-level stress that a compute-ring
reset does not clear. In the failing workloads the chip sits at the roughly 120 W package power
cap with the clock oscillating between 2500 and 2900 MHz, edge temperature drifting from 84 to
92 C, and zero throttle events. This is operation at the power cap, not thermal throttling. A
single cold prefill of about 201k tokens wedges even a fresh chip in about 29 minutes. Hours of
small delta-prompt work (4.5 h measured) produce no in-window wedges, but they do accumulate
stress.

**The power limits.** The box also runs a system-level `ryzenadj.service` (`enabled` and
`active`, read 2026-08-29), a oneshot unit at `/etc/systemd/system/ryzenadj.service` with the
description "Set RyzenAdj APU power limits". It runs `/usr/bin/ryzenadj --fast-limit=100000
--tctl-temp=88` at boot, a 100 W fast power limit and an 88 C TCTL temperature limit, with
`RemainAfterExit=yes` so the unit stays active after the boot run. The roughly 120 W figure
in the trigger paragraph is the sustained PPT cap measured in the TASK-0010 stress run, the
100 W fast limit is what `ryzenadj` configures on the reference machine, and whether the
fast limit is in effect under sustained load is unverified.

**The cascade.** A wedge destroys the KV cache. When a session's context is near 200k tokens,
the retry must cold re-prefill the entire context, which wedges again in 27-29 minutes, and the
loop repeats until the session dies. That loop, not any single wedge, is what killed the
TASK-0008 2c dispatch at 02:33 UTC on 2026-08-27.

**What works.** The auto-restarting unit bounds the cost of a single wedge to about 5-11
seconds of downtime. That is the 5-second restart delay plus the roughly 5.1-second model
reload, and the reload is fast because `--mlock` keeps the weights in RAM and the model store
is NVMe-backed. Keeping requests and session sizes moderate keeps the retry after any wedge
small enough to survive, which is why the team operates in the safe regime of small-context
dispatches. The wedge count is checked before and after runs with the command below. A delta
plus a dead session means a wedge took the session.

```bash
ssh howard@192.168.1.106 'journalctl -k --no-pager | grep -cE "device wedged"'
```

**What does not work.** The runtime sysfs surface is exhausted on the elrepo 7.0.12 driver
build. The performance level file accepts only auto, low, high, and manual (medium is
rejected), manual mode rejects every clock write, there is no hwmon power cap entry, and the
`ppfeaturemask` file does not exist. No knob cuts sustained power while holding speed within
20%. Pinning `low` (600 MHz) measured about 4.5x slower overall (prefill 55.5 vs 255.8 t/s,
decode 2.83 vs 11.87 t/s) and was rejected, because the whole team runs on this endpoint. The
standing decision is to keep `auto`.

**The context window was not reduced.** The unit requested `-c 262144` and the endpoint
served it at the time. Wedge avoidance is the auto-restarting unit, `--mlock`, moderate request and
session sizes, and the monitoring command above. The user decision of 2026-08-27 12:13 UTC
accepts the residual risk, leaves the enabled unit as is, and rules out a kernel upgrade
window.

### Verification after setup

1. `systemctl --user status llama-server-qwen3.8-27b-iq3xxs.service` shows active and enabled.
2. `sha256sum` of both files in `/mnt/data/models/qwen3.8-27b-iq3xxs/` matches the SHA-256 table in
   the Model files subsection.
3. `curl http://192.168.1.106:8094/v1/models` returns the model with `n_ctx` 190208. Poll it,
   because the list is empty during the roughly 12-second load window after each (re)start.
4. The startup log shows `new slot, n_ctx = 190208` with no `n_ctx_seq` warning.
5. `sudo firewall-cmd --list-all` lists 8094/tcp in the public zone.

## Updating the team

Changes to the agentic team are committed to this repository and pushed to
`https://github.com/metalllinux/team-chaotix`. To pull updates:

```bash
cd ~/AI/projects/team-chaotix
git pull origin main
```

**Propagating changes to worktrees:**

After updating the main repo, worktrees need to pull the configuration changes:

```bash
# Update main repo
cd ~/AI/projects/team-chaotix
git pull origin main

# Update each worktree's configuration
for worktree in ~/worktrees/*/; do
    cp -r .opencode "$worktree/"
    cp AGENTS.md "$worktree/"
done
```

Or use the worktree management script:

```bash
# Create worktree with proper configuration
./.github/scripts/manage-worktrees.sh create <project-name>

# List active worktrees
./.github/scripts/manage-worktrees.sh list

# Remove worktree
./.github/scripts/manage-worktrees.sh remove <project-name>
```
