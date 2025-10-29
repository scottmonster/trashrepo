
"""Ansible module to append unique todo items to a todo_qyksys.txt file in the project root.

This module organizes todos by role_name in a key-value format:
role_name: todo message 1, todo message 2

The todo_qyksys.txt file is always created in the git repository root.

Examples of supported usages in a playbook:

- name: Todo
  todo: dont forget to do something

- name: Todo
  todo: "dont forget to do that thing"

- name: Todo
  todo:
    - dont forget to do something else
    - and another thing

This module is idempotent: it will not add messages that already exist for a role.
"""
from __future__ import annotations

import os
import subprocess
from typing import List, Dict, Set
from collections.abc import Sequence

from ansible.module_utils.basic import AnsibleModule


def get_git_root(path: str) -> str:
    """Get the git repository root directory.
    
    Args:
        path: A path within the git repository
        
    Returns:
        The git root directory, or empty string if not in a git repo
    """
    try:
        result = subprocess.run(
            ['git', 'rev-parse', '--show-toplevel'],
            cwd=path if path else os.getcwd(),
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return ''


def normalize_items(raw) -> List[str]:
    """Normalize the incoming `todo` parameter into a list of non-empty, stripped strings.

    Accepts a str/bytes or a list (possibly containing non-strings). Preserves order and
    removes duplicates while keeping first occurrence.
    """
    items: List[str] = []
    if raw is None:
        return items
    if isinstance(raw, (str, bytes)):
        candidates = [str(raw)]
    elif isinstance(raw, Sequence) and not isinstance(raw, (str, bytes, dict)):
        # Accept any sequence-like object (this covers Ansible's tagged lists) but
        # exclude strings and mappings.
        candidates = []
        for v in raw:
            # if nested lists/tuples, flatten one level
            if isinstance(v, Sequence) and not isinstance(v, (str, bytes, dict)):
                for inner in v:
                    candidates.append(str(inner))
            else:
                candidates.append(str(v))
    else:
        # fallback: coerce to string
        candidates = [str(raw)]

    seen = set()
    for c in candidates:
        s = c.strip()
        if not s:
            continue
        if s in seen:
            continue
        seen.add(s)
        items.append(s)
    return items


def read_existing_todos(path: str) -> Dict[str, Set[str]]:
    """Read existing todos from file.
    
    File format: role_name: message1, message2, message3
    
    Returns:
        Dictionary mapping role_name to set of messages
    """
    todos = {}
    if not os.path.exists(path):
        return todos
    
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.rstrip("\n\r").strip()
                if not line or ':' not in line:
                    continue
                
                # Split on first colon
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                if not key:
                    continue
                
                # Parse comma-separated messages
                messages = set()
                if value:
                    for msg in value.split(','):
                        msg = msg.strip()
                        if msg:
                            messages.add(msg)
                
                todos[key] = messages
    except Exception:
        # If file can't be read, treat as empty
        return {}
    
    return todos


def ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def main() -> None:
    module = AnsibleModule(
        argument_spec=dict(
            todo=dict(required=False, type="raw"),
            msg=dict(required=False, type="raw"),
            role_name=dict(type="str", required=False),
            playbook_dir=dict(type="str", required=False),
        ),
        supports_check_mode=True,
    )

    params = module.params
    
    # Get role_name (key for todos)
    role_name = params.get("role_name", "unknown")
    
    # Support short-form calls (todo: "a string")
    raw_todo = params.get("todo") or params.get("msg")
    if raw_todo is None:
        raw_raw = params.get("_raw_params")
        if raw_raw:
            raw_todo = raw_raw
    
    # Get messages to add
    items = normalize_items(raw_todo)
    if not items:
        module.exit_json(changed=False, msg="no todo items provided", added=[])
    
    # Determine project root
    playbook_dir = params.get("playbook_dir", "")
    git_root = get_git_root(playbook_dir or os.getcwd())
    
    if not git_root:
        module.fail_json(msg="Could not determine git repository root. Is this a git repository?")
    
    # Todo file always in project root
    todo_path = os.path.join(git_root, "todo_qyksys.txt")
    
    # Read existing todos
    existing_todos = read_existing_todos(todo_path)
    
    # Get existing messages for this role
    existing_messages = existing_todos.get(role_name, set())
    
    # Determine which messages to add
    new_items = set(items)
    to_add = [item for item in items if item not in existing_messages]
    
    result = {
        "changed": False,
        "path": todo_path,
        "role_name": role_name,
        "requested": items,
        "existing": list(existing_messages),
        "added": []
    }
    
    if not to_add:
        module.exit_json(**result)
    
    # If check mode, report would change but don't write
    if module.check_mode:
        result["changed"] = True
        result["added"] = to_add
        module.exit_json(**result)
    
    # Update the todos
    existing_todos[role_name] = existing_messages.union(new_items)
    
    # Write the entire file
    try:
        ensure_parent_dir(todo_path)
        with open(todo_path, "w", encoding="utf-8") as fh:
            for key in sorted(existing_todos.keys()):
                messages = sorted(existing_todos[key])
                if messages:
                    fh.write(f"{key}: {', '.join(messages)}\n")
    except Exception as exc:
        module.fail_json(msg=f"failed to write todo file {todo_path}: {exc}")
    
    result["changed"] = True
    result["added"] = to_add
    module.exit_json(**result)


if __name__ == "__main__":
    main()
