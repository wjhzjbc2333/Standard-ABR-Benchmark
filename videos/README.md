# Video Chunk-Size Dataset

This directory contains **135 video chunk-size profiles** (`video1` … `video135`) used by the adaptive bitrate streaming (ABR) simulator.

Raw source videos are **not** stored in this repository. Only the derived chunk-size files are included. Use [`generate_video_sizes.py`](generate_video_sizes.py) to regenerate or extend the dataset from your own source files.

---

## Directory Layout

```
data/videos/
├── README.md
├── generate_video_sizes.py
├── video1_sizes/
│   ├── video_size_0    # lowest bitrate (300 kbps, 320×180)
│   ├── video_size_1
│   ├── ...
│   └── video_size_5    # highest bitrate (4300 kbps, 1920×1080)
├── video2_sizes/
│   └── ...
└── video135_sizes/
    └── ...
```

Each `video{i}_sizes/` folder holds six plain-text files (`video_size_0` … `video_size_5`). Every line is the encoded chunk size in **bytes** for one 4-second segment. Files contain **49 lines** (Pensieve format; line 0 is padding). The simulator uses **48 chunks** per episode—the first chunk is skipped during training and evaluation to avoid transient startup effects (see `baseline_special/utils/constants.py`).

---

## Bitrate Ladder

| Level | Target bitrate | Resolution |
|------:|---------------:|-----------:|
| 0 | 300 kbps | 320×180 |
| 1 | 750 kbps | 640×360 |
| 2 | 1200 kbps | 768×432 |
| 3 | 1850 kbps | 1024×576 |
| 4 | 2850 kbps | 1280×720 |
| 5 | 4300 kbps | 1920×1080 |

---

## Generating Chunk Sizes from Source Videos

### Prerequisites

- [ffmpeg](https://ffmpeg.org/download.html) and [ffprobe](https://ffmpeg.org/ffprobe.html) on your `PATH`
- Source video at least **196 seconds** long (49 chunks × 4 s) for a single profile

Verify ffmpeg:

```bash
python generate_video_sizes.py --check-ffmpeg
```

### Basic Usage

From the `adaptive_bitrate_streaming` project root (or from this directory):

```bash
# One source file → next available video{i}_sizes (e.g. video136_sizes)
python data/videos/generate_video_sizes.py /path/to/source.mp4

# Multiple files → consecutive indices
python data/videos/generate_video_sizes.py clip_a.mp4 clip_b.mp4

# All videos in a folder (sorted by filename)
python data/videos/generate_video_sizes.py --input-dir /path/to/sources/

# Explicit starting index
python data/videos/generate_video_sizes.py --start-index 136 source.mp4

# Overwrite an existing profile
python data/videos/generate_video_sizes.py --overwrite --start-index 1 source.mp4
```

### Splitting One Long Video into Multiple Profiles

Extract consecutive 196-second windows from a single source (no looping):

```bash
# e.g. 588 s source → video136, video137, video138
python data/videos/generate_video_sizes.py --splits 3 --start-index 136 long_source.mp4
```

### Dry Run

Preview planned output names without encoding:

```bash
python data/videos/generate_video_sizes.py --dry-run --input-dir /path/to/sources/
```

### Supported Input Formats

`.mp4`, `.mkv`, `.mov`, `.avi`, `.webm`, `.m4v`, `.y4m`, `.mxf`

---

## Dataset Splits

| Split | Videos | Count |
|-------|--------|------:|
| **Train** | `video1` – `video100` | 100 |
| **Test** | `video101` – `video135` | 35 |
| **Total** | | **135** |

**Suggested validation videos** (held out from training for quick checks): `video2`, `video3`, `video6`, `video17`, `video75`.

---

## Video Catalog and Sources

Below is the mapping from each `video{i}` profile to its source content. Multiple consecutive indices often come from different segments (`--splits`) or separate encodings of the same title.

### Train (`video1` – `video100`)

#### Pensieve originals

Source: [https://github.com/hongzimao/pensieve](https://github.com/hongzimao/pensieve)

| Video | Title |
|-------|-------|
| video1 | Hongzi Mao |
| video2 | Hongzi Mao |

#### Xiph.org — Big Buck Bunny

Source: [https://media.xiph.org/](https://media.xiph.org/)

| Video | Title |
|-------|-------|
| video3 | Big Buck Bunny |
| video4 | Big Buck Bunny |
| video5 | Big Buck Bunny |

#### Netflix Open Content — Meridian

Source: [http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=CosmosLaundromat/](http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=CosmosLaundromat/)

| Video | Title |
|-------|-------|
| video6 | Meridian |
| video7 | Meridian |
| video8 | Meridian |

#### Xiph.org — Elephants Dream

Source: [https://media.xiph.org/](https://media.xiph.org/)

| Video | Title |
|-------|-------|
| video9 | Elephants Dream |
| video10 | Elephants Dream |
| video11 | Elephants Dream |

#### Netflix Open Content — Cosmos Laundromat

Source: [http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=CosmosLaundromat/](http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=CosmosLaundromat/)

| Video | Title |
|-------|-------|
| video12 | Cosmos Laundromat |
| video13 | Cosmos Laundromat |
| video14 | Cosmos Laundromat |

#### Netflix Open Content — Chimera

Source: [http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=Chimera/](http://download.opencontent.netflix.com.s3.amazonaws.com/index.html?prefix=Chimera/)

| Video | Title |
|-------|-------|
| video15 | Chimera |

#### Vimeo — A Bear Remembers

Source: [https://vimeo.com/1138248349](https://vimeo.com/1138248349)

| Video | Title |
|-------|-------|
| video16 – video21 | A Bear Remembers |

#### Vimeo — SNARE

Source: [https://vimeo.com/1192171109](https://vimeo.com/1192171109)

| Video | Title |
|-------|-------|
| video22 – video25 | SNARE |

#### Xiph.org — Tears of Steel

Source: [https://media.xiph.org/](https://media.xiph.org/)

| Video | Title |
|-------|-------|
| video26 – video28 | Tears of Steel |

#### Vimeo — The Miracle

Source: [https://vimeo.com/1170086778](https://vimeo.com/1170086778)

| Video | Title |
|-------|-------|
| video29 – video32 | The Miracle |

#### Vimeo — Alarms

Source: [https://vimeo.com/1166010063](https://vimeo.com/1166010063)

| Video | Title |
|-------|-------|
| video33 – video37 | Alarms |

#### Vimeo — Trapped

Source: [https://vimeo.com/1176905991](https://vimeo.com/1176905991)

| Video | Title |
|-------|-------|
| video38 – video41 | Trapped |

#### Vimeo — CHICO

Source: [https://vimeo.com/1140004517](https://vimeo.com/1140004517)

| Video | Title |
|-------|-------|
| video42 – video48 | CHICO |

#### Vimeo — Warsha

Source: [https://vimeo.com/1155088868](https://vimeo.com/1155088868)

| Video | Title |
|-------|-------|
| video49 – video52 | Warsha |

#### Vimeo — Endless Sea

Source: [https://vimeo.com/1164103475](https://vimeo.com/1164103475)

| Video | Title |
|-------|-------|
| video53 – video57 | Endless Sea |

#### Vimeo — Arctic Alchemy

Source: [https://vimeo.com/1139666352](https://vimeo.com/1139666352)

| Video | Title |
|-------|-------|
| video58 – video65 | Arctic Alchemy |

#### Vimeo — EARTH

Source: [https://vimeo.com/32001208](https://vimeo.com/32001208)

| Video | Title |
|-------|-------|
| video66 | EARTH |

#### Vimeo — Denail

Source: [https://vimeo.com/122375452](https://vimeo.com/122375452)

| Video | Title |
|-------|-------|
| video67 – video68 | Denail |

#### Vimeo — OVERVIEW

Source: [https://vimeo.com/55073825](https://vimeo.com/55073825)

| Video | Title |
|-------|-------|
| video69 – video73 | OVERVIEW |

#### Vimeo — Johnny Express

Source: [https://vimeo.com/94502406](https://vimeo.com/94502406)

| Video | Title |
|-------|-------|
| video74 | Johnny Express |

#### Vimeo — A Thousand Odd Days

Source: [https://vimeo.com/1190846167](https://vimeo.com/1190846167)

| Video | Title |
|-------|-------|
| video75 – video78 | A Thousand Odd Days |

#### Vimeo — CLASSROOM 4

Source: [https://vimeo.com/1187148359](https://vimeo.com/1187148359)

| Video | Title |
|-------|-------|
| video79 – video89 | CLASSROOM 4 |

#### Vimeo — HAQQIM BOR

Source: [https://vimeo.com/1089693714](https://vimeo.com/1089693714)

| Video | Title |
|-------|-------|
| video90 – video92 | HAQQIM BOR |

#### Vimeo — Dissolution

Source: [https://vimeo.com/1082377130](https://vimeo.com/1082377130)

| Video | Title |
|-------|-------|
| video93 – video96 | Dissolution |

#### Vimeo — Medusa

Source: [https://vimeo.com/1176958111](https://vimeo.com/1176958111)

| Video | Title |
|-------|-------|
| video97 – video100 | Medusa |

---

### Test (`video101` – `video135`)

#### Vimeo — Shoes and Hooves

Source: [https://vimeo.com/1151933761](https://vimeo.com/1151933761)

| Video | Title |
|-------|-------|
| video101 – video104 | Shoes and Hooves |

#### Vimeo — Christopher at Sea

Source: [https://vimeo.com/1070840679](https://vimeo.com/1070840679)

| Video | Title |
|-------|-------|
| video105 – video110 | Christopher at Sea |

#### Vimeo — Our Uniform

Source: [https://vimeo.com/1189456423](https://vimeo.com/1189456423)

| Video | Title |
|-------|-------|
| video111 – video112 | Our Uniform |

#### Vimeo — Steak Dinner

Source: [https://vimeo.com/1191786141](https://vimeo.com/1191786141)

| Video | Title |
|-------|-------|
| video113 – video114 | Steak Dinner |

#### Vimeo — Margarethe 89

Source: [https://vimeo.com/1093837607](https://vimeo.com/1093837607)

| Video | Title |
|-------|-------|
| video115 – video119 | Margarethe 89 |

#### Vimeo — Last Knife

Source: [https://vimeo.com/1182300575](https://vimeo.com/1182300575)

| Video | Title |
|-------|-------|
| video120 – video123 | Last Knife |

#### Vimeo — POV MEMORY

Source: [https://vimeo.com/1187311285](https://vimeo.com/1187311285)

| Video | Title |
|-------|-------|
| video124 – video127 | POV MEMORY |

#### Vimeo — Sound and Colour

Source: [https://vimeo.com/1182915577](https://vimeo.com/1182915577)

| Video | Title |
|-------|-------|
| video128 – video131 | Sound and Colour |

#### Vimeo — Potato Potato

Source: [https://vimeo.com/1180884409](https://vimeo.com/1180884409)

| Video | Title |
|-------|-------|
| video132 – video135 | Potato Potato |

---

## Attribution

- **Pensieve / Genet baseline videos** (`video1`, `video2`): [Pensieve](https://github.com/hongzimao/pensieve) (Hongzi Mao et al.).
- **Xiph.org test vectors** (Big Buck Bunny, Elephants Dream, Tears of Steel): [media.xiph.org](https://media.xiph.org/).
- **Netflix Open Content** (Meridian, Cosmos Laundromat, Chimera): [Netflix Open Content](http://download.opencontent.netflix.com.s3.amazonaws.com/).
- **Vimeo shorts**: individual titles and creators linked above; download and use only in compliance with each work’s license and Vimeo’s terms.

