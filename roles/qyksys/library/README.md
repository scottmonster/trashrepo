# get_seeds Module

An Ansible module that gathers seed scripts based on profile configuration and system information.

## Description

This module ports the functionality of `get_seeds.sh` to an Ansible module. It:
- Reads profile configuration files to determine which seeds to process
- Matches seed files based on distribution, version, and OS family
- Evaluates "when" conditions for each seed
- Returns structured data about all discovered seeds

## Parameters

| Parameter | Required | Type | Description |
|-----------|----------|------|-------------|
| `profile` | Yes | string | Profile name (looks for `<profile>.conf` in profiles directory) |
| `scripts` | No | string | Path to scripts directory (auto-detected from role's files directory if not provided) |

## Return Values

The module sets `ansible_facts.qyksys` with the following structure:

```yaml
qyksys:
  profile: "upper"
  scripts_dir: "/path/to/scripts"
  seeds:
    - file: "/path/to/seed1/seed1-pop-24.sh"
      when: "! command -v potato && false"
      when_res: false
    - file: "/path/to/seed2/seed2-pop.sh"
      when: "/path/to/seed2/when.sh"
      when_res: true
```

## Seed Matching Logic

Seeds are matched using the following priority (most specific to least specific):

1. `*{dist_id}*{version_full}*` (e.g., `*pop*24.04*`)
2. `*{version_full}*{dist_id}*` (e.g., `*24.04*pop*`)
3. `*{dist_id}*{version_major}*` (e.g., `*pop*24*`)
4. `*{version_major}*{dist_id}*` (e.g., `*24*pop*`)
5. `*{dist_id}*` (e.g., `*pop*`)

The matching checks multiple distribution IDs in order:
1. The actual distribution ID (e.g., "pop" from "Pop!_OS")
2. ID_LIKE equivalents based on OS family (e.g., "ubuntu", "debian" for Debian-family)

## When Conditions

Each seed's "when" condition is determined by:

1. **First priority**: A shell command in the top 5 lines of the seed file:
   ```bash
   # when: ! command -v some_command
   ```

2. **Second priority**: A `when.sh` script in the seed directory

The `when` condition is evaluated using the `istrue` command from the role's `bin/` directory.

## Usage Examples

### Basic Usage

```yaml
- name: Gather seeds for upper profile
  get_seeds:
    profile: upper
```

### With Custom Scripts Directory

```yaml
- name: Gather seeds with custom path
  get_seeds:
    scripts: "/custom/path/to/scripts"
    profile: production
```

### In a Role

```yaml
# roles/qyksys/tasks/main.yml
- name: Gather seeds
  get_seeds:
    scripts: "{{ role_path }}/files/scripts"
    profile: upper

- name: Show discovered seeds
  debug:
    msg: "Found {{ qyksys.seeds | length }} seeds"
```

### Using the Results

```yaml
- name: Process each seed
  debug:
    msg: "Seed: {{ item.file }}, Should run: {{ item.when_res }}"
  loop: "{{ qyksys.seeds }}"
  when: item.when_res
```

## Directory Structure

```
scripts/
├── layers/
│   └── base.conf          # Layer configuration files
├── profiles/
│   └── upper.conf         # Profile configuration files
└── seeds/
    ├── seed1/
    │   ├── seed1-pop-24.sh
    │   └── seed1-ubuntu-24.sh
    ├── seed2/
    │   ├── seed2-pop.sh
    │   └── when.sh         # Optional when script
    └── seed3/
        └── seed3-debian-13.sh
```

## Requirements

- Python >= 2.7
- `istrue` command in role's `bin/` directory
- Seed files must be executable
- Profile and layer configuration files use simple line-based format

## Notes

- The module supports check mode
- The module does not make any changes to the system
- Distribution ID is normalized (lowercase, removes everything after `!`)
- Results are cached in `ansible_facts.qyksys` for use in subsequent tasks
