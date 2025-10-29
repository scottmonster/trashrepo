# Runtimes Role

Installs developer runtimes based on the `runtimes` variable supplied to the role.

Supported runtimes:
- python
- node
- go
- rust
- java
- bun

Usage example:

```yaml
- hosts: all
  roles:
    - role: runtimes
      vars:
        runtimes:
          python: true
          node: '18'
          go: true
          rust: '1.70.0'
          java: '11'
          bun: true
```

Behavior:
- If `runtimes.<name>` is not defined the runtime is skipped
- If `runtimes.<name> == true` the role will install the system package or a recommended installer
- If `runtimes.<name>` is a string (version), the role will attempt to install that version or include a TODO recommending a version manager (pyenv, nvm, rustup, sdkman, etc.)

Notes:
- Installing specific versions often requires per-user install or version managers; these are complex and vary by OS. This role includes TODO tasks where manual review or a version-manager-based implementation is recommended.
- The tasks are idempotent when using system packages; version-manager installs may require additional logic.

Contributions welcome to add robust version-manager implementations for each runtime.
