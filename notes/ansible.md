





sudo mkdir -p /var/log/ansible && sudo chown "$USER":"$USER" /var/log/ansible
ANSIBLE_LOG_PATH="/var/log/ansible/run-$(date +%F_%H%M%S).log" ansible-playbook site.yml -vvvv


ansible-playbook site.yml --list-tasks --list-tags
ansible-playbook site.yml --check --diff -vv

5) Respect (or override) redactions
Any task with no_log: true won’t show args/results in logs.
If you must see arguments (be careful!): enable display_args_to_stdout = True (commented above). Prefer using it only locally and with sanitized secrets.


4) Keep timestamps and timings
The timer / profile_tasks callbacks print wall-clock timings per task/role (to console and log), helping you spot slow steps.








Here are the idiomatic ways to run a script from Ansible, plus when to use each.

# 1) Use the `script` module (run a local file on the remote)

```yaml
- name: Run a local script on the target
  ansible.builtin.script: ./scripts/setup.sh
```

* Ansible uploads `./scripts/setup.sh` to the remote and executes it.
* Pass args:

  ```yaml
  ansible.builtin.script: ./scripts/setup.sh --flag value
  ```
* Set interpreter if the shebang isn’t usable:

  ```yaml
  ansible.builtin.script:
    cmd: ./scripts/setup.py --install
    executable: /usr/bin/python3
  ```

# 2) If the script already lives **on the remote**

```yaml
- name: Execute an existing remote script
  ansible.builtin.shell: /opt/tools/do-thing.sh --fast
  args:
    chdir: /opt/tools
    executable: /bin/bash
```

* Use `command` for no shell features:

  ```yaml
  ansible.builtin.command: /opt/tools/do-thing.sh --fast
  ```

# 3) Copy/Template then run

```yaml
- name: Upload script with variables
  ansible.builtin.template:
    src: scripts/do-thing.sh.j2
    dest: /usr/local/bin/do-thing.sh
    mode: '0755'

- name: Run it
  ansible.builtin.command: /usr/local/bin/do-thing.sh --opt
```

# 4) Control idempotence (avoid “changed” every run)

```yaml
- name: Run only if not already done
  ansible.builtin.command: /usr/local/bin/do-thing.sh
  args:
    creates: /var/lib/myapp/installed.stamp
```

or define your own conditions:

```yaml
- name: Run script but mark unchanged on no-op
  ansible.builtin.shell: /usr/local/bin/do-thing.sh --maybe
  register: run
  changed_when: "'changed' in run.stdout"
  failed_when: run.rc != 0
```

# 5) Run as another user / with env / in a dir

```yaml
- name: Run as scott with custom env
  become: true
  become_user: scott
  environment:
    HOME: /home/scott
    PATH: /home/scott/.local/bin:{{ ansible_env.PATH }}
  ansible.builtin.shell: bash -lc '/home/scott/bin/task.sh'
```

# 6) Async (don’t block) or with timeout

```yaml
- name: Fire-and-wait up to 15 min
  ansible.builtin.shell: /usr/local/bin/longjob.sh
  async: 900
  poll: 10
```

```yaml
- name: Enforce 60s timeout
  ansible.builtin.shell: /usr/local/bin/maybe-hangs.sh
  args:
    timeout: 60
```

# 7) Windows scripts (PowerShell / batch)

```yaml
- name: Run PowerShell script
  ansible.windows.win_shell: |
    & "C:\scripts\setup.ps1" -Verbose
```

```yaml
- name: Run batch file
  ansible.windows.win_command: C:\scripts\do-thing.bat
```

# 8) Last-resort `raw` (no Python on remote)

```yaml
- name: Bootstrap Python using raw shell
  ansible.builtin.raw: sudo apt-get -y install python3
```

## Good practices

* Prefer a native module when one exists (more idempotent).
* Ensure your script has a **shebang** and is **executable** (`chmod +x`), or set `executable:`.
* Make scripts **idempotent** (safe to re-run) or use `creates:/removes:` guards.
* Capture output for debugging:

  ```yaml
  register: run
  - debug: var=run.stdout_lines
  ```
* If you need shell features (pipes, redirects, `&&`), use `shell`; otherwise use `command`/`script`.

If you share your script’s location (local vs remote) and what it expects (args, env, user), I’ll give you a drop-in task tailored to it.










