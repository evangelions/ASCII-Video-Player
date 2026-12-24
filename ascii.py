#!/usr/bin/env python3

import ctypes as ct, os, subprocess as sp, sys, time as t
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import cv2 as cv
import numpy as np, pygame as pg

class C:
  R = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
  WH = (1280,720)
  L = len(R)-1

class G:
		s = c = sf = m = ws = None
		cw = ch = 1
		fps = t = pt = 0.0
		n = nx = i = 0
		on = pl = True
		fl = False

D = os.path.dirname(os.path.abspath(__file__))
VP = os.path.join(D, "video.mp4")

def er(v):
	if os.name=="nt": ct.windll.user32.MessageBoxW(None, str(v), "v", 0x10)
	else: print(f"  Error: {v}", file=sys.stderr)

def ht():
		ex = sys.executable
		if os.name != "nt" or ex.lower().endswith("pythonw.exe") : return False

		pw = os.path.join(os.path.dirname(ex), "pythonw.exe")
		if not os.path.isfile(pw): return False
		sp.Popen([pw, os.path.abspath(__file__), *sys.argv[1:]],
						creationflags=sp.DETACHED_PROCESS|sp.CREATE_NEW_PROCESS_GROUP)

		# bye terminal
		k,u,p = ct.windll.kernel32, ct.windll.user32, ct.c_void_p
		k.GetConsoleWindow.restype = u.GetAncestor.restype = p
		u.GetAncestor.argtypes = [p, ct.c_uint]
		u.PostMessageW.argtypes = [p, ct.c_uint, p,p]
		h = k.GetConsoleWindow()
		if h: u.PostMessageW(u.GetAncestor(h,3), 0x10, None, None)
		return True


def gm():
    m = np.zeros((len(C.R), G.ch, G.cw), np.uint8)
    for i,ch in enumerate(C.R):
        a = pg.surfarray.array_alpha(G.ft.render(ch, True, (255,255,255))).T
        h, w = min(G.ch,a.shape[0]), min(G.cw,a.shape[1])
        m[i,:h,:w] = a[:h,:w]
    return m

def ld(p):
	if not os.path.isfile(p) : raise FileNotFoundError(f"Video not found: {p}")

	c = cv.VideoCapture(p)
	fps = float(c.get(cv.CAP_PROP_FPS))
	n = int(c.get(cv.CAP_PROP_FRAME_COUNT))

	e = None
	if not c.isOpened(): e = f"Failed to open video: {p}"
	elif not np.isfinite(fps) or fps<1 or n<=0: e = "Could not determine video duration or FPS."
	elif n/fps > 70: e = f"Video is {n/fps:.1f}s long. Maximum allowed is 70s."

	if e:
					c.release()
					raise ValueError(e)

	if G.c is not None: G.c.release()
	G.c,G.fps,G.n = c,fps,n
	G.nx = 0
	rs()

def gs(ar):
  w, h = G.s.get_size()
  mc,mr = max(1,w//G.cw), max(1,h//G.ch)
  c = min(mc, max(1, int(mr*G.ch*ar / G.cw)))
  return c, max(1, min(mr, int(c*G.cw / G.ch / ar)))

def px(f, c, r):
		im = cv.resize(cv.cvtColor(f, cv.COLOR_BGR2RGB), (c,r), interpolation=cv.INTER_AREA)
		im = cv.convertScaleAbs(im, alpha=1.12, beta=8) # contrast, brightness

		hsv = cv.cvtColor(im, cv.COLOR_RGB2HSV)
		hsv[:,:,1] = np.clip(hsv[:,:,1].astype(np.float32)*1.25, 0,255).astype(np.uint8)
		im = cv.cvtColor(hsv, cv.COLOR_HSV2RGB)

		# whites pop more
		fl = im.astype(np.float32)
		lo, hi = fl.min(axis=2), fl.max(axis=2)
		wm = np.clip((lo-128.0)/127.0, 0.0,1.0)**2 * (1.0 - (hi-lo)/255.0)
		im = np.clip(fl + (255.0-fl)*wm[:,:,None]*0.70, 0,255).astype(np.uint8)

		gr = cv.cvtColor(im, cv.COLOR_RGB2GRAY).astype(np.float32)/255.0
		ix = np.clip(np.rint(np.power(gr,0.72)*C.L), 0,C.L).astype(np.uint8)

		# 24 color lvls
		return ix, (im.astype(np.uint16)*23//255 * 255//23).astype(np.uint8)


def dr(i):
	if i<G.nx or i-G.nx > 30:
		G.c.set(cv.CAP_PROP_POS_FRAMES, i)
		G.nx = i

	while G.nx < i:
			if not G.c.read()[0]:
				G.pl = False
				return
			G.nx += 1

	ok,f = G.c.read()
	if not ok:
					G.pl = False
					return
	G.nx = i+1

	c,r = gs(f.shape[1] / f.shape[0])
	ix, col = px(f, c, r)
	w,h = c*G.cw, r*G.ch

	if G.sf is None or G.sf.get_size() != (w,h): G.sf = pg.Surface((w,h))

	a = G.m[ix].transpose(0,2,1,3).reshape(h,w)
	im = cv.resize(col, (w,h), interpolation=cv.INTER_NEAREST)
	im = cv.multiply(im, cv.merge([a,a,a]), scale=1/255, dtype=cv.CV_8U)
	pg.surfarray.blit_array(G.sf, im.transpose(1,0,2))

	sw, sh = G.s.get_size()
	G.s.fill((0,0,0))
	G.s.blit(G.sf, ((sw-w)//2, (sh-h)//2))
	pg.display.flip()

def ps():
	if G.pl: G.pt = t.perf_counter()
	else: G.t += t.perf_counter()-G.pt
	G.pl = not G.pl

def rs():
		G.t,G.i,G.pl = t.perf_counter(), 0, True
		dr(0)

def fs():
  if G.fl: G.s = pg.display.set_mode(G.ws, pg.RESIZABLE)
  else:
      G.ws = G.s.get_size()
      G.s = pg.display.set_mode((0,0), pg.FULLSCREEN)
  G.fl = not G.fl
  dr(G.i)

def st(p):
	pg.init()
	pg.display.set_caption("v")
	G.s = pg.display.set_mode(C.WH, pg.RESIZABLE)

	G.ft = pg.font.SysFont("consolas", 11, bold=True)
	G.cw,G.ch = max(1, G.ft.size("M")[0]), max(1, G.ft.get_linesize())
	G.m = gm()
	ld(p)

def ev():
		for e in pg.event.get():
			if e.type == pg.QUIT: G.on = False

			elif e.type == pg.KEYDOWN:
					k = e.key
					if k in (pg.K_ESCAPE, pg.K_q): G.on = False
					elif k == pg.K_F11: fs()
					elif k == pg.K_SPACE: ps()
					elif k == pg.K_r: rs()

			elif e.type == pg.DROPFILE:
				try: ld(e.file)
				except (OSError,ValueError) as ex: er(ex)

def lp():
	ck = pg.time.Clock()
	while G.on:
		ev()
		if not G.on: break

		if G.pl:
				i = int((t.perf_counter()-G.t) * G.fps)
				if i >= G.n: rs()
				elif i != G.i:
					G.i = i
					dr(i)

		ck.tick_busy_loop(30)

def main():
		if ht(): return 0

		try:
				st(sys.argv[1] if len(sys.argv)>1 else VP)
				lp()
		except Exception as e:
			er(e)
			return 1
		finally:
			if G.c is not None: G.c.release()
			pg.quit()
		return 0

if __name__ == "__main__":
	sys.exit(main())