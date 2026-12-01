function hdr --description 'Turn HDR on or off if given, then show the status'
    switch "$argv"
        case ''
        case on off
            HDRCmd $argv
            or return
        case '*'
            echo 'usage: hdr [on|off]' >&2
            return 2
    end
    HDRCmd status
end
