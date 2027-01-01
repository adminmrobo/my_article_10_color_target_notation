[한국어](README.md) · English

# Color target and notation experiment: data and code

Sangsun Ahn (Adjunct Professor: Graduate School of Software Technology, Kookmin University; AI Software Engineering (Media Engineering), Seoul Media Institute of Technology (SMIT); Division of Business Administration, Hoseo University. CEO, M-Robo Inc.) · January 2027

Data from an experiment on writing colors in prompts: as names or as codes, with or without stating what each color belongs to. It measures how close images from two generation models come to the colors of an original illustration. The paper is in preparation and will be linked here once it is public.

![Experimental design](figures/fig01_design.png)

## Summary

| Item | Content |
|---|---|
| Originals | 100 illustrations with one person (four characters) |
| Conditions | No color information, names, codes, names + target, codes + target |
| Models | FLUX.2 [klein] 4B (4 steps), Qwen-Image-2.1 int8 (25 steps) |
| Images | 100 scenes × 5 conditions × 2 models = 1,000. The ten images of a scene share seed and size |
| Environment | ComfyUI 0.48.0, NVIDIA GeForce RTX 5060 Ti 16 GB |
| Measure | CIEDE2000 difference between the main color of the top, bottom and background and the requested color |

The numbers are in [`results/summary.txt`](results/summary.txt).

## Folders

| Path | Contents |
|---|---|
| `data/original` | 100 originals (WebP) |
| `data/refs` | Reference image given to the models for each character |
| `data/scenes.jsonl` | Seed, size, three colors (code, name, error of the name) and five prompts per scene |
| `data/characters.csv` | Character codes and features |
| `code/1_prepare` | Color extraction and removal of color words from prompts |
| `code/2_generate` | Generation of the 1,000 images |
| `code/3_measure` | Detection of pose and person, and color measurement |
| `code/4_analyze` | Color differences and tests |
| `code/5_figures` | The ten figures |
| `results/images` | 1,000 generated images (WebP, long side 768 px), as used for measurement |
| `results/log.csv` | Seed, time and SHA-256 of the full-size file for each image |
| `results/models.json`, `system.json` | SHA-256 of model files, environment |
| `results/analysis_plan.md` | Analysis plan written before the generated images were measured (in Korean) |
| `results/measured_*.csv` | Measured color (CIELAB) and pixel count by region |
| `results/distances.csv` | Color differences |
| `figures` | The ten figures |

## Names

- `o173_moa__name_target.webp` = scene, character, condition.
- Conditions: `none`, `name_list` (names), `code_list` (codes), `name_target` (names + target), `code_target` (codes + target).
- Characters: `haru` = ID01, `sia` = ID02, `moa` = ID03, `teacher` = ID04. All are fictional adults.
- `distances.csv`: `d` is the difference from the requested color, `dn` the difference from the same region without color information, `nreg` the number of regions measured, `use` whether the row was analyzed.

## Recompute

```
pip install numpy pandas scipy scikit-image matplotlib pillow
python code/4_analyze/analyze.py
python code/5_figures/figures.py
```

- To measure the colors again, run `pip install ultralytics opencv-python scikit-learn`, then `python code/3_measure/measure.py flux2` and `qwen21`.
- To generate the images again, place `data/scenes.jsonl` and `data/refs` next to `code/2_generate/run.py` and run it with ComfyUI open.
- `code/1_prepare` is a record of the procedure. It needs the originals and keypoints of [img_maker_lab](https://github.com/adminmrobo/img_maker_lab) and does not run from this repository alone.

## Notes

- Scenes `o266_moa`, `o285_sia`, `o288_moa` and `o286_haru` depict the same scenes as originals in an [earlier study](https://doi.org/10.5281/zenodo.25792015); the image files differ.
- No person was detected in nine FLUX.2 images, so comparisons of the two models use 95 scenes.
- Where a region holds several colors of similar area, the background above all, the main color can differ between similar images. `summary.txt` also gives results for garments only and for the background only.
- In `summary.txt`, the analyses without overlapping scenes, of garments only and of the background only were not planned in advance.

## Use of AI

The originals were made with GPT-6.2 Sol, the base prompts with Qwen3-VL 8B, and the experimental images with FLUX.2 [klein] 4B and Qwen-Image-2.1. Generative AI tools assisted in writing the experiment and analysis code.

## License

Images: CC BY-NC 4.0. Prompts, measurements and documents: CC BY 4.0. Code: MIT. See [LICENSE.md](LICENSE.md).
