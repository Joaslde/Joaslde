# Assemble les images filmées en AVIF animé transparent.
# bash encoder.sh <travail> <sortie sans extension> <crf> <crf alpha> <taille>
P="setparams=range=pc:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709"
SVT_LOG=1 ffmpeg -y -v error -framerate 24 -i "$1/o/%04d.png" -filter_complex "[0:v]split[m][a];[m]scale=$5:flags=lanczos:out_color_matrix=bt709:out_range=full,format=yuv420p,$P[c];[a]alphaextract,scale=$5:flags=lanczos,format=gray,$P[al]" -map "[c]" -map "[al]" -c:v:0 libsvtav1 -preset:v:0 5 -crf:v:0 $3 -g:v:0 408 -c:v:1 libaom-av1 -crf:v:1 $4 -cpu-used:v:1 6 -row-mt 1 -g:v:1 408 -loop 0 "$2.avif"
