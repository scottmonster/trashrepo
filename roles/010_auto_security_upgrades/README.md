# Auto Security Upgrades Role

Configures automatic **SECURITY UPDATES ONLY** to keep systems protected without automatically upgrading all packages.

## What This Role Does

- Installs and configures automatic security update tools
- **ONLY** applies security patches automatically
- Does NOT upgrade non-security packages
- Configures email notifications for security updates
- Optionally configures automatic reboot (disabled by default)
- Cleans up unused packages and kernels

## Supported Platforms

### Fully Supported
- **Debian/Ubuntu/Pop!_OS**: Uses `unattended-upgrades`
- **Fedora/RedHat**: Uses `dnf-automatic` with `upgrade_type=security`

### Partially Supported (Todo)
- **Arch/Manjaro**: Requires custom systemd timer configuration
- **Alpine**: Requires apk-autoupdate with security filtering

## Requirements

- Root/sudo access
- Internet connectivity
- systemd (for RedHat-based systems)

## Role Variables

```yaml
# Automatic reboot after security updates (DISABLED by default)
auto_reboot: false

# Time to reboot if auto_reboot is enabled (24h format)
auto_reboot_time: '03:00'

# Email for security update notifications
security_update_email: ''

# Mail report frequency: always, only-on-error, on-change
security_mail_report: 'on-change'

# Verbose logging for security updates
security_update_verbose: false

# Remove unused dependencies after updates
remove_unused_deps: true

# Remove unused kernel packages
remove_unused_kernels: true

# DNF-specific settings
dnf_emit_via: 'motd'  # email, motd, stdio
dnf_email_from: 'root@localhost'
```

## Example Playbook

```yaml
---
- name: Enable automatic security updates
  hosts: all
  roles:
    - auto_security_upgrades
```

## Example with Email Notifications

```yaml
---
- name: Enable security updates with notifications
  hosts: production
  roles:
    - role: auto_security_upgrades
      vars:
        security_update_email: 'security@example.com'
        security_mail_report: 'always'
```

## Example with Auto-Reboot (Use with Caution!)

```yaml
---
- name: Enable security updates with automatic reboot
  hosts: test_servers
  roles:
    - role: auto_security_upgrades
      vars:
        auto_reboot: true
        auto_reboot_time: '02:00'
        security_update_email: 'admin@example.com'
```

## What Gets Updated Automatically?

### Debian/Ubuntu
Only packages from these sources:
- `${distro_codename}-security`
- Ubuntu ESM security updates (if subscribed)

### Fedora/RedHat
Only packages marked as security updates by the distribution.

### What Does NOT Get Updated
- Regular package updates
- New features
- Non-security bug fixes
- Version upgrades

## Configuration Details

### Debian/Ubuntu Configuration Files
- `/etc/apt/apt.conf.d/50unattended-upgrades` - Main configuration
- `/etc/apt/apt.conf.d/20auto-upgrades` - Enable automatic updates

### Fedora/RedHat Configuration Files
- `/etc/dnf/automatic.conf` - dnf-automatic configuration
- Managed by systemd timer: `dnf-automatic.timer`

## Automatic Reboot Behavior

When `auto_reboot: true`:
- System will reboot automatically if kernel updates require it
- Reboot happens at the time specified in `auto_reboot_time`
- **WARNING**: Use only on non-critical or properly load-balanced systems

## Email Notifications

Configure `security_update_email` to receive notifications about:
- Successfully installed security updates
- Errors during update process
- Whether a reboot is required

## Best Practices

1. **Leave auto_reboot disabled** on production systems
2. **Configure email notifications** to stay informed
3. **Test on non-production** systems first
4. **Monitor logs** regularly: `/var/log/unattended-upgrades/` (Debian)
5. **Exclude critical packages** if needed (add to blacklist)
6. **Plan for reboots** - security updates often require them

## Difference from update Role

The old `update` role handled all types of updates. This role:
- ✅ **ONLY** security updates
- ✅ Focused and safe for production
- ✅ Won't break things with feature updates
- ✅ Keeps systems secure without surprises

For full system upgrades, use:
- `upgrade_packages` - regular package updates
- `full_upgrade` - dist-upgrade with kernel

## Checking Status

### Debian/Ubuntu
```bash
# Check logs
cat /var/log/unattended-upgrades/unattended-upgrades.log

# Dry run to see what would be updated
unattended-upgrade --dry-run --debug
```

### Fedora/RedHat
```bash
# Check timer status
systemctl status dnf-automatic.timer

# Check logs
journalctl -u dnf-automatic
```

## License

MIT
