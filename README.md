# Local image models

Make and edit pictures with three open image models on a Mac with an Apple chip. No account, no fee per picture, and it works offline once a model is downloaded.

## What you need

- A Mac with an Apple chip (M1 or later), at least 16 GB of memory and macOS 15 or later. Tested on an M5 with 16 GB and macOS 27.2.1.
- About 15 GB free for one model, 25 GB for all three.
- [uv](https://docs.astral.sh/uv/), which fetches Python for you: `brew install uv`

## Set it up

```bash
git clone https://github.com/mohmhm1/local-image-models && cd local-image-models
./setup.sh
.venv/bin/python local_images.py download z-image
.venv/bin/python local_images.py make z-image "A red fox on a mossy log in a misty forest, soft morning light"
```

After that, double-click `make-pictures.command` to make pictures or change photos without typing commands.

Pictures go in `pictures/`. To remove everything, delete this folder.

| Name | Model | Download | One 1024x1024 picture | Good for |
| --- | --- | --- | --- | --- |
| `z-image` | Z-Image Turbo | 5.9 GB | about 55 s | an all-rounder |
| `iris` | Iris 3B Turbo | 5.1 GB | about 40 s | quick ideas; keep it at 768x768 or larger |
| `flux3` | FLUX 3 Image Klein | 5.3 GB | about 93 s | lifelike detail, editing photos |

## Edit a photo

```bash
.venv/bin/python local_images.py download flux3
.venv/bin/python local_images.py edit photo.jpg "Paint the front door glossy red. Keep everything else exactly the same."
```

A copy is shrunk to about 1 megapixel, without its location data, and edited. The original is not changed. Z-Image Turbo and Iris Turbo can't edit from instructions.

If an AI assistant runs this for you, a photo you attach to its chat is sent to the assistant's company. To keep a photo private, use `make-pictures.command` or type the command yourself.

## Options

- `--size 1280x720` for `make`: multiples of 16, from 256 to 2048.
- `--seed 42`: the same seed, prompt and size give the same picture.
- `--out name.png`: where to save. It never overwrites a file.
- `LOCAL_IMAGES_MODELS=/path`: keep the models in another folder.

## Run the benchmark

```bash
.venv/bin/python local_images.py bench
```

It times each downloaded model on the six prompts in `prompts.json`, about 5 to 10 minutes per model. Results from 2026-12-29, with the cloud models tested the same day, are in [`results/`](results/2026-12-29-m5-16gb.json).

## Video

Videos are not part of this tool. The post also covers LTX-2.5, which makes short clips with sound in a separate free Mac app, [Phosphene](https://github.com/mrbizarro/phosphene). The same prompt was also run on two paid cloud models for comparison. The measured times, prices and prompts are in [`results/`](results/2026-12-30-video-m5-16gb.json).

## Limits

- Close other apps. When memory runs out, pictures take much longer.
- These are 4-bit versions, which lose a little quality.
- Nothing filters what you make. You are responsible for it.

## Licence and third-party work

[MIT](LICENSE), copyright 2026 Ahmed Mahmoud, for the scripts. The models keep their own licences, and FLUX 3 limits business use. See [THIRD_PARTY.md](THIRD_PARTY.md).
