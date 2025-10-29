# Full Upgrade Role

Performs a full distribution upgrade, including kernel and system packages. This is equivalent to `apt full-upgrade` on Debian-based systems.

## What This Role Does

- Updates package cache
- Performs full distribution upgrade (dist-upgrade)
- Upgrades kernel and all system packages
- May install or remove packages to satisfy dependencies
- Performs autoclean and autoremove
- Detects if system reboot is required

## Supported Platforms

- Debian/Ubuntu/Kali/Parrot/Raspbian/DietPi/Pop!_OS (apt)
- Fedora (dnf)
- Arch/Manjaro (pacman)
- Alpine (apk)

## Requirements

- Root/sudo access
- Internet connectivity
- Sufficient disk space for upgrades

## Example Playbook

```yaml
---
- name: Full system upgrade
  hosts: all
  roles:
    - full_upgrade
```

## When to Use

Use this role when you want to:
- Perform major version upgrades
- Upgrade kernel to latest available version
- Update all packages including dependencies
- Allow package installation/removal to resolve dependencies

For conservative updates that stay within the current version, use the `upgrade_packages` role instead.

## Reboot Detection

The role automatically detects when a reboot is required:
- **Debian-based**: Checks for `/var/run/reboot-required`
- **Other systems**: Compares running kernel with installed kernel versions

When a reboot is required, the `system_reboot_required` fact is set to `true` and a notification is displayed.

## Important Notes

- **Test in non-production first**: Full upgrades can introduce breaking changes
- **Review changes**: Major version upgrades may require configuration updates
- **Plan downtime**: Upgrades often require a reboot
- **Backup first**: Always backup critical data before major upgrades
- **Check compatibility**: Ensure applications are compatible with upgraded packages

## Difference from upgrade_packages

| Feature | upgrade_packages | full_upgrade |
|---------|-----------------|--------------|
| Command (Debian) | `apt upgrade` | `apt dist-upgrade` |
| Kernel updates | No | Yes |
| Remove packages | Only unused | Yes, if needed |
| Install new deps | No | Yes |
| Major versions | No | Yes |
| Risk level | Low | Medium-High |

## License

MIT
