---
description: 'Ansible conventions and best practices'
applyTo: '**/*.sh, **/*.sh'
---

# Bash Scripting Standards

## 1) Shebang and Shell Version
- ALWAYS USE THIS SHEBANG: `#!/usr/bin/env bash`
- Functions should take the format:
  ```bash
  my_function(){
  }
  ```
- When creating multi-line strings use single quotes not EOF

## 2) Strict Mode and Safety
- Enable fail-fast behavior near the top with:
  - set -euo pipefail


## 3) File Layout and Metadata
- Start with a brief header:
  - Purpose, author/owner, last updated, required tools, and usage.
- Provide `--help` output. Example:
  ```bash
  usage() { 
    cat <<'
      Usage: script.sh [options]
        -f, --file PATH   Input file
        -v, --verbose     Verbose output
        -h, --help        Show this help
      '
  }
  ```

# CREATING setup.sh
When asked to create or modify a setup.sh
- these should be in every file
  - script_file="$(readlink -f "$0")"
  - script_dir="$(dirname "$script_file")"
- dependencies should be declareed in a single string at the top
- directories and files should be declared as variables at the stop of the script so they can be used in in install and remove functions
- they should be simple and should only protect against errors that don't matter


EXAMPLE:
''' bash
#!/usr/bin/env bash
set -eo pipefail

# standard in all setup.sh
script_file="$(readlink -f "$0")"
script_dir="$(dirname "$script_file")"

# DECLARE DEPENDENCIES
deps="firstdep second-dep third-dep"
# DECLARE DIRS AND FILES SO THEY CAN BE USED DURING INSTALL AND REMOVE
# DIRS AND FILES SHOULD BE DECLARED IN A CASCADING FASHION

# SOURCE DIRS AND FILES:
srcdir="$script_dir"
src_aptpolicyd_py="$srcdir/aptpolicyd.py"
src_aptpolicyd_yaml="$srcdir/aptpolicyd.yaml"
src_svc_file="$srcdir/aptpolicyd.service"

# DESTINATION DIRS AND FILES:
local_lib="/usr/local/lib"
dstdir="$local_lib/aptpolicyd"
dst_aptpolicyd_py="$dstdir/aptpolicyd.py"
dst_aptpolicyd_yaml="$dstdir/aptpolicyd.yaml"

sys_svc="/etc/systemd/system"
dst_svc_file="$sys_svc/aptpolicyd.service"


install_deps(){
  echo "installing deps: $deps"
  sudo apt install -y "$deps"
}

install(){
  install_deps

  # Use declared destination variables
  echo "Creating library directory: $dstdir"
  sudo mkdir -p "$dstdir"

  echo "copying files"
  sudo cp -a "$src_aptpolicyd_py" "$dstdir/"
  sudo cp -a "$src_aptpolicyd_yaml" "$dstdir/"
  sudo chmod 755 "$dst_aptpolicyd_py" 
  sudo chmod 644 "$dst_aptpolicyd_yaml"

  svc_name="$(basename "$dst_svc_file")"

  sudo systemctl daemon-reload 
  sudo systemctl enable "$svc_name"
  sudo systemctl restart "$svc_name" || sudo systemctl start "$svc_name"


  echo "aptpolicyd has been installed and started."
  echo "You can check its status with: systemctl status $svc_name"
  echo "Logs are available at: /var/log/aptpolicyd.log"
}


remove(){

  echo "Stopping and disabling service"
  svc_name="$(basename "$dst_svc_file")"
  sudo systemctl stop "$svc_name" || true
  sudo systemctl disable "$svc_name" || true
  sudo rm -f "$dst_svc_file" 
  sudo systemctl daemon-reload

  echo "Removing installed files"
  sudo rm -rf "$dstdir"

  echo "Note: /var/log/aptpolicyd.log is not removed by default. If you want it removed, run: sudo rm -f /var/log/aptpolicyd.log"
}


usage(){
  echo '
  Usage: setup.sh [options]
    -r, --remove        Remove aptpolicyd
    -h, --help          Show this help
  If no arguments provided, the script runs install.
  '
}


# default to install if no args
if [ "$#" -eq 0 ]; then
  install
  exit 0
fi

# Parse command line arguments
while [ "$#" -gt 0 ]; do
  case "$1" in
    -r|-remove|--r|--remove|remove)
      remove
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done
'''
