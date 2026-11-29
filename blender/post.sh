#!/bin/bash
# post-process look: saturation + contrast + light glow.  post.sh in out
ffmpeg -v error -y -i "$1" -filter_complex "[0]split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.12,eq=saturation=1.22:contrast=1.08:gamma=0.97[o]" -map "[o]" "$2"
