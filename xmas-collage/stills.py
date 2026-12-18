import sys, time
sys.path.insert(0, '/home/user/festo-prep/xmas-collage')
from PIL import Image
import scene_main as SM, render as RN
t0 = time.time()
W = SM.build_world()
print('build', round(time.time() - t0, 1), 'nodes', len(SM.NODES))
times = [float(x) for x in sys.argv[2:]]
out = sys.argv[1]
ims = []
for t in times:
    cam, flat = SM.animate(W, t)
    t1 = time.time()
    img = RN.render_pose(SM.NODES, cam, flat, int(t * 12))
    fin = Image.fromarray(RN.finish(img, int(t * 24)))
    print(t, 'render', round(time.time() - t1, 2))
    ims.append(fin)
if len(ims) == 1:
    ims[0].save(out)
else:
    cols = 2
    rows = (len(ims) + 1) // 2
    sheet = Image.new('RGB', (640 * cols, 360 * rows))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((640, 360), Image.LANCZOS), ((i % cols) * 640, (i // cols) * 360))
    sheet.save(out)
