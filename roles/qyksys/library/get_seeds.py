#!/usr/bin/python

# Copyright: (c) 2025, Scott
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: get_seeds

short_description: Gather seed scripts based on profile and system information

version_added: "1.0.0"

description:
    - This module gathers seed scripts based on a profile configuration
    - It matches seeds based on distribution, version, and OS family
    - Each seed has an associated "when" condition that determines if it should run
    - Results are stored in qyksys.seeds fact

options:
    profile:
        description:
            - Profile name to use for gathering seeds
            - This will look for <profile>.conf in the profiles directory
        type: str
        required: true
    scripts:
        description:
            - Path to the scripts directory
            - If not provided, will look in the role's files directory
        type: str
        required: false

author:
    - Scott

requirements:
    - python >= 2.7

notes:
    - This module supports check mode
    - This module does not make any changes to the system
    - Results are stored in ansible_facts.qyksys.seeds
'''

EXAMPLES = r'''
# Basic usage with profile
- name: Get seeds for upper profile
  get_seeds:
    profile: upper

# Usage with custom scripts directory
- name: Get seeds with custom scripts path
  get_seeds:
    scripts: /path/to/scripts
    profile: production

# Access the results
- name: Show gathered seeds
  debug:
    var: qyksys.seeds
'''

RETURN = r'''
ansible_facts:
    description: Facts about gathered seeds
    returned: always
    type: dict
    contains:
        qyksys:
            description: QYKSYS configuration and seed information
            type: dict
            returned: always
            contains:
                seeds:
                    description: List of seed scripts that were found
                    type: list
                    elements: dict
                    returned: always
                    sample:
                        - file: "/path/to/seed1/seed1-pop-24.sh"
                          when: "! command -v potato && false"
                          when_res: false
                        - file: "/path/to/seed2/seed2-pop.sh"
                          when: "/path/to/seed2/when.sh"
                          when_res: true
'''

from ansible.module_utils.basic import AnsibleModule # pyright: ignore[reportMissingImports]

import os
import re
import glob
import subprocess


def find_scripts_dir(module, scripts_param):
    """Find the scripts directory."""

    
    # Try to find scripts directory in role's files directory
    # When running from a role, the module is in role/library/
    # and files are in role/files/
    
    module_path = os.path.abspath(__file__)
    module_dir = os.path.dirname(module_path)
    # role_dir = os.path.dirname(module_dir)
    role_dir = ROLE_PATH

    # discovered_scripts: str =

    if scripts_param:
        if os.path.isdir(scripts_param):
            if os.path.isdir(os.path.join(scripts_param, 'seeds')):
                return scripts_param
        role_scripts_param = os.path.join(role_dir, scripts_param)
        if os.path.isdir(role_scripts_param):
            if os.path.isdir(os.path.join(role_scripts_param, 'seeds')):
                return role_scripts_param
        
        module.fail_json(msg=f"Provided scripts directory does not exist: {scripts_param} role_dir: {role_dir}")


        # else:
        #     
    
    # Check role/files/scripts
    scripts_in_files = os.path.join(role_dir, 'files', 'scripts')
    if os.path.isdir(scripts_in_files):
        return scripts_in_files
    
    # Check role/scripts (in case scripts is directly there)
    role_scripts = os.path.join(role_dir, 'scripts')
    if os.path.isdir(role_scripts):
        # Check if this has seeds directory
        if os.path.isdir(os.path.join(role_scripts, 'seeds')):
            return role_scripts
    
    module.fail_json(msg="Could not find scripts directory. Please specify scripts parameter.")


def check_when(istrue_path, when_condition):
    """Check if a when condition evaluates to true using the istrue command."""
    try:
        result = subprocess.run(
            [istrue_path, when_condition],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return False


def extract_when_from_file(seed_file):
    """Extract when condition from the first 5 lines of a seed file."""
    try:
        with open(seed_file, 'r') as f:
            for i, line in enumerate(f):
                if i >= 5:
                    break
                if 'when:' in line:
                    # Extract everything after 'when:'
                    when = line.split('when:', 1)[1]
                    # Strip whitespace
                    when = when.strip()
                    return when
    except Exception:
        pass
    return None


def get_seed_when(seed_file, seed_dir):
    """Determine the when condition for a seed."""
    # First, try to extract from file
    when = extract_when_from_file(seed_file)
    
    if when:
        return when
    
    # If no when found in file, check for when.sh in seed directory
    when_sh = os.path.join(seed_dir, 'when.sh')
    if os.path.isfile(when_sh):
        # Make it executable if not already
        if not os.access(when_sh, os.X_OK):
            os.chmod(when_sh, 0o755)
        return when_sh
    
    # No when condition found
    return None


def find_matching_seed(seed_dir, distribution, distribution_version, os_family):
    """
    Find the best matching seed file for the current system.
    
    Uses the matching algorithm from get_seeds.sh:
    - Most specific to least specific
    - Checks ID first, then ID_LIKE equivalents
    """
    if not os.path.isdir(seed_dir):
        return None
    
    # Parse version
    version_full = str(distribution_version)
    version_major = version_full.split('.')[0]
    
    # Normalize distribution ID
    # Remove everything after ! (like the bash script does: ID="${ID%%!*}")
    dist_id = distribution.split('!')[0]
    # Convert to lowercase
    dist_id = dist_id.lower()
    # Remove spaces, underscores, and hyphens
    dist_id = dist_id.replace(' ', '').replace('_', '').replace('-', '')
    
    # Build list of IDs to check (ID first, then ID_LIKE equivalents)
    v_ids = [dist_id]
    
    # Add ID_LIKE equivalents based on os_family
    # Map common os_family values to their ID_LIKE equivalents
    id_like_map = {
        'Debian': ['ubuntu', 'debian'],
        'RedHat': ['rhel', 'centos', 'fedora'],
        'Suse': ['suse', 'opensuse'],
    }
    
    if os_family in id_like_map:
        for like_id in id_like_map[os_family]:
            if like_id not in v_ids:
                v_ids.append(like_id)
    
    # For Pop!_OS specifically, add ubuntu and debian
    if 'pop' in dist_id:
        if 'ubuntu' not in v_ids:
            v_ids.append('ubuntu')
        if 'debian' not in v_ids:
            v_ids.append('debian')
    
    # Try to find matching seed file
    for v_id in v_ids:
        # Pattern priority (most specific to least specific)
        patterns = [
            f"*{v_id}*{version_full}*",
            f"*{version_full}*{v_id}*",
            f"*{v_id}*{version_major}*",
            f"*{version_major}*{v_id}*",
            f"*{v_id}*",
        ]
        
        for pattern in patterns:
            # Find all matches for this pattern
            matches = glob.glob(os.path.join(seed_dir, pattern))
            
            # Filter to only files (not directories)
            file_matches = [m for m in matches if os.path.isfile(m)]
            
            # Return first match
            if len(file_matches) == 1:
                return file_matches[0]
            elif len(file_matches) > 1:
                # If multiple matches, return the first one (could add more logic here)
                return file_matches[0]
    
    return None


def get_seed_info(seed_dir, distribution, distribution_version, os_family, istrue_path):
    """Get information about a seed including file, when condition, and when result."""
    seed_file = find_matching_seed(seed_dir, distribution, distribution_version, os_family)
    
    if not seed_file:
        return None
    
    when_condition = get_seed_when(seed_file, seed_dir)
    
    if when_condition is None:
        # No when condition found, this is an error
        # return {
        #     'name': os.path.basename(seed_dir),
        #     'file': seed_file,
        #     'when': None,
        #     'when_res': None,
        #     'error': 'No when condition declared'
        # }

        return {
            'error': True,
            'msg': f"[NO WHEN DECLARED] no when was declared for {seed_file}"
        }
    
    # Evaluate when condition
    when_res = check_when(istrue_path, when_condition)
    
    return {
        'name': os.path.basename(seed_dir),
        'file': seed_file,
        'when': when_condition,
        'when_res': when_res
    }


def build_target_seeds(profile_file, seeds_dir, layers_dir, distribution, distribution_version, os_family, istrue_path, processed_files=None):
    """
    Recursively build list of target seeds from profile file.
    
    Processes layers (references to other .conf files) and seeds (directories).
    """
    if processed_files is None:
        processed_files = set()
    
    # Prevent infinite recursion
    if profile_file in processed_files:
        return []
    processed_files.add(profile_file)
    
    seeds = []
    
    try:
        with open(profile_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                # Remove inline comments
                if '#' in line:
                    line = line[:line.index('#')]
                
                # Strip whitespace
                line = line.strip()
                
                # Skip empty lines
                if not line:
                    continue
                
                # Check if it's a layer (another .conf file)
                layer_file = os.path.join(layers_dir, f"{line}.conf")
                if os.path.isfile(layer_file):
                    # Recursively process the layer
                    layer_seeds = build_target_seeds(
                        layer_file, seeds_dir, layers_dir,
                        distribution, distribution_version, os_family,
                        istrue_path, processed_files
                    )
                    seeds.extend(layer_seeds)
                
                # Check if it's a seed directory
                elif os.path.isdir(os.path.join(seeds_dir, line)):
                    seed_dir = os.path.join(seeds_dir, line)
                    seed_info = get_seed_info(
                        seed_dir, distribution, distribution_version,
                        os_family, istrue_path
                    )
                    
                    if seed_info:
                        # Check if seed_info contains an error
                        if isinstance(seed_info, dict) and seed_info.get('error'):
                            # Return error so it can be caught by caller
                            return seed_info
                        seeds.append(seed_info)
                
                else:
                    # Unknown target
                    return {
                        'error': True,
                        'msg': f"Line {line_num} in {profile_file}: unknown target '{line}' "
                               f"(neither {layers_dir}/{line}.conf nor {seeds_dir}/{line} exist)"
                    }
    
    except Exception as e:
        return {
            'error': True,
            'msg': f"Error processing {profile_file}: {str(e)}"
        }
    
    return seeds


def main():
    global ROLE_PATH
    """Main module execution."""
    module_args = dict(
        profile=dict(type='str', required=True),
        scripts=dict(type='str', required=False, default=None),
        os_family=dict(type='str', required=True, default=None),
        distribution=dict(type='str', required=True, default=None),
        distribution_version=dict(type='str', required=True, default=None),
        role_path=dict(type='str', required=True, default=None),
        qyksys_env=dict(type='dict', required=True, default=None)
    )
    
    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )
    
    # Get parameters
    profile = module.params['profile']
    scripts_param = module.params['scripts']
    qyksys_env = module.params['qyksys_env']

    profile = module.params['profile']

    os_family = module.params['os_family']
    distribution = module.params['distribution']
    distribution_version = module.params['distribution_version']
    ROLE_PATH = module.params['role_path']


    
    # Find scripts directory
    scripts_dir = find_scripts_dir(module, scripts_param)
    
    # Build paths
    seeds_dir = os.path.join(scripts_dir, 'seeds')
    layers_dir = os.path.join(scripts_dir, 'layers')
    profiles_dir = os.path.join(scripts_dir, 'profiles')
    
    # Validate directories exist
    if not os.path.isdir(seeds_dir):
        module.fail_json(msg=f"Seeds directory not found: {seeds_dir}")
    
    if not os.path.isdir(profiles_dir):
        module.fail_json(msg=f"Profiles directory not found: {profiles_dir}")
    
    # Check for profile file
    profile_file = os.path.join(profiles_dir, f"{profile}.conf")
    if not os.path.isfile(profile_file):
        module.fail_json(msg=f"Profile not found: {profile_file}")


    for k in list(qyksys_env.keys()):
      if k == "DELIMITER":
          continue
      
      if k == "PATH":
          qyksys_env[k] = f"{scripts_dir}/bin/caution:{scripts_dir}/bin:{qyksys_env[k]}"

      # Make sure the value is a string before trying to replace
      if isinstance(qyksys_env[k], str):
          # qyksys_env[k] = qyksys_env[k].replace('ノ゙Ǒ︵Ǒノ゙', '\x1b')
          qyksys_env[k] = qyksys_env[k].replace('ノ゙Ǒ︵Ǒノ゙', chr(27))
    
    # Find istrue command
    # First check in role's bin directory
    role_dir = ROLE_PATH
    
    check_paths = [
        '/usr/local/bin/istrue',
        '/usr/bin/istrue',
        os.path.join(role_dir, 'bin', 'istrue'),
        os.path.join(scripts_dir, 'bin', 'istrue'),
    ]
    
    check_paths = os.environ.get("PATH", "").split(os.pathsep)
    check_paths.append(os.path.join(role_dir, 'bin'))
    check_paths.append(os.path.join(scripts_dir, 'bin'))

    for path in check_paths:
        potential = os.path.join(path, 'istrue')
        if os.path.isfile(potential) and os.access(potential, os.X_OK):
            istrue_path = potential
            break
    if not istrue_path:
        module.fail_json(msg="istrue command not found. Please ensure it's in the role's bin directory, the scripts bin directory, or in PATH")
    

    # Method 3: Try reading /etc/os-release directly as fallback
    if not distribution or distribution == 'Unknown':
        try:
            os_release = {}
            with open('/etc/os-release', 'r') as f:
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        os_release[key] = value.strip('"')
            
            distribution = os_release.get('ID', 'Unknown')
            distribution_version = os_release.get('VERSION_ID', '0')
            
            # Determine OS family based on ID_LIKE or ID
            id_like = os_release.get('ID_LIKE', '')
            if 'debian' in id_like or distribution.lower() == 'debian':
                os_family = 'Debian'
            elif 'rhel' in id_like or 'fedora' in id_like:
                os_family = 'RedHat'
            elif 'suse' in id_like:
                os_family = 'Suse'
            else:
                os_family = 'Unknown'
        except:
            distribution = 'Unknown'
            distribution_version = '0'
            os_family = 'Unknown'
    
    # Build target seeds
    result = build_target_seeds(
        profile_file, seeds_dir, layers_dir,
        distribution, distribution_version, os_family,
        istrue_path
    )
    
    # Check for errors
    if isinstance(result, dict) and result.get('error'):
        module.fail_json(msg=result['msg'])
    
    # Check if any seed in the list has an error
    for seed in result:
        if isinstance(seed, dict) and seed.get('error'):
            module.fail_json(msg=seed.get('msg', 'Unknown error'))
    
    # Build the qyksys fact
    qyksys_facts = {
        'qyksys': {
            'seeds': result,
            'scripts_dir': scripts_dir,
            'profile': profile,
            'env': qyksys_env
        }
    }
    
    module.exit_json(changed=False, ansible_facts=qyksys_facts)


if __name__ == '__main__':
    main()
