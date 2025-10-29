# Firmware Upgrade Role

Updates system firmware using fwupd (Linux Vendor Firmware Service).

## What This Role Does

- Installs fwupd if not already present
- Refreshes firmware metadata from LVFS
- Checks for available firmware updates
- Applies firmware updates automatically
- Displays results of firmware updates

## Supported Platforms

- Most Linux distributions except Alpine
- Requires hardware that supports fwupd

## Requirements

- Root/sudo access
- Internet connectivity
- fwupd-compatible hardware

## Role Variables

```yaml
# Whether to automatically apply firmware updates
auto_apply_firmware: true
```

## Example Playbook

```yaml
---
- name: Upgrade firmware
  hosts: all
  roles:
    - firmware_upgrade
```

## Example with Manual Review

```yaml
---
- name: Check firmware updates only
  hosts: production
  roles:
    - role: firmware_upgrade
      vars:
        auto_apply_firmware: false
```

## Important Notes

- **Review firmware updates** before applying on production systems
- Some firmware updates require a reboot
- Firmware updates are **NOT** rolled back automatically
- Test on non-critical systems first
- Consider manual approval workflow for critical infrastructure

## What is fwupd?

fwupd is a system daemon that provides a secure way to update firmware on Linux systems. It works with the Linux Vendor Firmware Service (LVFS) to distribute firmware updates from hardware vendors.

Supported hardware includes:
- UEFI firmware
- Thunderbolt devices
- USB devices
- Network adapters
- And many more

## License

MIT
