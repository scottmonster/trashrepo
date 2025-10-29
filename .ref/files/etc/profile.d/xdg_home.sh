# XDG Base Directory defaults
# /etc/profile.d/xdg_home.sh
# this file was set by qyksys
# sudo chown root:root /etc/profile.d/xdg_home.sh
# sudo chmod 0644 /etc/profile.d/xdg_home.sh
: "${XDG_CONFIG_HOME:=$HOME/.config}"
: "${XDG_CACHE_HOME:=$HOME/.cache}"
: "${XDG_DATA_HOME:=$HOME/.local/share}"
: "${XDG_STATE_HOME:=$HOME/.local/state}"

export XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME XDG_STATE_HOME