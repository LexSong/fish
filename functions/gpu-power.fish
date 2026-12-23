function gpu-power --description 'Set the NVIDIA GPU power limit to the given wattage, or to the 600W maximum'
    set -q argv[1]
    or set argv 600

    # nvidia-smi reports the limit as e.g. `450.00`.
    set -l current (nvidia-smi --query-gpu=power.limit --format=csv,noheader,nounits | string trim)

    # `-pl` takes a whole number, so compare against the rounded limit.
    set -l current_int (math "round($current)")
    set -l target (math "round($argv[1])")

    if test $current_int -eq $target
        printf 'Power limit already at %dW\n' $target
    else
        printf 'Setting power limit to %dW (was %dW)\n' $target $current_int
        sudo nvidia-smi -pl $target
    end
end
