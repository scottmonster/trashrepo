---
applyTo: '**'
---

# General Instructions
When asked a question about how to, what to, etc.:
- DO NOT write the entire function unless specifically asked to rewrite the entire function
- DO NOT provide code that has '-' and or '+' at the ends of lines



# Project Overview


We are building a collection of Ansible playbooks, roles, and modules to automate the setup and configuration of various systems and applications. This project aims to provide a standardized and efficient way to manage infrastructure using Ansible.

Require Idempotence - Running the same playbook multiple times should not change the system state after the first run. This may mean we need to declare changed_when for some tasks.

When asked to create a profile, create it at profiles/<profilename>.yml

When installing AppImages:
- user gearlever --integrate if gearleaver is available
- otherwise install AppImages into $USER/Applications and create a .desktop file in $USER/.local/share/applications

## Compatibility


Attempt to support the following:
- Debian - Independent: apt
- Kali Linux - Debian: apt
- Parrot OS - Debian: apt
- Raspbian - Debian: apt
- DietPi - Debian: apt
- Ubuntu - Debian: apt
- Pop!_OS - Ubuntu: apt
- Arch Linux - Independent: pacman
- Manjaro - Arch: pacman
- Fedora - Independent: dnf
- Alpine - Independent: apk

Always prefer solutions that are cross-platform and/or platform agnostic like: ansible.builtin.package

When provided with terminal commands or bash scripts always convert them to ansible tasks and make sure:
- They are idempotent
- They are cross-platform and/or platform agnostic

When defining a package_map variable in a <package_manager>.yml
- Only inlude the packages that are different than the default in group_vars/all.yml > packages and/or the ones provided.
- Do not wrap the package names in quotes 



## Code Standards
- We should always strive for simplicity and maintainability in all code.
  - Avoid unnecessary complexity and over-engineering.
  - Write clear and concise code that is easy to read and understand.
  - Use consistent naming conventions and formatting throughout the codebase.

- We should follow best practices for Ansible development, including:
  - Using clear and descriptive names for playbooks, roles, and tasks
  - Writing idempotent tasks to ensure consistent results
  - Organizing code into reusable roles and modules
  - Documenting code with comments and README files




