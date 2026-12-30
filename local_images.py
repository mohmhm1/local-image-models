#!/usr/bin/env python3
"""Make and edit pictures with open image models on an Apple Silicon Mac.

  local_images.py models                         list the models and which are downloaded
  local_images.py download iris                  get a model (needs the internet, once)
  local_images.py make iris "a red fox"          make a picture (works offline)
  local_images.py edit photo.jpg "paint the door red"    change a photo with FLUX 3 (works offline)
  local_images.py ask                            type what you want, or drag a photo in (works offline)
  local_images.py bench                          time every downloaded model on the six test prompts

Models are kept in ./models and pictures in ./pictures. Set LOCAL_IMAGES_MODELS to keep models elsewhere.
"""
import argparse, json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = json.loads((ROOT / "models.json").read_text())
STORE = Path(os.environ.get("LOCAL_IMAGES_MODELS", ROOT / "models")).expanduser()
PICTURES = ROOT / "pictures"
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")


def folder(name):
    return STORE / name


def ready(name):
    """True only after a download has finished."""
    return (folder(name) / ".complete").exists()


def download(name):
    m = MODELS[name]
    if ready(name):
        return print(f"{m['title']} is already downloaded.")
    STORE.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(STORE).free / 1e9
    if free < m["download_gb"] + 5:
        sys.exit(f"{m['title']} needs {m['download_gb']} GB plus 5 GB to spare. This disk has {free:.0f} GB free.")
    print(f"Downloading {m['title']}, about {m['download_gb']} GB. Licence: {m['licence']}", flush=True)
    from huggingface_hub import snapshot_download
    snapshot_download(m["repo"], revision=m["revision"], local_dir=folder(name))
    (folder(name) / ".complete").write_text(m["revision"] + "\n")
    print(f"Done: {m['title']}")


def load(name, editing=False):
    if not ready(name):
        sys.exit(f"{MODELS[name]['title']} is not downloaded yet. Run: .venv/bin/python local_images.py download {name}")
    os.environ["HF_HUB_OFFLINE"] = "1"  # from here on nothing is fetched or sent
    from mflux.models.common.config.model_config import ModelConfig
    where = str(folder(name))
    if name == "z-image":
        from mflux.models.z_image.variants.z_image import ZImage
        return ZImage(model_config=ModelConfig.z_image_turbo(), model_path=where)
    if name == "iris":
        from mflux.models.iris.variants import Iris
        return Iris(model_config=ModelConfig.iris_3b(), model_path=where)
    from mflux.models.flux3.variants import Flux3Klein, Flux3KleinEdit
    return (Flux3KleinEdit if editing else Flux3Klein)(model_config=ModelConfig.flux3_image_klein(), model_path=where)


def run(model, **options):
    """One picture, with its time and highest memory use. Loading the model and saving the file are not counted."""
    import mlx.core as mx
    if getattr(model, "prompt_cache", None):
        model.prompt_cache.clear()
    mx.clear_cache()
    mx.reset_peak_memory()
    start = time.perf_counter()
    picture = model.generate_image(**options)
    return picture, round(time.perf_counter() - start, 1), round(mx.get_peak_memory() / 1e9, 1)


def target(out, start):
    if out:
        path = Path(out).expanduser()
        if path.exists():
            sys.exit(f"{path} already exists. Choose another name.")
    else:
        PICTURES.mkdir(exist_ok=True)
        path = PICTURES / f"{start}-{time.strftime('%Y%m%d-%H%M%S')}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def make(name, prompt, size, seed, out):
    try:
        width, height = (int(v) for v in size.lower().split("x"))
    except ValueError:
        sys.exit("Write the size like 1024x1024.")
    if width % 16 or height % 16 or not 256 <= min(width, height) <= max(width, height) <= 2048:
        sys.exit("Width and height must be multiples of 16, from 256 to 2048.")
    if name == "iris" and width * height < 700 * 700:
        sys.exit("Iris breaks up below about 768x768. Make it larger, then shrink the picture.")
    path, seed = target(out, name), random.randrange(2**31) if seed is None else seed
    picture, seconds, memory = run(load(name), seed=seed, prompt=prompt, width=width, height=height, num_inference_steps=MODELS[name]["steps"])
    picture.save(path=str(path))
    print(f"Saved {path}  ({seconds} s, {memory} GB at most, seed {seed})")


def edit(photo, prompt, seed, out):
    from PIL import Image, ImageOps
    source = ImageOps.exif_transpose(Image.open(Path(photo).expanduser())).convert("RGB")
    scale = min(1.0, (1024 * 1024 / (source.width * source.height)) ** 0.5)
    width, height = (max(256, round(v * scale / 16) * 16) for v in source.size)
    path, seed = target(out, "edit"), random.randrange(2**31) if seed is None else seed
    with tempfile.TemporaryDirectory() as scratch:
        small = Path(scratch) / "photo.png"
        source.resize((width, height), Image.LANCZOS).save(small)  # a copy without location or camera details
        picture, seconds, memory = run(load("flux3", editing=True), seed=seed, prompt=prompt, image_paths=[str(small)], width=width, height=height, num_inference_steps=MODELS["flux3"]["steps"])
    picture.save(path=str(path))
    print(f"Saved {path}  ({seconds} s, {memory} GB at most, seed {seed}). Your photo was not changed.")


def dropped_photo(text):
    """The photo's path if a file was dragged into the window, otherwise None."""
    import shlex
    try:
        parts = shlex.split(text)
    except ValueError:  # an apostrophe in an ordinary sentence
        return None
    path = Path(parts[0]).expanduser() if len(parts) == 1 else None
    return path if path and path.is_file() else None


def ask():
    """For make-pictures.command: no AI assistant and no internet involved."""
    have = [n for n in MODELS if ready(n)]
    if not have:
        sys.exit("No model is downloaded yet. Run: .venv/bin/python local_images.py download z-image")
    name = have[0]
    if len(have) > 1:
        for i, n in enumerate(have, 1):
            print(f"  {i}  {MODELS[n]['title']}: {MODELS[n]['good_for']}")
        choice = input(f"Which model? Type 1 to {len(have)}, or press Return for 1: ").strip()
        name = have[int(choice) - 1] if choice.isdigit() and 1 <= int(choice) <= len(have) else have[0]
    while True:
        text = input("\nDescribe a picture, or drag a photo in here to change it, then press Return.\nTo stop, press Return on its own.\n> ").strip()
        if not text:
            return
        photo = dropped_photo(text)
        if photo and not ready("flux3"):
            print("Changing photos needs FLUX 3. Run: .venv/bin/python local_images.py download flux3")
            continue
        PICTURES.mkdir(exist_ok=True)
        out = PICTURES / f"{'edit' if photo else name}-{time.strftime('%Y%m%d-%H%M%S')}.png"
        if photo:
            change = input("What should change, and what should stay the same?\n> ").strip()
            if not change:
                continue
            job = ["edit", str(photo), change]
        else:
            job = ["make", name, text]
        # its own process, so the memory is given back after every picture
        if subprocess.run([sys.executable, __file__, *job, "--out", str(out)]).returncode == 0:
            subprocess.run(["open", str(out)])


def swap_gb():
    text = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True).stdout
    found = re.search(r"used = ([\d.]+)M", text)
    return round(float(found[1]) / 1024, 1) if found else None


def bench_one(name, out):
    """Runs in its own process, so each model starts with the memory of the last one given back."""
    out = Path(out)
    prompts, steps, model = json.loads((ROOT / "prompts.json").read_text())["images"], MODELS[name]["steps"], load(name)
    run(model, seed=1, prompt="A red fox on a mossy log", width=768, height=768, num_inference_steps=steps)  # warm-up, not counted
    rows = []
    for key, prompt in prompts.items():
        picture, seconds, memory = run(model, seed=42, prompt=prompt, width=1024, height=1024, num_inference_steps=steps)
        picture.save(path=str(out / f"{name}_{key}.png"), overwrite=True)
        rows.append({"prompt": key, "seconds": seconds, "peak_memory_gb": memory, "swap_gb": swap_gb()})
        print(f"  {key:14} {seconds:6.1f} s  {memory:4.1f} GB", flush=True)
    (out / f"{name}.json").write_text(json.dumps({"model": MODELS[name]["repo"], "revision": MODELS[name]["revision"], "steps": steps, "seed": 42, "size": "1024x1024", "runs": rows}, indent=1))


def bench(names, out):
    from statistics import median
    out = Path(out or PICTURES / f"bench-{time.strftime('%Y%m%d-%H%M%S')}").resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty. Choose another folder.")
    out.mkdir(parents=True, exist_ok=True)
    names = names or [n for n in MODELS if ready(n)]
    for name in names:
        print(MODELS[name]["title"], flush=True)
        subprocess.run([sys.executable, __file__, "_bench_one", name, str(out)], check=True)
    print("\nTypical time for one 1024x1024 picture")
    for name in names:
        rows = [r["seconds"] for r in json.loads((out / f"{name}.json").read_text())["runs"]]
        print(f"  {MODELS[name]['title']:20} {median(rows):6.1f} s  (from {min(rows)} to {max(rows)})")
    print(f"Pictures and times are in {out}")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "_bench_one":
        return bench_one(sys.argv[2], sys.argv[3])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="command", required=True)
    s.add_parser("models"); s.add_parser("ask")
    a = s.add_parser("download"); a.add_argument("model", choices=MODELS)
    a = s.add_parser("make"); a.add_argument("model", choices=MODELS); a.add_argument("prompt")
    a.add_argument("--size", default="1024x1024"); a.add_argument("--seed", type=int); a.add_argument("--out")
    a = s.add_parser("edit"); a.add_argument("photo"); a.add_argument("prompt"); a.add_argument("--seed", type=int); a.add_argument("--out")
    a = s.add_parser("bench"); a.add_argument("models", nargs="*", choices=[*MODELS, []]); a.add_argument("--out")
    o = p.parse_args()
    if o.command == "models":
        for name, m in MODELS.items():
            print(f"{name:8} {m['title']:20} {'downloaded' if ready(name) else 'not downloaded':15} {m['download_gb']} GB  {m['good_for']}")
    elif o.command == "download": download(o.model)
    elif o.command == "ask": ask()
    elif o.command == "make": make(o.model, o.prompt, o.size, o.seed, o.out)
    elif o.command == "edit": edit(o.photo, o.prompt, o.seed, o.out)
    else: bench(o.models, o.out)


if __name__ == "__main__":
    main()
