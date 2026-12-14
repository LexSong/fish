status is-interactive; or return

# fish history keeps only one copy of a repeated command, so we log every run to
# count what I type most. As in fish history, a leading space skips a command.
function __command_log --on-event fish_preexec
    string match -q ' *' -- $argv
    or string replace -a \n '; ' -- $argv >>$__fish_user_data_dir/command_log
end
