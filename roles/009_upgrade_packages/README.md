# Upgrade Packages Role

Upgrades installed packages without performing a distribution upgrade. This is equivalent to `apt update && apt upgrade` on Debian-based systems.

## What This Role Does

- Updates package cache
- Upgrades all installed packages to their latest versions
- Does NOT upgrade to new major versions
- Does NOT perform dist-upgrade
- Performs autoclean and autoremove on Debian-based systems

## Supported Platforms

- Debian/Ubuntu/Kali/Parrot/Raspbian/DietPi/Pop!_OS (apt)
- Fedora (dnf)
- Arch/Manjaro (pacman)
- Alpine (apk)

## Requirements

- Root/sudo access
- Internet connectivity

## Example Playbook

```yaml
---
- name: Upgrade packages
  hosts: all
  roles:
    - upgrade_packages
```

## When to Use

Use this role when you want to:
- Keep packages up to date with security patches
- Upgrade within the current release version
- Avoid major version upgrades that might break compatibility

For full distribution upgrades, use the `full_upgrade` role instead.

## License

MIT
