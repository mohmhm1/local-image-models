# Third-party work

The scripts here are under the [MIT licence](LICENSE). The tools and models they download are not in this repo and keep their own licences.

## Models

| Model | Copy used here | Licence |
| --- | --- | --- |
| [Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), Tongyi-MAI | [mflux-community/z-image-turbo-mflux-q4](https://huggingface.co/mflux-community/z-image-turbo-mflux-q4) | Apache-2.0 |
| [Iris 3B](https://huggingface.co/speridlabs/iris-3b), Speridlabs | [mflux-community/iris-3b-turbo-mflux-q4](https://huggingface.co/mflux-community/iris-3b-turbo-mflux-q4) | Apache-2.0 |
| [FLUX 3 Image Klein](https://huggingface.co/black-forest-labs/flux-3-image-klein), Black Forest Labs | [mflux-community/flux-3-image-klein-mflux-q4](https://huggingface.co/mflux-community/flux-3-image-klein-mflux-q4) | [FLUX Kommunity License v1.0](https://huggingface.co/black-forest-labs/flux-3-image-klein/blob/main/LICENSE.md) |

The copies were converted to 4-bit for Macs by MFlux-Community. They are not official releases from the models' makers.

The FLUX licence covers non-commercial use. The pictures may also be used commercially by people and companies with less than US$5 million in yearly revenue, with conditions on reviewing and labelling them (section 2). Running the model itself as part of a business needs a separate licence. Read it before using FLUX 3 for work.

## Main packages

| Package | Version | Licence |
| --- | --- | --- |
| [mflux](https://github.com/filipstrand/mflux) | 0.25.0 | MIT |
| [MLX](https://github.com/ml-explore/mlx) | 0.32.5 | MIT |
| [huggingface_hub](https://github.com/huggingface/huggingface_hub) | 1.33.0 | Apache-2.0 |
| [Pillow](https://github.com/python-pillow/Pillow) | 13.0.0 | MIT-CMU |

`requirements.txt` lists everything that gets installed.

## Used for the video tests, not installed by this repo

| Name | Version | Licence |
| --- | --- | --- |
| [Phosphene](https://github.com/mrbizarro/phosphene) | 5.3.0 | MIT |
| [LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5), Lightricks | the compressed copy Phosphene downloads | [LTX-2.x Community License](https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x) |
| [FastMetal-5B-QAD](https://huggingface.co/FastVideo/FastMetal-5B-QAD), FastVideo | 5e4819ec9c | Apache-2.0 |

Two clips in the post came from paid cloud models through Kie.ai: Gemini Omni 1.2 Flash (Google) and Kling 4.5 Preview (Kling).

The videos in the post are machine-generated. The times for other Macs come from [Phosphene's benchmarks](https://phosphene.video/benchmarks/), CC BY 4.0.

Product names belong to their owners. Nobody named here endorses this project.
