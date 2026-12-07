status is-interactive; or return

# fish keeps its own directory history ($dirprev) only per session, so we log
# every directory change to a file that all sessions share. `echo >>` is a
# builtin, so the log adds no process to each cd.
set -g __dir_history_file $__fish_user_data_dir/dir_history

function __dir_history_add --on-variable PWD
    echo $PWD >>$__dir_history_file
end

# Each visit adds its line number to the folder's score, so frequent and recent
# folders rank first. gawk sorts by score itself, so one process does the
# ranking. Folders that no longer exist are dropped from the list, not the log.
function dir-history-widget -d "Change to a directory from the directory history"
    set -l dirs
    for dir in (awk '{ score[$0] += NR }
        END { PROCINFO["sorted_in"] = "@val_num_desc"; for (d in score) print d }' \
        $__dir_history_file 2>/dev/null)
        test -d $dir; and set -a dirs $dir
    end

    # fzf shows $HOME as ~, as the prompt does. cd does not expand a ~ that
    # comes from a variable, so we put $HOME back before the cd.
    set -l home (string escape --style=regex -- $HOME)
    set dirs (string replace -r "^$home(?=/|\$)" '~' -- $dirs)

    set -lx FZF_DEFAULT_OPTS (__fzf_defaults "--reverse --scheme=path --tiebreak=index" --no-multi)
    if set -l result (printf '%s\n' $dirs | fzf --query=(commandline -t))
        cd -- (string replace -r '^~' $HOME -- $result)
        commandline -rt ''
    end

    commandline -f repaint
end
