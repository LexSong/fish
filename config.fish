set -gx LANG en_US.UTF-8

# MSYS2's /etc/fish/msys2.fish sets TEMP and TMP to /tmp, and also exports the
# Windows temp as lowercase temp and tmp. Bash does not do the second part. It
# is an old workaround that never worked. A native exe gets both spellings, and
# Neovim 0.13 fails on that duplicate key. So we erase (`set -e`) the lowercase
# copies. The runtime converts /tmp to a Windows path for a native exe.
set -e temp tmp

# Abbreviations for the commands I type most.
abbr -a g git
abbr -a j just
abbr -a v nvim
