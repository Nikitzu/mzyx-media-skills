"""Subject-following crop for a horizontal clip: Jev Box finds the subject in sampled frames,
and the crop window follows it. Prints an ffmpeg crop filter, or renders with --out.

python3 jev-reframe.py in.mp4 "the boat" --aspect 9:16 --out vertical.mp4

Needs TYPESAFE_API_KEY, or the macOS keychain item typesafe-api-key. Sends sampled frames
(longest side 1568 px) to TypeSafe: footage leaves this machine. Box is a preview feature.
"""
import argparse, base64, json, os, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.typesafe.ai/v1/systemone"


def key():
    k = os.environ.get("TYPESAFE_API_KEY", "").strip()
    if k:
        return k
    return subprocess.run(["security", "find-generic-password", "-s", "typesafe-api-key", "-w"],
                          capture_output=True, text=True, check=True).stdout.strip()


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def frame_jpeg(path, t, tmp):
    f = os.path.join(tmp, f"f{t:09.3f}.jpg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                    "-vf", "scale='if(gte(iw,ih),1568,-2)':'if(gte(iw,ih),-2,1568)'", "-q:v", "3", f], check=True)
    return open(f, "rb").read()


def ask_box(jpeg, subject, api_key):
    body = json.dumps({
        "model": "jev-latest",
        "state": {"frame": "frame-1"},
        "assets": {"frame-1": {"type": "image", "format": "jpg", "data_base64": base64.b64encode(jpeg).decode()}},
        "questions": {
            "subject": {"type": "box", "instructions": f"{subject} in `frame`"},
            "present": {"type": "noul", "instructions": f"Is {subject} visible in `frame`?"},
        },
    }).encode()
    req = urllib.request.Request(API, body, {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}",
                                             "TypeSafe-Danger-Zone-Images": "true"})
    try:
        a = json.load(urllib.request.urlopen(req, timeout=60))["answers"]
    except urllib.error.HTTPError as e:
        sys.exit(f"TypeSafe answered {e.code}: {e.read()[:300].decode(errors='replace')}")
    return a["subject"]["box"], a["subject"]["confidence"], a["present"]["noul"]


def centers(samples, min_present, min_conf):
    """Subject centre per sample as a fraction of width; frames without a sure subject reuse the last good one."""
    out, last = [], 0.5
    for t, box, conf, present in samples:
        if present >= min_present and conf >= min_conf:
            last = (box["left"] + box["right"]) / 2
        out.append((t, last))
    return out


def smooth(points, radius):
    xs = [x for _, x in points]
    return [(t, sum(xs[max(0, i - radius):i + radius + 1]) / len(xs[max(0, i - radius):i + radius + 1]))
            for i, (t, _) in enumerate(points)]


def crop_filter(points, src_w, src_h, aspect_w, aspect_h):
    crop_w = int(src_h * aspect_w / aspect_h) // 2 * 2
    max_x = src_w - crop_w
    px = [(t, min(max(round(c * src_w - crop_w / 2), 0), max_x)) for t, c in points]
    expr = str(px[-1][1])
    for (t0, x0), (t1, x1) in reversed(list(zip(px, px[1:]))):
        expr = f"if(lt(t,{t1:.3f}),{x0}+({x1}-{x0})*(t-{t0:.3f})/{max(t1 - t0, 1e-3):.3f},{expr})"
    expr = f"if(lt(t,{px[0][0]:.3f}),{px[0][1]},{expr})"
    return f"crop={crop_w}:{src_h}:'{expr}':0", crop_w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("subject", help='what to follow, e.g. "the boat" or "the person in the red jacket"')
    ap.add_argument("--every", type=float, default=0.5, help="seconds between sampled frames")
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--smooth", type=int, default=0, help="moving-average radius in samples, for jittery boxes")
    ap.add_argument("--min-present", type=float, default=0.5)
    ap.add_argument("--min-confidence", type=float, default=0.5)
    ap.add_argument("--out")
    a = ap.parse_args()
    w, h, dur = probe(a.video)
    times = [round(i * a.every, 3) for i in range(int(dur / a.every) + 1) if i * a.every < dur - 0.05]
    k = key()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        jpegs = [frame_jpeg(a.video, t, tmp) for t in times]
        answers = list(pool.map(lambda j: ask_box(j, a.subject, k), jpegs))
    samples = [(t, *ans) for t, ans in zip(times, answers)]
    for t, box, conf, present in samples:
        print(f"t={t:6.2f}s centre={(box['left'] + box['right']) / 2:.3f} confidence={conf:.2f} present={present:.2f}", file=sys.stderr)
    aw, ah = (int(v) for v in a.aspect.split(":"))
    filt, crop_w = crop_filter(smooth(centers(samples, a.min_present, a.min_confidence), a.smooth), w, h, aw, ah)
    print(filt)
    if a.out:
        out_w = h * aw // ah // 2 * 2
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.video, "-vf", f"{filt},scale={out_w}:{h}",
                        "-c:v", "libx264", "-crf", "18", "-c:a", "copy", a.out], check=True)


if __name__ == "__main__":
    main()
