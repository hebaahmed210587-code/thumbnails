cd /tmp/claude-0/s/301468313170/scratchpad/film
while [ $(ls seg/*.mp4 2>/dev/null | grep -vc tmp) -lt 32 ]; do sleep 4; done; sleep 2
ls seg/[0-9]*.mp4 | grep -v tmp | sed "s|^|file '|;s|$|'|" > l.txt
V="-c:v libx264 -preset medium -tune animation -b:v 1540k -maxrate 6M -bufsize 12M -pix_fmt yuv420p -g 48"
ffmpeg -v error -y -f concat -safe 0 -i l.txt $V -pass 1 -an -f null - && ffmpeg -v error -y -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a $V -pass 2 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest film.mp4
ls -la film.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv film.mp4; date -u
