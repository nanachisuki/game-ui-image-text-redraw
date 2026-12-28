# -*- coding: utf-8 -*-
"""等照度方向插值去字（适合细字笔画、有连续光带/渐变的背景）。

这是去字工具箱里的一种，不是万能首选：
- 大块矩形、密集纹理（草地/石地/照片细节）上直接铺整个掩膜容易留下平滑条带；
- 有其它状态/页面的干净同位置像素时，优先无损 donor；
- 大片纹理缺失优先从同图找干净纹理平移克隆；平滑天空/渐变可再加梯度域泊松融合。

依赖: numpy, opencv-python (cv2)
输入 bgr: HxWx3 uint8 BGR；mask: HxW bool/0-1，True 为要去掉的墨迹（含描边/AA）。
返回同形状 uint8 BGR。
"""
import numpy as np
import cv2


def inpaint_directional(bgr, mask):
    H, W = bgr.shape[:2]
    af = bgr.astype(np.float32)
    maskb = mask.astype(bool)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gs = cv2.GaussianBlur(g, (0, 0), 1.5)
    gx = cv2.Sobel(gs, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gs, cv2.CV_32F, 0, 1, ksize=3)
    valid = (~maskb).astype(np.float32)
    valid_er = cv2.erode(valid, np.ones((5, 5), np.uint8))   # 结构张量只用掩膜外像素

    def tensor(sig):
        Jxx = gx * gx * valid_er
        Jyy = gy * gy * valid_er
        Jxy = gx * gy * valid_er
        Wn = cv2.GaussianBlur(valid_er, (0, 0), sig) + 1e-6
        Sxx = cv2.GaussianBlur(Jxx, (0, 0), sig) / Wn
        Syy = cv2.GaussianBlur(Jyy, (0, 0), sig) / Wn
        Sxy = cv2.GaussianBlur(Jxy, (0, 0), sig) / Wn
        phi = 0.5 * np.arctan2(2 * Sxy, Sxx - Syy)           # 梯度方向
        coh = np.sqrt((Sxx - Syy) ** 2 + 4 * Sxy * Sxy) / (Sxx + Syy + 1e-3)
        return phi, coh, Sxx + Syy

    phi1, coh1, en1 = tensor(12)
    phi2, coh2, en2 = tensor(36)
    w = np.clip((coh1 - 0.25) / 0.35, 0, 1) * np.clip(en1 / 60.0, 0, 1)
    vf = np.exp(1j * 2 * phi1) * w + np.exp(1j * 2 * phi2) * (1 - w)
    th = 0.5 * np.angle(vf) + np.pi / 2                      # 等照度方向（光带延伸方向）
    dx = np.cos(th).astype(np.float32)
    dy = np.sin(th).astype(np.float32)

    ys, xs = np.nonzero(maskb)
    P = len(ys)
    if P == 0:
        return bgr.copy()
    dxp, dyp = dx[ys, xs], dy[ys, xs]
    KMAX = 170
    res = {}
    for sign in (1.0, -1.0):
        hit = np.zeros(P, bool)
        kk = np.zeros(P, np.float32)
        vv = np.zeros((P, 3), np.float32)
        active = np.ones(P, bool)
        for k in range(1, KMAX + 1):
            idx = np.nonzero(active)[0]
            if len(idx) == 0:
                break
            sx = np.rint(xs[idx] + sign * k * dxp[idx]).astype(np.int32)
            sy = np.rint(ys[idx] + sign * k * dyp[idx]).astype(np.int32)
            inb = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
            gv = np.zeros(len(idx), bool)
            gv[inb] = ~maskb[sy[inb], sx[inb]]
            if gv.any():                                    # 命中第一个未掩膜像素
                sel = idx[gv]
                v1 = af[sy[gv], sx[gv]].copy()
                nx = np.rint(xs[sel] + sign * (k + 1) * dxp[sel]).astype(np.int32)
                ny = np.rint(ys[sel] + sign * (k + 1) * dyp[sel]).astype(np.int32)
                ok = (nx >= 0) & (nx < W) & (ny >= 0) & (ny < H)
                ok2 = np.zeros(len(sel), bool)
                ok2[ok] = ~maskb[ny[ok], nx[ok]]
                v2 = af[np.clip(ny, 0, H - 1), np.clip(nx, 0, W - 1)]
                val = (v1 * 1.0 + v2 * 0.5 * ok2[:, None]) / (1.0 + 0.5 * ok2[:, None])
                kk[sel] = k
                vv[sel] = val
                hit[sel] = True
                active[sel] = False
            active[idx[~inb]] = False
        res[sign] = (hit, kk, vv)

    hp, kp, vp = res[1.0]
    hn, kn, vn = res[-1.0]
    both = hp & hn
    wp = np.where(hp, np.where(both, kn, 1.0), 0.0)          # 距离越近权重越大
    wn = np.where(hn, np.where(both, kp, 1.0), 0.0)
    col = (vp * wp[:, None] + vn * wn[:, None]) / np.maximum(wp + wn, 1e-6)[:, None]
    out = af.copy()
    out[ys, xs] = col
    for _ in range(3):                                       # 掩膜内 Jacobi 平滑（外部不动）
        nb = (np.roll(out, 1, 0) + np.roll(out, -1, 0) + np.roll(out, 1, 1) + np.roll(out, -1, 1)) / 4.0
        out[ys, xs] = (0.55 * out + 0.45 * nb)[ys, xs]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)
