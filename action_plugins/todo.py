"""Action plugin for todo module that auto-injects Ansible context variables."""
from __future__ import annotations

from ansible.plugins.action import ActionBase


class ActionModule(ActionBase):
    """Action plugin that injects Ansible context variables into the todo module."""

    def run(self, tmp=None, task_vars=None):
        """Execute the action plugin.
        
        Automatically injects common Ansible context variables into the module args
        so they don't need to be manually passed from playbooks/roles.
        """
        if task_vars is None:
            task_vars = {}

        # Run the parent to handle basic setup
        result = super(ActionModule, self).run(tmp, task_vars)
        
        # Don't proceed if there was an error in the parent
        if result.get('skipped') or result.get('failed'):
            return result

        # Get the module args
        module_args = self._task.args.copy()

        # Auto-inject context variables (use .get() with defaults to handle missing vars)
        context_vars = {
            'playbook_dir': task_vars.get('playbook_dir', ''),
            'role_name': task_vars.get('role_name', 'unknown'),
        }
        
        # Inject context vars into module args (don't override if explicitly provided)
        for key, value in context_vars.items():
            if key not in module_args:
                module_args[key] = value

        # Execute the actual module
        result = self._execute_module(
            module_name='todo',
            module_args=module_args,
            task_vars=task_vars,
            tmp=tmp
        )

        return result
