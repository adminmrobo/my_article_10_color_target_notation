한국어 · [English](README.en.md)

# 색의 대상 지정과 표기 형식 실험: 자료와 코드

안상선 (국민대학교 소프트웨어융합대학원 · [서울미디어대학원대학교(SMIT)](https://www.smit.ac.kr/bbs/board.php?bo_table=engineer_professor&wr_id=15) 인공지능응용소프트웨어학과(미디어공학전공) · 호서대학교 경영학부 겸임교수, (주)M-Robo 대표) · 2027년 1월

프롬프트에 색을 이름으로 적을 때와 코드로 적을 때, 그리고 무엇의 색인지 함께 적을 때와 적지 않을 때, 두 이미지 생성 모델의 그림이 원본의 색에 얼마나 가까워지는지 비교한 실험의 자료이다. 논문은 준비 중이며, 공개되면 이곳에 링크를 둔다.

![실험 설계](figures/fig01_design.png)

## 실험 요약

| 항목 | 내용 |
|---|---|
| 원본 | 한 사람이 나오는 일러스트 100장면(캐릭터 4명) |
| 조건 | 색 정보 없음, 색 이름, 색 코드, 대상+색 이름, 대상+색 코드 |
| 모델 | FLUX.2 [klein] 4B(4단계), Qwen-Image-2.1 int8(25단계) |
| 이미지 | 100장면 × 5조건 × 2모델 = 1,000장. 한 장면의 10장은 시드와 크기가 같음 |
| 실행 환경 | ComfyUI 0.48.0, NVIDIA GeForce RTX 5060 Ti 16GB |
| 측정 | 윗옷·아래옷·배경의 대표색과 지시한 색의 CIEDE2000 차이 |

분석 결과의 숫자는 [`results/summary.txt`](results/summary.txt)에 있다.

## 폴더

| 위치 | 내용 |
|---|---|
| `data/original` | 원본 100장(WebP) |
| `data/refs` | 생성에 넣은 캐릭터별 참고 그림 4장 |
| `data/scenes.jsonl` | 장면마다 시드, 크기, 세 부위의 색(코드, 이름, 이름의 색 오차), 다섯 조건의 프롬프트 |
| `data/characters.csv` | 캐릭터 코드와 특징 |
| `code/1_prepare` | 원본에서 색을 뽑고 프롬프트에서 색 낱말을 뺀 코드 |
| `code/2_generate` | 이미지 1,000장을 만든 코드 |
| `code/3_measure` | 관절과 인물 영역을 찾아 부위의 색을 잰 코드 |
| `code/4_analyze` | 색 차이 계산과 가설 검정 |
| `code/5_figures` | 그림 10장을 그리는 코드 |
| `results/images` | 생성 이미지 1,000장(긴 변 768화소 WebP). 측정에 쓴 파일이다 |
| `results/log.csv` | 이미지마다 시드, 걸린 시간, 원본 크기 파일의 SHA-256 |
| `results/models.json`, `system.json` | 모델 파일의 SHA-256, 실행 환경 |
| `results/analysis_plan.md` | 생성 이미지의 색을 재기 전에 정한 분석 계획 |
| `results/measured_*.csv` | 부위마다 잰 색(CIELAB)과 화소 수 |
| `results/distances.csv` | 색 차이 |
| `figures` | 그림 10장 |

## 이름 읽는 법

- `o173_moa__name_target.webp`는 장면, 캐릭터, 조건 순서이다.
- 조건: `none` 색 정보 없음, `name_list` 색 이름, `code_list` 색 코드, `name_target` 대상+색 이름, `code_target` 대상+색 코드
- 캐릭터: `haru` = ID01, `sia` = ID02, `moa` = ID03, `teacher` = ID04. 모두 가상의 성인이다.
- `distances.csv`: `d`는 지시한 색과의 차이, `dn`은 색 정보 없는 이미지의 같은 부위와의 차이, `nreg`는 잰 부위 수, `use`는 분석에 썼는지 여부이다.

## 다시 계산하기

```
pip install numpy pandas scipy scikit-image matplotlib pillow
python code/4_analyze/analyze.py
python code/5_figures/figures.py
```

- 색을 처음부터 다시 재려면 `pip install ultralytics opencv-python scikit-learn` 뒤에 `python code/3_measure/measure.py flux2`와 `qwen21`을 실행한다.
- 이미지를 다시 만들려면 `data/scenes.jsonl`과 `data/refs`를 `code/2_generate/run.py`와 같은 폴더에 두고 ComfyUI를 켠 뒤 실행한다.
- `code/1_prepare`는 작업 과정을 보여 주는 기록이다. [img_maker_lab](https://github.com/adminmrobo/img_maker_lab)의 원본과 관절 자료가 필요하며 이 저장소만으로는 실행되지 않는다.

## 알아 둘 점

- 장면 `o266_moa`, `o285_sia`, `o288_moa`, `o286_haru`는 [앞선 연구](https://doi.org/10.5281/zenodo.25792015)의 원본과 같은 장면을 그린 것이다(이미지 파일은 다름).
- FLUX.2 이미지 9장에서 인물이 검출되지 않아, 두 모델을 비교하는 분석에는 95장면을 썼다.
- 넓이가 비슷한 색이 여럿인 부위, 특히 배경에서는 비슷한 이미지에서도 대표색이 다르게 재질 수 있다. 의류만, 배경만 잰 결과를 `summary.txt`에 함께 실었다.
- `summary.txt`의 분석 가운데 겹친 장면을 뺀 것, 의류만 본 것, 배경만 본 것은 계획에 없던 점검이다.

## AI 사용

원본은 GPT-6.2 Sol, 바탕 프롬프트는 Qwen3-VL 8B, 실험 이미지는 FLUX.2 [klein] 4B와 Qwen-Image-2.1로 만들었다. 실험·분석 코드 작성에 생성형 AI 도구의 도움을 받았다.

## 이용 조건

이미지는 CC BY-NC 4.0, 프롬프트·측정값·문서는 CC BY 4.0, 코드는 MIT이다. 자세한 내용은 [LICENSE.md](LICENSE.md)에 있다.
