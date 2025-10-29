#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (c) 2025, Scott
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: is_command
short_description: Check if a command exists in PATH
description:
  - Checks if a command exists in the current user's PATH
  - If not found and running with elevated privileges, searches other users' PATHs
  - Supports Linux/Unix and Windows systems
version_added: "1.0.0"
options:
  _raw_params:
    description:
      - The command name to search for (positional parameter)
    required: false
    type: str
  name:
    description:
      - The command name to search for
    required: false
    type: str
    aliases: [cmd, command]
author:
  - Scott
'''

EXAMPLES = r'''
# Free-form syntax
- name: Check if gearlever exists
  is_command: gearlever
  register: gearlever_result

# Traditional syntax
- name: Check if gearlever exists
  is_command:
    name: gearlever
  register: gearlever_result

- name: Show result
  ansible.builtin.debug:
    msg: "Found at {{ gearlever_result.path }}"
  when: gearlever_result.found
'''

RETURN = r'''
found:
  description: Whether the command was found
  type: bool
  returned: always
  sample: true
path:
  description: Full path to the command if found
  type: str
  returned: when found
  sample: /usr/local/bin/gearlever
checked_as_user:
  description: Username whose PATH contained the command (if different from current user)
  type: str
  returned: when found in another user's PATH
  sample: scott
searched_users:
  description: List of users whose PATHs were searched
  type: list
  returned: when running with elevated privileges
  sample: ['root', 'scott', 'alice']
msg:
  description: Status message
  type: str
  returned: always
  sample: Command found in current PATH
'''

from ansible.module_utils.basic import AnsibleModule
import os
import pwd
import subprocess
import platform


def is_elevated():
    """Check if running with elevated privileges"""
    return os.geteuid() == 0


def get_command_path(command, user=None, sudo=False):
    """
    Get the full path of a command
    
    Args:
        command: Command name to search for
        user: Username to check PATH as (None for current user)
        sudo: Whether to use sudo when checking as another user
    
    Returns:
        Full path if found, None otherwise
    """
    try:
        if user and sudo:
            # Run as specific user with their environment
            result = subprocess.run(
                ['sudo', '-u', user, '-i', 'which', command],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        else:
            # Check current user's PATH using which command
            result = subprocess.run(
                ['which', command],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError, PermissionError):
        pass
    
    return None


def get_system_users():
    """
    Get list of regular (non-system) users
    
    Returns:
        List of usernames
    """
    users = []
    
    try:
        # Get all users from /etc/passwd
        for user in pwd.getpwall():
            username = user.pw_name
            uid = user.pw_uid
            homedir = user.pw_dir
            shell = user.pw_shell
            
            # Skip system users (UID < 1000 on most Linux systems)
            # Skip users without a valid home directory
            # Skip users with nologin/false shells
            if uid < 1000:
                continue
            if not homedir or homedir in ['/nonexistent', '/dev/null', '/']:
                continue
            if shell and ('nologin' in shell or 'false' in shell):
                continue
            
            users.append(username)
    except Exception:
        pass
    
    return users


def search_other_users(command):
    """
    Search for command in other users' PATHs
    
    Args:
        command: Command name to search for
    
    Returns:
        Tuple of (path, username, searched_users) or (None, None, searched_users)
    """
    users = get_system_users()
    
    # Try current user first (might be different from effective user)
    current_user = os.environ.get('SUDO_USER') or os.environ.get('USER')
    if current_user and current_user in users:
        # Move current user to front of list
        users.remove(current_user)
        users.insert(0, current_user)
    
    for user in users:
        path = get_command_path(command, user=user, sudo=True)
        if path:
            return path, user, users
    
    return None, None, users


def run_module():
    """Main module execution"""
    module_args = dict(
        _raw_params=dict(type='str', required=False),
        name=dict(type='str', required=False, aliases=['cmd', 'command'])
    )
    
    result = dict(
        changed=False,
        found=False,
        msg=''
    )
    
    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
        mutually_exclusive=[['_raw_params', 'name']],
        required_one_of=[['_raw_params', 'name']]
    )
    
    # Get command from either free-form or name parameter
    command = module.params.get('_raw_params') or module.params.get('name')
    raw = (module.params.get('_raw_params') or '').strip()
    named = (module.params.get('name') or '').strip()
    command = (raw or named)
    if ' ' in command:
        command = command.split()[0]  # only the binary name
    if not command:
        module.fail_json(msg='Command name is required')
    
    # if not command:
    #     module.fail_json(msg='Command name is required')
    
    # First, check current PATH
    path = get_command_path(command)
    if path:
        result['found'] = True
        result['path'] = path
        result['msg'] = 'Command found in current PATH'
        module.exit_json(**result)
    
    # If not found and we have elevated privileges, search other users
    if is_elevated():
        path, user, searched_users = search_other_users(command)
        result['searched_users'] = searched_users
        
        if path:
            result['found'] = True
            result['path'] = path
            result['checked_as_user'] = user
            result['msg'] = f'Command found in {user}\'s PATH'
            module.exit_json(**result)
        else:
            result['msg'] = f'Command not found (searched {len(searched_users)} user(s))'
            module.exit_json(**result)
    else:
        # Not elevated, can't check other users
        result['msg'] = 'Command not found in current PATH'
        module.exit_json(**result)


def main():
    module_args = dict(
    _raw_params=dict(type='str', required=False),
    name=dict(type='str', required=False, aliases=['cmd', 'command'])
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
        mutually_exclusive=[['_raw_params', 'name']],
        required_one_of=[['_raw_params', 'name']]
    )
    
    # Get command from either free-form or name parameter
    command = module.params.get('_raw_params') or module.params.get('name')
    raw = (module.params.get('_raw_params') or '').strip()
    named = (module.params.get('name') or '').strip()
    command = (raw or named)
    if ' ' in command:
        command = command.split()[0]  # only the binary name
    if not command:
        module.fail_json(msg='Command name is required')
    run_module()


if __name__ == '__main__':
    main()
