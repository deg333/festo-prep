"""make_film.py - render the whole film: poses on twos (12 drawings/s) -> 24 fps frames -> mp4 with audio."""
import os, sys, time, subprocess, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import scene_main as SM
import render as RN

FPS = 24
NPOSE = int(SM.TOTAL * 12)
FRAMES = None
W_ = None


def do_pose(k):
    t = k / 12.0
    cam, flat = SM.animate(W_, t)
    flick = 1.0 + np.random.default_rng(k * 31 + 5).normal(0, .05)
    img = RN.render_pose(SM.NODES, cam, flat, k, flick=flick)
    for j in range(2):
        f = 2 * k + j
        arr = RN.finish(img, f)
        Image.fromarray(arr).save(os.path.join(FRAMES, 'f_%04d.png' % f), compress_level=1)
    return k


def main(out_mp4, frames_dir, workers=4):
    global W_, FRAMES
    FRAMES = frames_dir
    os.makedirs(frames_dir, exist_ok=True)
    t0 = time.time()
    W_ = SM.build_world()
    print('scene built: %d paper pieces, %.1fs' % (len(SM.NODES), time.time() - t0), flush=True)
    ctx = mp.get_context('fork')
    with ctx.Pool(workers) as pool:
        for i, k in enumerate(pool.imap_unordered(do_pose, range(NPOSE))):
            if i % 10 == 0:
                print('pose %d/%d  %.0fs' % (i, NPOSE, time.time() - t0), flush=True)
    wav = os.path.join(frames_dir, 'audio.wav')
    subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio.py'), wav])
    subprocess.check_call(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(frames_dir, 'f_%04d.png'),
                           '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                           '-movflags', '+faststart', '-shortest', out_mp4])
    print('done %.0fs -> %s' % (time.time() - t0, out_mp4))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
