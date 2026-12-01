# Book reading and teaching thumbnails

Two layouts at 1280 × 720. The reading layout identifies the work and shows a still from the reading. The teaching layout previews the lesson through its examples.

| Video | Left | Right |
|---|---|---|
| Reading aloud | Author, book, chapter or scene. Gold and ivory on brown. | One frame of the reader. |
| English teaching | Topic and a brief question or outcome. Mint and ivory on green. | One example or a pair with a difference the learner can see. |
| Teacher training | Skill or classroom problem. Same layout as teaching. | One question, instruction or contrast from the demonstration. |

Set frame.path to a real reading still before rendering a production thumbnail. The present tenses and CCQ examples demonstrate the layouts.

## Windows

Open PowerShell in the folder containing reading_teaching.py. In the repository this folder is thumbnail-studio/. Pillow generates both the JPG and its 320 × 180 preview. Install it once with `py -m pip install Pillow` if needed.

```powershell
py reading_teaching.py reading-teaching/examples/king-lear.json --out work/king-lear.jpg
py reading_teaching.py reading-teaching/examples/present-tenses.json --out work/present-tenses.jpg
```

For a new video, copy a sample JSON. Set the category, title and evidence. For reading, set `frame.path` to an image path relative to the JSON file or an absolute path. `frame.center` shifts the cover crop by fractions from 0 to 1. Leave the key out to center both axes. With a wide shot, increase the first number to crop nearer the right. Teaching takes one or two example objects. A title can wrap over two lines. Use a shorter phrase when a single example line overflows.

Use the final SRT to find the point that identifies the work or demonstrates the lesson. Reuse an existing clean still, export one through Resolve, or run the bundled media tool on an MP4. The example seek offset below is illustrative.

```powershell
py media.py cues "D:/Videos/episode.srt"
py media.py frames "D:/Videos/episode.mp4" --out work/stills --at 42
```

Only finished video sampling needs FFmpeg and ffprobe. The thumbnail renderer works offline and does not control Resolve.

## Canva

Duplicate a Canva template before editing.

 
The ZIP also contains one slide per template in canva/. Import the PPTX into Canva from Uploads. The text is created in text boxes and the reading photo is a separate image. The visible headline can span two boxes. Check the typography and crop after import. For a new Canva import generated locally, install python-pptx and append `--pptx work/thumbnail.pptx` to the render command.

For reading, replace the image and edit the author, book and section. For teaching, edit the topic, headline and examples. If the lesson has one example, remove the second row and its rule, then center the first row. Export the selected page as JPG and inspect it at 320 × 180. [Canva PowerPoint import](https://www.canva.com/help/powerpoint-import/)

Give the agent [AGENT.md](AGENT.md). The repository version uses a photo placeholder for King Lear. The ZIP and Canva example show your still.
