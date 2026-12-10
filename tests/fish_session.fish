# Run each script that tests/fish_session.py writes to stdin. A script ends
# with a NUL, and its exit status comes back on a marker line after its output.
set -l start $PWD
while read -lz script
    eval $script
    set -l code $status
    cd $start
    echo "<<fish-session-done $code>>"
end
