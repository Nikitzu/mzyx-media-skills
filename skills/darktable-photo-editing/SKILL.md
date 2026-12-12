---
name: darktable-photo-editing
description: Use when editing, developing, color-grading, or batch-exporting photos with darktable — RAW or otherwise. Triggers on "edit this photo", "develop these RAWs", "apply my look to all these pictures", "export web/print versions", "batch process this folder", "apply a darktable style", or any request to process image files (CR2/NEF/ARW/RAF/DNG/RAW/JPG/TIFF) on disk. Drives darktable's headless `darktable-cli` engine.
---

# darktable photo editing (headless, via darktable-cli)

darktable is the user's serious free RAW developer. This skill drives its **headless engine** (`darktable-cli`) to develop, grade, and batch-export photos. It does NOT click the GUI — it processes files on disk using darktable's real processing pipeline.

## Binary

```
DT="/Applications/darktable.app/Contents/MacOS/darktable-cli"
```
Confirmed present: darktable 5.4.1. Other bundled tools live alongside it (`darktable-chart`, `darktable-generate-cache`, etc.).

## CRITICAL rules

1. **GUI lock.** `darktable-cli` cannot share the library database with the running GUI. ALWAYS pass `--core --library :memory:` so it uses a throwaway in-memory DB. This lets it run whether or not the darktable app is open. Without it you get "ERROR: database is locked".
2. **First run.** If `~/.config/darktable/` doesn't exist, tell the user to launch the darktable app once so its config/styles initialise. Styles (`.dtstyle`) referenced by name must exist in `~/.config/darktable/styles/`.
3. **Never overwrite originals.** Always export to a separate output path. RAW developing is non-destructive — the original file is never modified; edits live in `.xmp` sidecars.
4. **Confirm before large batches.** State the file count and output target before processing a whole folder.

## Invocation grammar

```
darktable-cli <input> [<xmp>] <output> [options] --core <core-options>
```
- `<input>` — a single image file OR a directory (processes every supported image in it).
- `<xmp>` — OPTIONAL sidecar describing the edit. Omit to apply darktable defaults.
- `<output>` — a file, or for directory input a pattern like `/out/$(FILE_NAME)` (darktable fills `$(FILE_NAME)`, `$(FILE_EXTENSION)`, etc.).

### Most-used options
| Option | Effect |
|---|---|
| `--width N --height N` | Max bounding box in px (aspect preserved). `0 0` = full resolution. |
| `--out-ext jpg\|png\|tif` | Output format (also inferred from output filename). |
| `--hq true` | High-quality resampling (use for final exports). |
| `--upscale false` | Don't enlarge smaller images. |
| `--style "NAME"` | Apply a named darktable style on top. |
| `--style-overwrite` | Style replaces the existing history instead of stacking. |
| `--apply-custom-presets false` | Skip user presets/Lua for predictable, fast runs. |
| `--icc-type SRGB\|ADOBERGB` | Output colour space. |

### Core options (after `--core`)
Always at minimum: `--core --library :memory:`
Add `--configdir /tmp/dt-run` to fully isolate from the user's config when needed.

## Common tasks → commands

**Develop one RAW to JPEG (darktable defaults):**
```
"$DT" photo.CR2 out.jpg --hq true --apply-custom-presets false --core --library :memory:
```

**Apply an existing edit (XMP sidecar) and export:**
```
"$DT" photo.CR2 photo.CR2.xmp out.jpg --hq true --core --library :memory:
```

**Apply a saved style (your "look") to one photo:**
```
"$DT" photo.CR2 out.jpg --style "MyLook" --style-overwrite --hq true --core --library :memory:
```

**Batch a whole folder + multiple size variants:** use the helper (`<base directory>` is the path shown as "Base directory for this skill" when the skill loads):
```
"<base directory>/scripts/dt-export.sh" <input-dir-or-file> <output-dir> [--style NAME] [--xmp FILE] [--variants web,print,social]
```
See the script header for variant definitions. Prefer the helper for any multi-file or multi-variant job; build raw commands only for one-offs the helper doesn't cover.

## Styles workflow (the user's "look")

darktable "styles" are reusable grades — the bridge between the user's taste (dialled in once in the GUI) and automated replay across many photos. The CLI replays a style; it cannot invent one from a text description.

- List installed styles: `ls ~/.config/darktable/styles/` (each is a `.dtstyle` file; the name passed to `--style` is the style's internal name, usually the filename without extension).
- The user creates a style in the GUI: edit one photo, then right-click it → *create style*.
- `--style "NAME"` resolves against the user's darktable config styles dir. This is loaded independently of the `:memory:` library, so it works alongside `--core --library :memory:`.
- First time you apply a style, verify it actually changed the output (compare a pixel or eyeball it) — if `--style` doesn't resolve, the name is wrong or the style isn't imported. Re-check `ls ~/.config/darktable/styles/` for the exact name.

## What this can and can't do

**Can:** develop RAWs, apply edits/styles, resize, convert format, set colour space, batch folders, produce web/print/social variants, generate consistent looks across many photos.
**Can't (CLI limits):** interactive masking, live slider tweaking, or inventing a grade from a description with no reference. For a *new* look, ask the user to dial it in once in the GUI and save a style — then this skill replays it across everything.

## After running
Report: how many files processed, output location, and any skipped/errored files (darktable-cli prints per-file status to stderr).
