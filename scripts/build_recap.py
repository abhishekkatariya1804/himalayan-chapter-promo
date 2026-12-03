"""Build a 9:16 recap reel from ONE continuous performance clip.

The clip's own live audio plays uninterrupted. The picture is "re-shot" with animated
punch-ins (zoom/pan crops) on the musicians, the fire, etc., so every shot stays in sync with the
sound. Text overlays come from templates/recap_overlay.html (node scripts/render_overlays.js recap).

Usage: python3 scripts/build_recap.py <source.mp4> <out.mp4>
Edit SHOTS below for each new clip: (src_start, src_end, zoom_from, zoom_to, (cx,cy)_from, (cx,cy)_to, overlay)
cx,cy are in source pixels (1080x1920 portrait); zoom 1.0 = full frame, 2.0 = half-width crop.
"""
import subprocess, sys, os, tempfile

SRC, OUT = sys.argv[1], sys.argv[2]
FPS = 30
SHOTS = [
    (0.5, 5.0,  1.90, 1.00, (540, 560), (540, 960), 'reel/r1.png'),   # from wall logo + heads, pull out to the full scene
    (5.0, 9.0,  1.85, 2.00, (300, 850), (290, 830), 'reel/r2.png'),   # guitarist
    (9.0, 13.0, 1.85, 2.00, (800, 800), (810, 780), 'reel/r3.png'),   # flute
    (13.0, 16.5, 1.70, 1.85, (520, 1370), (520, 1390), 'reel/r4.png'),# fire
    (16.5, 21.0, 1.15, 1.35, (540, 960), (560, 800), 'reel/r5.png'),  # duo, slow push
    (21.0, 25.0, 1.60, 1.45, (540, 520), (540, 820), None),           # tilt from the wall logo down to the musicians
    (25.0, 29.5, 1.00, 1.10, (540, 960), (540, 900), 'reel/r6.png'),  # wide, thank-you
    (29.5, 34.4, 1.00, 1.08, (540, 960), (540, 940), 'reel/r7.png'),  # closing shot + end card
]

def run(cmd):
    subprocess.run(cmd, check=True)

tmp = tempfile.mkdtemp()
parts = []
for i, (a, b, z0, z1, c0, c1, ov) in enumerate(SHOTS):
    d = b - a; n = round(d * FPS)
    # eased progress p in [0,1] over the shot (smoothstep), from output frame number `on`
    p = f"(3*pow(on/{n-1},2)-2*pow(on/{n-1},3))"
    z = f"({z0}+({z1}-{z0})*{p})"
    # work on a 2x upscale so slow pans are sub-pixel smooth
    cx = f"(2*({c0[0]}+({c1[0]}-{c0[0]})*{p}))"; cy = f"(2*({c0[1]}+({c1[1]}-{c0[1]})*{p}))"
    x = f"max(0,min(iw-iw/zoom,{cx}-iw/zoom/2))"; y = f"max(0,min(ih-ih/zoom,{cy}-ih/zoom/2))"
    vf = (f"fps={FPS},scale=2160:3840:flags=lanczos,"
          f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1080x1920:fps={FPS},"
          f"unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.12:gamma=0.97,colorbalance=rm=0.03:bm=-0.03,setsar=1")
    out = os.path.join(tmp, f"p{i}.mp4")
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(a), '-t', str(d + 0.3), '-i', SRC]
    if ov:
        cmd += ['-loop', '1', '-t', str(d + 0.3), '-i', ov,
                '-filter_complex', f"[0:v]{vf}[v];[1:v]format=rgba,fade=in:st=0.25:d=0.5:alpha=1[o];[v][o]overlay=0:0:shortest=1,format=yuv420p[out]",
                '-map', '[out]']
    else:
        cmd += ['-vf', vf + ',format=yuv420p']
    cmd += ['-an', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', out]
    run(cmd); parts.append(out); print('shot', i + 1, 'done', flush=True)

lst = os.path.join(tmp, 'list.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(tmp, 'v.mp4')])
A, B = SHOTS[0][0], SHOTS[-1][1]; D = B - A
run(['ffmpeg', '-loglevel', 'error', '-y', '-i', os.path.join(tmp, 'v.mp4'), '-ss', str(A), '-t', str(D), '-i', SRC,
     '-filter_complex', f"[0:v]fade=out:st={D-0.6}:d=0.6[v];[1:a]asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={D-1.8}:d=1.8[a]",
     '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', '-shortest', OUT])
print('done', OUT, round(D, 2), 's')
