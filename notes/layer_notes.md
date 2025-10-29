



I am trying to move to a layered approach while automating setup of different machines and environments. here is a list of things ive curated. using these list please generate a sane task list. use mark down in the format:

LAYERS
  1) Layer one name
    - [ ] layer one task one
    - [ ] layer one task two
      - [ ] layer one task two sub task
      - [ ] layer one task two sub task
  2) layer two name



- SYSTEM SETUP
  - Shared (all machines)
  - Time: ensure correct timezone, time sync service enabled, and clock is accurate
  - Locale: set language, locale, and keyboard layout
  - Host identity: set hostname, update hosts file, configure unique machine ID
  - Users: create primary user, set secure passwords, configure groups and sudo access
  - SSH: generate/import keys; configure client settings; disable password auth if using keys
  - Networking: verify interfaces, DNS, and routing; set static or DHCP as needed
  - Updates: apply all system updates; configure automatic security updates if desired
  - Filesystem: check disk layout and mount points; enable required filesystems; set fstab entries
  - Logs: ensure system logging is running; set log rotation; verify journal persistence
  - Power management: configure suspend/hibernate behavior and lid switch (laptops/desktops)
  - Hardware: verify drivers, firmware, audio, graphics, printers, touchpad/keyboard
  - Security baseline: configure firewall rules; set minimal open services; review default permissions
  - Backups: define backup scope, schedule, destination, and test a restore
  - Monitoring: enable basic health checks (disk, memory, CPU); set alerts if possible
  - Shell/environment: set default shell preferences, prompt, aliases, and PATH
  - Editor and tools: set default editor and basic CLI ergonomics
  - Temporary files: configure cleanup policies for temp/cache directories
  - Swap: verify presence/size; configure swappiness as appropriate
  - Boot configuration: verify bootloader settings; set default boot target
  - Services: disable unneeded services; enable required ones; set start order
  - Accessibility: configure accessibility options if needed
  - Privacy: review telemetry and crash reporting settings
  - Documentation: store system notes (purpose, IPs, credentials storage location, procedures)
  - Display and audio: configure resolution, scaling, multiple monitors, and sound profiles
  - Input: set keyboard shortcuts, key repeat rates, touchpad gestures, and mouse settings
  - Desktop session: configure theme, fonts, dark mode, and window manager preferences
  - Accounts: sign into personal accounts (email, calendar, cloud storage) and sync settings
  - Browser: set homepage, extensions, privacy/security preferences, and default search
  - Password manager: install/setup and import vault; enable browser integration
  - File syncing: set up home directory sync/backup strategy
  - Media and peripherals: configure webcams, headsets, printers, and scanners
  - Power and battery: set power profiles, battery thresholds, and performance tuning
  - Notifications: tune notification settings and do-not-disturb schedules
  - Development environment: set up language runtimes, package managers, and IDE/editor configs
  - Containers/VMs: configure container/VM runtime preferences and images
  - Accessibility and ergonomics: configure night light, color profiles, and key remapping
  - Security: enable screen lock, auto-lock timers, and full-disk encryption unlock policies
  - Remote access: configure remote desktop/remote shell policies as needed
  - Backups and snapshots: schedule user-data backups; verify restore of personal files
  - Media keys and hotkeys: map volume/brightness and custom shortcuts
  - Sharing services: review/disable personal file sharing on untrusted networks
  - Network identity: set static addressing or reserved DHCP; configure reverse DNS if needed
  - SSH hardening: key-based auth, limited users/groups, and rate limiting; disable root login if policy dictates
  - Time: ensure NTP/chrony with reliable sources; verify skew alarms
  - Storage: design layout (system, data, logs); set up RAID/LVM/ZFS as appropriate; test SMART/health
  - Filesystem options: set mount options (noexec,nodev,nosuid where appropriate); enable quotas if needed
  - Service accounts: create least-privilege users for services and automation
  - Secrets management: set up retrieval of secrets (environment variables, files, or external manager)
  - Configuration management: enroll node into CM system; set desired state baseline
  - Security policies: configure firewall, mandatory access controls if applicable, and audit policies
  - Update policy: set maintenance windows, reboot behavior, and staged rollouts
  - Logging and metrics: ship logs to central store; enable metrics exporter and alerting
  - Backups: implement and test data and configuration backups; document RPO/RTO
  - Startup and recovery: verify services enablement and ordering; test reboots and recovery procedure
  - Resource limits: set ulimits, cgroups, and service-level constraints
  - Scheduled tasks: define timers/cron jobs; ensure persistence across reboots
  - Compliance: apply baseline benchmarks and document exceptions
  - Access control: enforce least privilege, group-based access, and session recording if required
  - Application runtime: prepare directories, permissions, and environment for workloads
  - High availability: configure clustering, failover IPs, and health checks if applicable
  - Documentation and runbooks: record network info, roles, escalation, and recovery steps








- 1) Preflight & inventory sanity
  - Verify OS family/version, CPU/arch, virtualization, disk layout, network reachability.
  - Why: Fail fast if unsupported (saves time and prevents partial config).
- 2) Access hardening & control plane
  - Create admin user(s), SSH keys, sudoers; lock down root login.
  - Why: Secure the door before making big changes.
- 3) Time, locale, hostname, DNS
  - Set timezone, NTP (chrony/systemd-timesyncd), locale, hostname, `/etc/hosts`, resolver.
  - Why: Consistent timestamps/logs; TLS and package repos often depend on correct time/DNS.
- 4) Package manager baseline
  - Configure mirrors, repos, GPG keys; update package index; install base tools (curl, git, unzip, lsb-release, etc.).
  - Why: Everything downstream uses the package layer.
- 5) Kernel/firmware & critical OS updates
  - Apply updates that may require reboot (kernel, firmware, glibc).
  - Trigger reboot handler and resume.
  - Why: Get on a known-good kernel before drivers/containers.
- 6) Storage & filesystems (if applicable)
  - Partitioning/LVM/ZFS, mounts, `fstab`, swap, `tmpfiles.d` policies.
  - Why: Layout must be stable before you place data/config.
- 7) Networking & firewall
  - NIC config (systemd-networkd/NetworkManager), firewall (ufw/nftables/firewalld), fail2ban.
  - Why: Avoid locking yourself out; set policy before services start.
- 8) Security baseline
  - AppArmor/SELinux mode, auditd, unattended-upgrades/dnf-automatic/pacman-hooks, login banners, sysctl hardening.
  - Why: Platform-wide posture early prevents holes in later steps.
- 9) Users’ environment
  - XDG dirs, dotfiles, shells (bash/zsh), editors, terminal (wezterm/kitty), fonts.
  - Use `become_user` and `HOME=%h` so ownership stays correct.
  - Why: Dev UX and scripts rely on predictable env.
- 10) Language runtimes & build tools (as needed)
  - Python (pipx), Node (fnm/n), Go, Rust, Java; package integrations.
  - Why: App/tool installs depend on these.
- 11) Containers/VM stack (optional)
  - Docker/Podman, libvirt/qemu, KVM groups, images, registries.
  - Why: Platform for workloads before workloads.
- 12) Service frameworks & common services
  - Databases, message brokers, Nginx/Caddy, systemd user services, timers.
  - Why: Provide infra targets for app deploys.
- 13) Applications
  - Install and configure apps (desktop/server), systemd units, health checks.
  - Why: Build on a stable base so app steps are minimal and fast.
- 14) Observability & backups
  - Journald tuning, logrotate, node_exporter/telegraf, metrics/log shipping, backup agents (restic/borg); **test a restore**.
  - Why: You want visibility and a way back before declaring success.
- 15) Final hardening & housekeeping
  - Close temp access, ensure only intended ports open, verify sudoers, rotate one-time creds, set MOTD.
  - Emit a machine-readable **“bootstrap complete”** fact/state.





---

## 🧩 LAYERS

### 1) Preflight & Inventory

* [] Verify OS family and version
* [] Detect CPU architecture and virtualization support
* [] Inspect disk layout and free space
* [] Test network reachability and DNS resolution
* [] Confirm minimum RAM and CPU requirements
* [] Abort early if unsupported configuration detected

---

### 2) Access & Control Plane

* [] Create administrative user(s)
* [] Configure SSH keys (generate/import)
* [] Harden SSH (disable password auth, root login, etc.)
* [] Configure sudoers for least privilege
* [] Verify login and sudo escalation works
* [] Lock down or disable default accounts

---

### 3) Core System Setup

* [] Set system timezone and verify accuracy

  * [] Enable and validate time sync (NTP/chrony)
* [] Configure locale, language, and keyboard layout
* [] Set hostname and update `/etc/hosts`
* [] Ensure unique machine ID
* [] Apply all system updates and reboot if needed
* [] Configure automatic security updates
* [] Install baseline tools (`curl`, `git`, `unzip`, `lsb-release`, etc.)
* [] Verify package manager sources and GPG keys

---

### 4) Storage & Filesystems

* [] Inspect partitions, LVM, or ZFS setup
* [] Define and mount data/log/storage directories
* [] Update `/etc/fstab` for persistence
* [] Configure swap and adjust swappiness
* [] Apply filesystem options (`noexec`, `nodev`, `nosuid` where applicable)
* [] Set tmpfiles and cleanup policies
* [] Verify SMART health and run fsck check
* [] Test read/write throughput

---

### 5) Networking & Identity

* [] Configure network interfaces (static/DHCP)
* [] Validate DNS, routing, and gateway
* [] Configure firewall (ufw/nftables/firewalld)
* [] Test inbound and outbound connectivity
* [] Define host aliases and reverse DNS if needed
* [] Configure VPN or VLAN tagging if applicable

---

### 6) Security Baseline

* [] Enable and configure AppArmor/SELinux
* [] Apply sysctl hardening (network, kernel, memory)
* [] Configure firewall default-deny rules
* [] Install and enable `fail2ban` or equivalent
* [] Enable auditd and security logging
* [] Set login banners and MOTD
* [] Disable unnecessary services
* [] Configure unattended-upgrades or equivalent

---

### 7) Users & Environments

* [] Create primary user account
* [] Configure default shell, aliases, and PATH
* [] Setup dotfiles and XDG base directories
* [] Set editor preferences and terminal profile
* [] Install fonts and accessibility options
* [] Set keyboard repeat, touchpad gestures, and shortcuts

---

### 8) Runtime & Language Stack

* [] Install language runtimes

  * [] Python (pipx/pipenv/venv)
  * [] Node (fnm/nvm/n)
  * [] Go / Rust / Java if applicable
* [] Set up global and project-level package managers
* [] Configure environment variables
* [] Validate toolchain versions

---

### 9) Containers & Virtualization

* [] Install Docker or Podman runtime
* [] Configure user/group access to container socket
* [] Setup libvirt/qemu/KVM for virtualization
* [] Test base images and template provisioning
* [] Pull standard images for workloads
* [] Configure network bridges and storage pools

---

### 10) Services & Frameworks

* [] Install and configure web servers (Nginx/Caddy/Apache)
* [] Set up databases (PostgreSQL, MySQL, etc.)
* [] Configure caching (Redis, Memcached)
* [] Enable systemd units and define dependencies
* [] Create service users with minimal privileges
* [] Verify health and startup ordering

---

### 11) Applications & Workloads

* [] Install desktop or server applications
* [] Apply configuration and secrets injection
* [] Register systemd service or user service
* [] Validate app startup and dependencies
* [] Apply updates or migrations
* [] Test app endpoints or interfaces

---

### 12) Observability & Backups

* [] Configure journald persistence and rotation
* [] Enable log shipping (e.g., rsyslog, fluentbit)
* [] Install metrics exporter (node_exporter, telegraf)
* [] Integrate with alerting system
* [] Set up backup targets and schedules
* [] Test restore from backup
* [] Record backup policies (RPO/RTO)

---

### 13) Final Hardening & Compliance

* [] Verify all services have correct ownership and permissions
* [] Close temporary access (provisioning users, SSH keys)
* [] Rotate sensitive credentials and tokens
* [] Validate only required ports are open
* [] Apply compliance benchmarks (CIS/STIG/etc.)
* [] Capture final audit logs and export baseline state
* [] Emit `bootstrap_complete` flag or artifact

---

### 14) Documentation & Runbooks

* [] Store system purpose, hostname, IPs, and credentials location
* [] Record installed packages and version list
* [] Include recovery, escalation, and contact info
* [] Document backup and restore procedure
* [] Archive bootstrap logs and configuration state

---



Awesome goal. Here’s a clean, scalable way to structure your Ansible repo so you can compose the same “building blocks” into **profiles** for bare-metal, VMs, and containers—without duplicating logic.

# Project layout (copy-paste)

```text
ansible/
├─ inventories/
│  ├─ prod/
│  │  ├─ hosts.ini
│  │  └─ group_vars/
│  │     ├─ all.yml
│  │     ├─ bare_metal.yml
│  │     ├─ vm.yml
│  │     └─ container.yml
│  └─ lab/… (same pattern)
├─ playbooks/
│  ├─ site.yml
│  ├─ profile-bare-metal.yml
│  ├─ profile-vm.yml
│  ├─ profile-container.yml
│  ├─ profile-workstation.yml
│  └─ adhoc-*.yml
├─ roles/
│  ├─ base/                 # tiny core: facts, repo refresh, pkg cache, reboot helper
│  ├─ access/               # users, groups, sudo, sshd (hardened)
│  ├─ time_dns_identity/    # timezone, NTP, hostname, hosts, resolv
│  ├─ updates/              # kernel/firmware/os updates, auto-security updates
│  ├─ storage/              # fstab, swap, mount opts, LVM/ZFS (gates off for containers)
│  ├─ networking/           # NICs, firewall, fail2ban (skip or limit in containers)
│  ├─ security_baseline/    # selinux/apparmor, sysctl, auditd, banners
│  ├─ user_env/             # shells, dotfiles, editor, fonts, XDG
│  ├─ runtimes/             # python/node/go/rust/java toolchains (feature-flags)
│  ├─ containers_stack/     # docker/podman, registries, groups
│  ├─ virtualization_stack/ # libvirt/qemu/kvm, bridges, pools (skip in VMs/containers)
│  ├─ services/             # nginx,caddy,db,redis templates (composable)
│  ├─ observability/        # journald/logrotate, exporters, log shipper, alerts
│  ├─ backups/              # restic/borg + test restore
│  └─ hardening_final/      # close temp access, ports, rotate one-time creds, MOTD
├─ roles_profile/           # "use-roles" (meta/composition)
│  ├─ target_bare_metal/
│  │  └─ tasks/main.yml     # include_role: base, access, … storage, virt_stack, …
│  ├─ target_vm/
│  ├─ target_container/
│  ├─ use_devbox/           # dev tools + user_env + runtimes + containers_stack
│  ├─ use_server_min/       # headless minimal server
│  └─ use_workstation/      # desktop session, media/peripherals (optional role)
├─ filter_plugins/          # small helpers
├─ group_vars/
│  └─ all.yml               # repo-wide defaults (safe, minimal)
└─ ansible.cfg
```

# Role taxonomy (small, single-purpose, composable)

* **Foundations**: `base`, `access`, `time_dns_identity`, `updates`
* **Platform**: `storage`, `networking`, `security_baseline`
* **Userland**: `user_env`, `runtimes`
* **Workload platforms**: `containers_stack`, `virtualization_stack`
* **Services**: `services` (templated, sub-includes by feature flags)
* **Ops**: `observability`, `backups`, `hardening_final`

Each role:

* Has **defaults/main.yml** with feature flags (off by default).
* Uses clear **tags** (e.g., `tags: [storage]`) and idempotent tasks.
* Guards with facts for targets that **can’t** support a step (e.g., skip kernel/sysctl in containers).

# Profiles (“use roles”) via composition

Use **roles_profile/** as thin wrappers that include the building blocks for a scenario. Example:

```yaml
# roles_profile/target_bare_metal/tasks/main.yml
- { import_role: { name: base } }
- { import_role: { name: access } }
- { import_role: { name: time_dns_identity } }
- { import_role: { name: updates } }
- { import_role: { name: storage } }
- { import_role: { name: networking } }
- { import_role: { name: security_baseline } }
- { import_role: { name: virtualization_stack }, when: not ansible_virtualization_role|default('') in ['guest','container'] }
- { import_role: { name: containers_stack }, when: enable_containers|default(false) }
- { import_role: { name: observability } }
- { import_role: { name: backups }, when: enable_backups|default(true) }
- { import_role: { name: hardening_final } }
```

```yaml
# roles_profile/target_vm/tasks/main.yml
- { import_role: { name: base } }
- { import_role: { name: access } }
- { import_role: { name: time_dns_identity } }
- { import_role: { name: updates } }
- { import_role: { name: storage }, when: not ansible_virtualization_type|default('') in ['docker','containerd','podman'] }
- { import_role: { name: networking } }
- { import_role: { name: security_baseline } }
- { import_role: { name: containers_stack }, when: enable_containers|default(true) }
- { import_role: { name: observability } }
- { import_role: { name: backups }, when: enable_backups|default(true) }
- { import_role: { name: hardening_final } }
```

```yaml
# roles_profile/target_container/tasks/main.yml
- { import_role: { name: base } }
- { import_role: { name: access }, when: ansible_connection != 'docker' }   # often N/A
- { import_role: { name: time_dns_identity }, when: false }                 # usually N/A
- { import_role: { name: updates }, when: false }                           # container images are immutable
- { import_role: { name: storage }, when: false }
- { import_role: { name: networking }, when: false }
- { import_role: { name: security_baseline }, when: false }                 # sysctl/selinux not inside
- { import_role: { name: user_env }, when: enable_user_env|default(false) }
- { import_role: { name: runtimes }, when: enable_runtimes|default(false) }
- { import_role: { name: services }, when: enable_services|default(false) }
# Observability/backups typically handled by host or sidecars
```

And **“use profiles”** for function sets:

```yaml
# roles_profile/use_server_min/tasks/main.yml
- { import_role: { name: containers_stack }, when: enable_containers|default(false) }
- { import_role: { name: services } }
- { import_role: { name: observability } }
- { import_role: { name: backups } }
```

```yaml
# roles_profile/use_devbox/tasks/main.yml
- { import_role: { name: user_env } }
- { import_role: { name: runtimes } }
- { import_role: { name: containers_stack }, when: enable_containers|default(true) }
```

# Playbooks: one per profile, plus site

```yaml
# playbooks/site.yml
- hosts: all
  gather_facts: true
  any_errors_fatal: true
  roles:
    - role: roles_profile/target_bare_metal
      when: "'bare_metal' in group_names or (ansible_virtualization_role|default('') not in ['guest','container'])"
    - role: roles_profile/target_vm
      when: "'vm' in group_names or ansible_virtualization_role|default('') == 'guest'"
    - role: roles_profile/target_container
      when: "'container' in group_names or ansible_virtualization_role|default('') == 'container'"

# Optional additive “use” profiles by host/group vars:
- hosts: devboxes
  roles: [ roles_profile/use_devbox ]

- hosts: servers_min
  roles: [ roles_profile/use_server_min ]
```

Or keep smaller explicit playbooks:

```yaml
# playbooks/profile-bare-metal.yml
- hosts: bare_metal
  roles: [ roles_profile/target_bare_metal ]

# playbooks/profile-vm.yml
- hosts: vm
  roles: [ roles_profile/target_vm ]

# playbooks/profile-container.yml
- hosts: containers
  roles: [ roles_profile/target_container ]
```

# Inventory & group_vars

**Inventory example**

```ini
# inventories/lab/hosts.ini
[bare_metal]
bm-01 ansible_host=10.0.0.11
bm-02 ansible_host=10.0.0.12

[vm]
vm-01 ansible_host=10.0.1.21
vm-02 ansible_host=10.0.1.22

[containers]
ctr-01 ansible_connection=docker
ctr-02 ansible_connection=podman

[devboxes]
bm-02
vm-02

[servers_min]
bm-01
vm-01
```

**Group variables (feature flags + policy)**

```yaml
# inventories/lab/group_vars/all.yml
enable_containers: false
enable_backups: true
packages_baseline:
  - curl
  - git
  - unzip
ntp_impl: auto      # auto|chrony|systemd-timesyncd
firewall_impl: auto # auto|ufw|firewalld|nftables

# inventories/lab/group_vars/bare_metal.yml
enable_containers: true
enable_virt_stack: true
storage_layout: lvm
mount_options_hardening: [noexec,nodev,nosuid]

# inventories/lab/group_vars/vm.yml
enable_containers: true
enable_virt_stack: false
storage_layout: simple

# inventories/lab/group_vars/container.yml
enable_containers: false
enable_backups: false
```

# Smart fact-gating (copy snippets)

Use these guards inside roles to keep them portable:

```yaml
# Skip systemd-dependent tasks in containers
when: not (ansible_virtualization_role|default('') == 'container' or ansible_connection in ['docker','podman'])

# Run only on bare-metal (not hypervisor guest or container)
when: ansible_virtualization_role|default('') not in ['guest','container']

# OS family switch
when: ansible_os_family in ['Debian','RedHat','Archlinux']

# Package manager switch
vars:
  pkg: "{{ 'apt' if ansible_facts.pkg_mgr == 'apt' else ('dnf' if ansible_facts.pkg_mgr in ['dnf','yum'] else 'pacman') }}"
```

# Role defaults pattern (feature flags, safe by default)

```yaml
# roles/runtimes/defaults/main.yml
runtimes_enable_python: true
runtimes_enable_node: true
runtimes_enable_go: false
runtimes_enable_rust: false
python_manage_with: pipx   # or system
node_manager: fnm          # or n, nvm
```

```yaml
# roles/runtimes/tasks/main.yml
- include_tasks: python.yml
  when: runtimes_enable_python
- include_tasks: node.yml
  when: runtimes_enable_node
- include_tasks: go.yml
  when: runtimes_enable_go
- include_tasks: rust.yml
  when: runtimes_enable_rust
```

# Tags you’ll actually use

* Layered: `preflight, access, time, updates, storage, net, security, user, runtimes, containers, virt, services, obs, backups, hardening`
* Cross-cutting: `reboot_ok, risky, destructive`
* Troubleshooting: `-t access,user` to iterate quickly.

# Reboot & resume pattern

Create a tiny helper role (`base`) with a handler:

```yaml
# roles/base/handlers/main.yml
- name: reboot if needed
  reboot:
    msg: "Reboot requested by handler"
    reboot_timeout: 900
  listen: reboot_required

# roles/updates/tasks/main.yml
- name: apply updates
  package: { name: "*", state: latest }
  notify: reboot_required

- name: wait for host
  wait_for_connection:
    timeout: 300
```

# Services pattern (composable)

```yaml
# roles/services/defaults/main.yml
services_enable_nginx: false
services_enable_postgres: false
services_enable_redis: false

# roles/services/tasks/main.yml
- include_tasks: nginx.yml  when: services_enable_nginx
- include_tasks: postgres.yml when: services_enable_postgres
- include_tasks: redis.yml    when: services_enable_redis
```

# Container targets

* In inventory: `ansible_connection=docker` (or `podman`).
* Avoid systemd-dependent tasks. Use file/templating/config only.
* For “build images”, consider making a **separate Dockerfile** and use Ansible for **runtime config** inside the container only when you must.

# Testing

* **Molecule** for roles (`molecule/` with docker driver) to validate idempotence and converge.
* **Check mode** in CI for `roles_profile/*` to catch obvious mistakes:

  ```bash
  ansible-playbook playbooks/profile-vm.yml -i inventories/lab -C
  ```
* Use `serial: 1` and `strategy: free` for safe rollouts.

---

## TL;DR

1. Keep **roles small and atomic** (base, access, storage, …).
2. Build **profiles** in `roles_profile/` that **compose** those roles for bare-metal, VM, and container.
3. Turn features on via **group_vars** flags.
4. Use **fact-gating** to auto-adapt to hardware/VM/container constraints.
5. Provide **playbooks per profile** plus a generic `site.yml` that routes by groups/facts.



---

Great question. In this setup, **“meta/composition”** (the `roles_profile/` folder) means **thin roles whose only job is to *compose* other roles** into a reusable profile. They don’t manage files/templates of their own; they just orchestrate **which atomic roles run, in what order, and under what conditions**.

### Why use “composition roles”?

* **Reusability:** Build once (e.g., `use_devbox`, `target_vm`) and apply to many hosts/groups.
* **Single source of truth for order:** Keep the dependency/ordering logic in one place.
* **Conditional control:** Turn blocks on/off via `when:` clauses and feature flags.
* **Tagging at the profile level:** Run subsets quickly (`-t use_devbox`).

---

## What a composition role looks like

```
roles_profile/
├─ target_bare_metal/
│  ├─ defaults/main.yml      # optional: feature flags / policy defaults
│  └─ tasks/main.yml         # includes the real roles in order
├─ target_vm/
│  └─ tasks/main.yml
├─ target_container/
│  └─ tasks/main.yml
├─ use_devbox/
│  └─ tasks/main.yml
└─ use_server_min/
   └─ tasks/main.yml
```

**Example: `roles_profile/target_vm/tasks/main.yml`**

```yaml
- import_role: { name: base }

- import_role: { name: access }

- import_role: { name: time_dns_identity }

- import_role: { name: updates }

- import_role: { name: storage }
  when: ansible_virtualization_role|default('') != 'container'

- import_role: { name: networking }

- import_role: { name: security_baseline }

- import_role: { name: containers_stack }
  when: enable_containers|default(true)

- import_role: { name: observability }

- import_role: { name: backups }
  when: enable_backups|default(true)

- import_role: { name: hardening_final }
```

**Example: `roles_profile/use_devbox/tasks/main.yml`**

```yaml
- import_role: { name: user_env }
- import_role: { name: runtimes }
- import_role: { name: containers_stack }
  when: enable_containers|default(true)
```

You can also put **defaults** here to centralize behavior for the profile:

**`roles_profile/use_devbox/defaults/main.yml`**

```yaml
enable_containers: true
runtimes_enable_python: true
runtimes_enable_node: true
runtimes_enable_go: false
```

---

## How it differs from `meta/main.yml` role dependencies

Ansible has **role dependencies** via `roles/<role>/meta/main.yml`, e.g.:

```yaml
# roles/services/meta/main.yml
dependencies:
  - { role: base }
  - { role: networking }
```

**Pros of `meta/dependencies`:**

* Automatic inclusion; simple when dependencies are always required.

**Cons:**

* Hard to **conditionally** include (no `when` on dependencies).
* Hard to **control order** across many roles when each embeds its own deps.
* Can create **hidden dependency chains** and circular deps.

**Pros of composition roles (`roles_profile/*`):**

* Clear **ordering** in one file.
* Easy **conditionals** and **feature flags** (`when:`).
* Easy to **tag** at the profile level.

**Recommendation:** Keep **atomic roles dependency-free** (or minimal), and use **composition roles** to assemble them.

---

## How you call a composition role in playbooks

```yaml
# playbooks/profile-vm.yml
- hosts: vm
  gather_facts: true
  roles:
    - roles_profile/target_vm

# Additive “use” profile on top
- hosts: devboxes
  roles:
    - roles_profile/use_devbox
```

---

## Tagging pattern you’ll like

Inside the composition role, tag the whole import for quick iteration:

```yaml
- import_role: { name: access }
  tags: [use_vm, access]

- import_role: { name: networking }
  tags: [use_vm, net]
```

Then:

```bash
ansible-playbook playbooks/profile-vm.yml -t net
```

---

## TL;DR

* `roles_profile/` holds **composition roles** = small “meta” orchestrators.
* They **don’t implement** config; they **assemble** atomic roles with ordering, conditionals, and tags.
* Prefer composition roles over `meta/dependencies` for flexibility and clarity.

















































