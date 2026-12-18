function exit --description 'Refuse to exit when typed, to unlearn the habit'
    # Ctrl+D exits through a key binding, which does not call this function.
    if status is-interactive
        echo 'Press Ctrl+D instead of typing exit.' >&2
        return 1
    end
    builtin exit $argv
end
