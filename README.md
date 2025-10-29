


# THIS IS BROKEN AND HAS BEEN LEFT AND NEEDS TO BE FIX BEFORE USING. I DECIDED TO JUST USE BASH FOR BOOTSTRAP AND WILL PLAY WITH ANSIBLE LATER.
- THERE IS A QYKSYS ROLE FOR RUNNING SCRIPTS BUT EVERYTHING IN THIS REPO IS BROKEN
- OTHER ROLES WERE BEING BUILT AS WELL
- IT GOT OUT OF HAND QUICK FAST AND IN A HURRY

example variables
``` yaml
# 005_access also see access/vars/examples
users:
  - name: scott
    state: present
    groups:
      - sudo
      - adm
    authorized_keys: "public_key"
    authorized_keys:
      - "public_key"
      - "another_public_key"



# 007_time_dns_identity
locale: "en_US.UTF-8"
language: "en_US.UTF-8"
timezone: "America/Chicago"



# 035_runtimes
runtimes:
  python: true | version
  node: true | version
  go: true | version
  rust: true | version
  java: true | version
  bun: true | version






```




base/                 # tiny core: facts, repo refresh, pkg cache, reboot helper 000
- not implemented

005 access/               # users, groups, sudo, sshd (hardened)
- make sure root can't login with password
- create and setup users using the users variable
- setup and configure sshd

007_time_dns_identity/    # timezone, NTP, hostname, hosts, resolv
(009 - 012)updates/              # kernel/firmware/os updates, auto-security updates
storage/              # fstab, swap, mount opts, LVM/ZFS (gates off for containers) 015
networking/           # NICs, firewall, fail2ban (skip or limit in containers) 020
security_baseline/    # selinux/apparmor, sysctl, auditd, banners 025
030 **** user_env/             # shells, dotfiles, editor, fonts, XDG
035 runtimes/             # python/node/go/rust/java toolchains (feature-flags)
containers_stack/     # docker/podman, registries, groups 040
virtualization_stack/ # libvirt/qemu/kvm, bridges, pools (skip in VMs/containers) 045
services/             # nginx,caddy,db,redis templates (composable) 050
observability/        # journald/logrotate, exporters, log shipper, alerts 060
backups/              # restic/borg + test restore 070
hardening_final/      # close temp access, ports, rotate one-time creds, MOTD 080






















