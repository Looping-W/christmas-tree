# -*- coding: utf-8 -*-
"""把 music/*.mp3 重新编码成低码率，减小仓库体积。

用法：
    python tests/compress_music.py          # 默认 128k
    python tests/compress_music.py 160      # 换个码率（直接改 music/ 里的文件）

原始文件第一次运行时会备份到 build/music-originals/（不进仓库，可随时取回）。
注意：备份只在文件还不存在时做一次，重复运行不会拿低码率结果覆盖备份。

依赖：pip install miniaudio lameenc（本机没有 ffmpeg，只能走这条路）
"""
import glob
import io
import os
import shutil
import sys

import lameenc
import miniaudio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIC = os.path.join(ROOT, "music")
BACKUP = os.path.join(ROOT, "build", "music-originals")


def main():
    kbps = int(sys.argv[1]) if len(sys.argv) > 1 else 128
    files = sorted(glob.glob(os.path.join(MUSIC, "*.mp3")))
    if not files:
        raise SystemExit("music/ 里没有 mp3")

    os.makedirs(BACKUP, exist_ok=True)
    before = after = 0

    for p in files:
        name = os.path.basename(p)
        bak = os.path.join(BACKUP, name)
        if not os.path.exists(bak):
            shutil.copy2(p, bak)

        # 始终从备份读，这样重复运行 128 → 160 时不会二次压缩
        d = miniaudio.decode_file(bak, output_format=miniaudio.SampleFormat.SIGNED16)
        enc = lameenc.Encoder()
        enc.set_bit_rate(kbps)
        enc.set_in_sample_rate(d.sample_rate)
        enc.set_channels(d.nchannels)
        enc.set_quality(3)
        data = enc.encode(d.samples.tobytes()) + enc.flush()
        io.open(p, "wb").write(data)

        # 转完自己读一遍，确认还能解码、时长对得上
        chk = miniaudio.decode_file(p, output_format=miniaudio.SampleFormat.SIGNED16)
        a = len(d.samples) / d.nchannels / d.sample_rate
        b = len(chk.samples) / chk.nchannels / chk.sample_rate
        if abs(a - b) > 1.0:
            raise SystemExit("%s 时长对不上：%.1fs vs %.1fs" % (name, a, b))

        s0 = os.path.getsize(bak)
        s1 = os.path.getsize(p)
        before += s0
        after += s1
        print("%s  %.2fMB → %.2fMB  (%.1fs，时长校验通过)" % (name, s0 / 1048576, s1 / 1048576, b))

    print("\n合计 %.1fMB → %.1fMB，省 %.1fMB" % (
        before / 1048576, after / 1048576, (before - after) / 1048576))
    print("原件在 %s" % BACKUP)


if __name__ == "__main__":
    main()
