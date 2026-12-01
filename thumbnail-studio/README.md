# Cross App Thumbnail Kit

The design is not one shared Canva/Figma/Affinity file. Each app has its own document format and editing model.

## Canva

Open the [Tutorial Thumbnail template in Canva](https://www.canva.com/d/3diAMCGu9XUW3s2) and the [Travel Thumbnail template in Canva](https://www.canva.com/d/3QlndQlHYay8Eo6). The travel template has two pages. Canva identifies these as editable presentations sized 1920 × 1080. The SVG import route failed, so these two designs come from Canva's design generator. Check the layouts and replace the image before posting.

## Figma

Open File → Place image or drag the SVG from templates/ into a Figma design. SVG text and vector elements import as editable layers. Replace the embedded image layer, then edit the named text and shapes. Check font substitutions.

## Affinity Photo

Open the same SVG in the current Affinity app. Save a new .afphoto copy for the project. Text and vector layers should remain editable, subject to your version's SVG import behavior. The script affinity/add-safe-guides.js uses the Affinity JavaScript scripting API. It adds a safe margin and the player duration area as a named guide layer. Hide that guide layer before export.

Affinity's current scripting feature is beta and must be enabled in Settings → Scripting. Affinity V2 does not support scripts. V2 users can open the SVG, edit it and use recorded macros for repeatable operations.

## Layout files

- templates/tutorial-result.svg is an editable example from the supplied Silver Efex comparison. It contains embedded image crops from the supplied example, so replace both with matching full-resolution frames from your video. Its comparison is illustrative. The untreated state has not been verified.
- templates/travel-city.svg uses the supplied Florence example still. Replace it with a frame from your visit.
- The city and headline text is a sample. Edit it for each video.

The SVG files are 1280 × 720. The bundled tutorial SVG embeds sample crops from the supplied image. The GitHub copies use replaceable photo boxes to keep them compact. Design copy sits away from the player duration corner. See the prompts for a short request to each app's AI.

## Prompts

The prompts are in prompts/. Keep separate source files in Canva, Figma and Affinity. Shared visual rules can match, but Canva, Figma and Affinity do not share a single live file.
