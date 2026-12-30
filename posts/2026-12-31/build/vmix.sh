# voice chain + ducking + final mux.  vmix.sh vo.wav bed.wav framesdir out.mp4
V=${1%.wav}_x.wav; D=${1%.wav}_d.wav; M=${1%.wav}_m.wav
ffmpeg -y -loglevel error -i $1 -af "highpass=f=85,afftdn=nr=10:nf=-52,equalizer=f=220:t=q:w=1:g=-2.5,equalizer=f=3400:t=q:w=1:g=3,equalizer=f=9500:t=q:w=.8:g=2,acompressor=threshold=-22dB:ratio=3.2:attack=6:release=110:makeup=2,deesser=i=.35,loudnorm=I=-15.5:TP=-2:LRA=6,aresample=48000" -ac 2 $V
ffmpeg -y -loglevel error -i $V -i $2 -filter_complex "[1]aresample=48000,highpass=f=30,equalizer=f=48:t=q:w=1:g=-3,equalizer=f=1800:t=q:w=1.2:g=-4,volume=-6dB[b];[b][0]sidechaincompress=threshold=.02:ratio=2.6:attack=15:release=350[d]" -map "[d]" $D
ffmpeg -y -loglevel error -i $V -i $D -filter_complex "amix=inputs=2:normalize=0" $M
G=$(ffmpeg -hide_banner -i $M -af ebur128 -f null - 2>&1 | awk '/ I:/{x=$2}END{print -14-x}')
ffmpeg -y -loglevel error -framerate 30 -i $3/%04d.jpg -i $M -filter_complex "[1]volume=${G}dB,aresample=192000,alimiter=limit=.77:level=false:attack=2:release=60,aresample=48000[a];[0]scale=out_color_matrix=bt709:out_range=tv[o]" -map "[o]" -map "[a]" -c:v libx264 -preset medium -crf 21 -maxrate 9M -bufsize 16M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $4
