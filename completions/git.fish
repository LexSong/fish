# fish's bundled git completion evaluates ~100 distinct `complete -n`
# conditions per Tab, and under MSYS2 each one waits on pipes. So one Tab took
# seconds. carapace parses the line in one native process instead.
#
# This file shadows the bundled one, so fish never loads it.
#
# carapace lists git's changed files with `\` separators (`sub\f.txt`), and
# fish would insert each `\` escaped as `\\`. So we turn `\` into `/` in the
# output. carapace also filters by the typed prefix, so `sub/` matches none of
# them. On a miss we retry with `/` turned into `\`, but only after a miss,
# because a branch such as `origin/main` contains `/` too.
#
# Known gap: carapace returns `D:/...` for an absolute MSYS path such as
# `/d/foo`, so that path stops matching what was typed. Relative and `~` paths
# work.
function __git_carapace
    set -l words (commandline-words)
    set -l out (carapace git fish $words 2>/dev/null)
    if not string length -q -- $out; and string match -q '*/*' -- $words[-1]
        set words[-1] (string replace -a / '\\' -- $words[-1])
        set out (carapace git fish $words 2>/dev/null)
    end
    string replace -a '\\' / -- $out
end

complete -e git
complete -c git -f -a '(__git_carapace)' -r
