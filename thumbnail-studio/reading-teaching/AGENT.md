# Reading and teaching thumbnails

Work on one video. Deliver one draft. Use the existing Resolve thumbnail handoff.

1. Read the final SRT and supplied metadata. Use the SRT to confirm what this video delivers. Record one cue or source note. Keep the approved video title.
2. **Book reading.** Use the exact book, author and section. Choose a real reading still. Prefer a frame that shows the reader and book. Export a clean viewer still in Resolve or sample the finished export near a reading cue. Reframe the still to show the face and book without covering either with text.
3. **Teaching.** Identify the learner or teacher audience. Name one concept or skill. Show one example from the lesson, or two if the distinction teaches something. Keep each label short and each sentence readable at 320 pixels. Use the one example layout when the second example would add repetition.
4. Save a job using the closest JSON under examples/. For a live job use `ready_to_render`. Keep source paths and confirmed time offsets in the job. Ask one question only if the book, section, example or required still cannot be established.
5. Run `py reading_teaching.py job.json --out thumbnail.jpg`. For an editable Canva import add `--pptx thumbnail.pptx` if python-pptx is installed. Inspect thumbnail-mobile.jpg at 320×180. Fix overflow, a blocked face or an unclear example.
6. Return the draft path, preview path and evidence. Use the existing metadata adapter after review. Optional Canva prompt follows.

## Canva prompt

Duplicate the reading or teaching template. Keep the 16:9 canvas and its two-part composition. For reading, replace the author, exact book title, section and real reading still. For teaching, replace the topic, the brief headline and the example panel. Use only lesson examples with evidence. Omit the second row and center the first when one example is enough. Give the lower-right corner room for the duration badge. Export the selected page as a JPG.

## Inside the video

For a reading, reuse the author, title and section once at the opening. Use a short fade. Let the reading carry the scene. For teaching, reveal the example when the speaker introduces it. Reveal the second when the distinction comes up. Keep those graphics above the subtitle area. Use native Resolve titles for the edit.
