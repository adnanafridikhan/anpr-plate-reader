# ANPR: number plate reader (CPU only)

Upload a car photo and get the plate text back. Two small **pre-trained** AI models do the work,
and everything runs on a normal CPU. No GPU is needed, and no photo is stored.

> Learning project. It uses models trained by others (through the `fast-alpr` package). It does **not** train a model.

**Results on UAE plates**

![Two car pictures read by the model](docs/car_examples.jpg)

*Two full car pictures: 1 read correctly, 1 wrong (details in "Two car pictures" below).*

![UAE test plates, read by the model](docs/uae_examples.jpg)

*Six of 50 drawn UAE test plates, as read by the model. These are drawings, not photos of real cars.*

## How it works

```
photo --> [1] plate detector (YOLOv9-tiny, ONNX, 7 MB) --> crop of the plate
                                                              |
text, confidence <-- [2] plate OCR (CCT-XS, ONNX, 3 MB) <-----+
```

| Part | What it does |
|---|---|
| `anpr/reader.py` | Runs detector + OCR, cleans the text, marks each plate `read` or `uncertain` |
| `anpr/imageio.py` | Safe image loading (5 MB limit, 6000 px limit, clear errors) |
| `anpr/server.py` + `static/index.html` | Web API and upload page |
| `anpr/cli.py` | Command line for one photo, a folder, or a video |
| `anpr/synth.py` | Makes fake test photos (no real people's cars) |

A plate is `read` when **every** character has at least 60% confidence. Otherwise it is `uncertain`, so you know to check it by eye.
If no plate is found, the answer is an empty list, not a guess.

## Results (please read the honest notes)

Measured on generated photos (60 photos: half straight and clean, half tilted, blurred and noisy):

| Machine | Plate found | Exact text match | Median time per photo |
|---|---|---|---|
| Windows PC, 7.7 GB RAM, Intel CPU, Python 3.12 | 100% | 100% | about 110 ms |
| Linux sandbox, Python 3.10 | 100% | 100% | about 90 ms |

Full numbers are in [`docs/results.json`](docs/results.json) (made by `scripts/evaluate_synthetic.py`).

**What these numbers do and do not mean:**
- The photos are computer-made. They are **easier** than real street photos (no dirt, glare, night, motion blur, odd angles). 100% here shows the pipeline works. It does **not** predict accuracy on real traffic.
- I also tried one real car photo from the `fast-alpr` demo, and it was read correctly. One photo proves very little, and it is not included here.
- The OCR model is a general "global" one. I have **not** tested UAE plates (Arabic + English, emirate names). It reads Latin letters and digits, and it does not understand local plate formats.
- Plates are read one photo at a time. This is not a traffic-camera system.

## Run it (Windows)

You need Python 3.12.

1. Double-click **`setup.bat`** (3 to 5 minutes, one time). It makes `.venv`, installs the packages and runs the three sample photos. The log ends with `RESULT: OK`.
2. Double-click **`run-web.bat`**, then open http://127.0.0.1:8000 and upload a photo.
3. Optional: **`run-tests.bat`** (39 tests) and **`run-eval.bat`** (speed and accuracy on generated photos).

The first run downloads two small models (about 10 MB) and needs internet. After that it works offline.

### Mac / Linux

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m anpr.cli sample_images
python -m uvicorn anpr.server:app --port 8000
python -m pytest
```

### Command line

```
python -m anpr.cli photo.jpg --save marked.jpg     # one photo, saves a marked copy
python -m anpr.cli my_photos --json                # a folder, JSON output
python -m anpr.cli clip.mp4 --every 10             # a video: reads every 10th frame
```

### API

`POST /api/read` with a multipart field `file` (JPG or PNG, up to 5 MB). Returns `plates` (text, confidence, box, status),
`tookMs`, a short `message` and an `annotatedImage` (a data URL). `GET /api/health` returns the status.

## Tests

39 tests, about 5 seconds:
- fake-model tests check the rules: the `read`/`uncertain` threshold, sorting, empty text, upload limits, wrong file types, huge images, no plate found.
- video and command-line tests check the frame skipping and the best-reading-per-plate logic.
- 3 tests use the real models on generated photos (skipped automatically if the models cannot be downloaded).

I also planted 7 bugs on purpose (threshold, sorting, confidence, upload limit, image-size limit, video frame skipping, best-frame choice). Each one made a test fail.
The upload page was also checked in a simulated browser (results, errors, file checks, text escaping).

## Privacy

A number plate can identify a person. This project stores no uploads and logs no plate text.
The test photos here are generated. `my_photos/` and video files are in `.gitignore`, so your own photos are not pushed by accident.
Only use photos you are allowed to use, and do not publish other people's plates.

## Limits and ideas

- Real-world accuracy is unmeasured here. Next step: test on a licensed public dataset (check its license first) and on UAE plates.
- Train or fine-tune a detector on a GPU (Colab) for a specific country.
- Add a plate-format check (for example UAE emirate and code) to catch OCR mistakes.
- Run on a Raspberry Pi or a camera stream.

## Credits

Detector and OCR come from [`fast-alpr`](https://github.com/ankandrew/fast-alpr), [`open-image-models`](https://github.com/ankandrew/open-image-models)
and [`fast-plate-ocr`](https://github.com/ankandrew/fast-plate-ocr) (MIT license). This repository only adds the app around them.

## UAE plates

The reader also checks the text against the UAE style (`anpr/uae.py`): a code
of 1-2 letters, then up to 5 digits. It fixes the letters O and I in the
number, and it never guesses the emirate. The web page and the command line show the result.

**Test on 50 drawn UAE plate pictures** (all 7 emirates plus police, taxi, export, classic,
government, diplomatic and military styles; these are drawings, not photos of cars):

| | result |
|---|---|
| Plate found | 48 of 50 |
| Number read correctly | 44 of 46 flat plates; all 4 motorcycle plates failed (2 not found, 2 misread) |
| Code cell (A, AA, EXP, 999, 1, 50...) | **not read**: the model skips it or returns noise, so `code` is empty |

If nothing is found, the reader tries again with grey margins around the picture.
That raised found plates from 22 to 48 on this set, because the detector expects a plate inside a scene.
Only two car pictures were tested so far (see below). Arabic text and the emirate are not read.

## Two car pictures

Two full car pictures were tested (plate small, in a street scene). **Only 1 of 2 was read correctly.**

| Picture | Plate shows | Model read | Result |
|---|---|---|---|
| Black sedan, Abu Dhabi plate | 50912 (code 1) | 50912 | correct (code not read) |
| White SUV, Dubai plate | A 48291 | A8829I | **wrong**: a 4 read as 8, a 1 read as I |

Note: the second plate was marked `read` (weakest character 85%) and was still wrong, so the
confidence number is not a promise. Two pictures are a tiny test, not a measure of accuracy.
