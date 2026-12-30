# Doug Rakel – Portfolio

Source for [dougrakel.github.io](https://dougrakel.github.io/): lessons, special education documents, training modules, projects, and data science work by Doug Rakel.

The site is plain HTML, CSS, and JavaScript. There is no build step. GitHub Pages serves the `main` branch as is.

## Contents

| Page | Path |
|---|---|
| Home | `index.html` |
| Amendments to the U.S. Constitution | `lessons/amendments-unit/` |
| Early Literacy & Numeracy Worksheets | `lessons/early-literacy-numeracy/` |
| ELA Resource Class | `lessons/ela-resource-class/` |
| Amazing Places Interactive Reading | `lessons/amazing-places-reading/` |
| Body Systems Work Together | `lessons/body-systems-work-together/` |
| Leveled Readings for OpenSciEd Unit 7.3 | `lessons/science-unit-7-3/` |
| Present Levels and Annual Goals | `lessons/present-levels/` |
| Behavior Intervention Plan | `lessons/behavior-plan/` |
| IEP Meeting Presentation | `lessons/iep-meeting-slides/` |
| Writing Measurable IEP Goals (training) | `training/iep-goals/` |
| Washington Special Education Deadlines (training) | `training/special-education-deadlines/` |
| Behavior Tracker | `tools/behavior-tracker/` |
| Eastside Rental Map | `projects/eastside-rental-map/` |
| Chatbot Misuse Detector (write-up and dashboard) | `projects/misuse-detector/` |
| Master Scheduling (external demo) | [Master-Scheduling-Static](https://dougrakel.github.io/Master-Scheduling-Static/) |
| Not Found | `404.html` |

## Folder Structure

```
assets/
  css/          Shared stylesheet
  js/           Shared scripts
  img/          Logo, favicon, and link preview image
  thumbnails/   Card images for the home page
  docs/         Resume
lessons/        One folder per sample, each with its page and files
training/       Self-paced training modules, each with its page and videos
projects/       Project demos
tools/          Interactive tools
scripts/        Python scripts that generate some pages and data
```

## Preview Locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Scripts

The scripts need Python 3.11 or later. `build_lessons.py` also needs `pdftoppm` (from Poppler), and `build_iep_pdfs.py` needs LibreOffice and the Carlito font.

```bash
pip install -r scripts/requirements.txt
```

| Script | What It Does |
|---|---|
| `scripts/build_lessons.py` | Builds the four lesson pages, previews, and file lists from the unpacked lesson folders |
| `scripts/build_iep_slides.py` | Builds the IEP Meeting Presentation page from the PowerPoint file |
| `scripts/build_iep_pdfs.py` | Builds the Present Levels and Behavior Intervention Plan PDFs from the text files in `scripts/iep/` |
| `scripts/make_rental_data.py` | Generates the made-up listings for the rental map |
| `scripts/build_scene.py` | Draws the Pacific Northwest artwork in `assets/img/` (home page scenes, footer treeline, heading peaks, navigation bar mountain, browser tab icon) |

Edits made directly to a generated page are lost when its script runs again.

## Sample Data

All students, schools, scores, and dates in the special education samples are fictional. The behavior tracker and the rental map use made-up data. The misuse detector dashboard summarizes real messages from a public dataset, without quoting them. Its users and dates are made up.

## Credits

- [Leaflet](https://leafletjs.com/) and [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster), included in `projects/eastside-rental-map/vendor/` with their licenses
- Message summaries and test results in `projects/misuse-detector/` from [ToxicChat](https://huggingface.co/datasets/lmsys/toxic-chat) version 0124 by Lin et al. (2023), used under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for non-commercial use only
- Map tiles © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors
- Molecule image from [OpenSciEd](https://openscied.org/), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Body Systems Work Together lesson adapted from [OpenSciEd](https://openscied.org/) Unit 7.3, Lesson 1, used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with [Fluent Emoji](https://github.com/microsoft/fluentui-emoji) and [Health Icons](https://healthicons.org/) pictures (MIT License), embedded Andika and Rubik fonts, a [SciShow Kids video](https://www.youtube.com/watch?v=tF9-jLZNM10) played from YouTube, and a [starting block photo](https://commons.wikimedia.org/wiki/File:Competition_swimming_pool_block.jpg) by Rufino Uribe, resized, used under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)
- Amazing Places photos by Kgrr, Mario Roberto Durán Ortiz, Jorge Castro Ruso, Steve Evans, Joe Mabel, and others, from Wikimedia Commons, resized or cropped. Links and licenses are listed on each lesson page. Activity pictures use [Fluent Emoji](https://github.com/microsoft/fluentui-emoji) (MIT License)
- [Andika](https://fonts.google.com/specimen/Andika) and [Rubik](https://fonts.google.com/specimen/Rubik) fonts (SIL Open Font License), included with the Amazing Places lessons
- [Schibsted Grotesk](https://fonts.google.com/specimen/Schibsted+Grotesk) font, embedded in the IEP goals module
- [Figtree](https://fonts.google.com/specimen/Figtree) font, served by Google Fonts to the deadlines module
- [Nunito](https://fonts.google.com/specimen/Nunito) font, served by Google Fonts

## License

© 2026 Doug Rakel. All rights reserved. Third-party code and media keep their own licenses.
