# MLT XML — multitrack, overlays, and reframing

Read this when an edit needs more than a single track: picture-in-picture, titles over video, logo overlays, audio on a separate track, or cropping/reframing. All examples assume the profile matches the source resolution (set `<profile>` width/height to the source — e.g. 3840x2160 for 4K, 1520x2704 for 2.7K vertical).

## Table of contents
- Multitrack structure (tractor + transitions)
- Picture-in-picture / overlay
- Title or image over video
- Separate audio track
- Reframe 16:9 → 9:16 (crop + scale)
- Frame-number reference

## Multitrack structure

A single `<playlist>` is one track. To combine tracks you wrap them in a `<tractor>` and composite with `<transition>` elements. Track 0 is the bottom (background); higher tracks composite on top.

```xml
<?xml version="1.0"?>
<mlt>
  <profile width="3840" height="2160" frame_rate_num="25" frame_rate_den="1"
           display_aspect_num="16" display_aspect_den="9"
           sample_aspect_num="1" sample_aspect_den="1"/>

  <producer id="bg" in="0" out="300">
    <property name="resource">/path/background.mp4</property>
  </producer>
  <producer id="overlay" in="0" out="300">
    <property name="resource">/path/overlay.mov</property>
  </producer>

  <playlist id="track0"><entry producer="bg" in="0" out="300"/></playlist>
  <playlist id="track1"><entry producer="overlay" in="0" out="300"/></playlist>

  <tractor id="main">
    <track producer="track0"/>
    <track producer="track1"/>
    <!-- composite track1 over track0 -->
    <transition mlt_service="qtblend">
      <property name="a_track">0</property>
      <property name="b_track">1</property>
    </transition>
    <!-- mix the audio of both tracks -->
    <transition mlt_service="mix">
      <property name="a_track">0</property>
      <property name="b_track">1</property>
      <property name="sum">1</property>
    </transition>
  </tractor>
</mlt>
```
Render: `"$MELT" project.mlt -consumer avformat:out.mp4 vcodec=libx264 crf=18 acodec=aac pix_fmt=yuv420p progressive=1`

## Picture-in-picture / overlay (position + scale)

Use `qtblend` (or `affine`) with a `rect` geometry on the top track. `rect` is `x y width height` in pixels (of the profile), with optional trailing opacity.

```xml
<transition mlt_service="qtblend">
  <property name="a_track">0</property>
  <property name="b_track">1</property>
  <property name="rect">2600 120 1100 620 1.0</property>  <!-- top-right PiP on a 4K frame -->
  <property name="compositing">0</property>
</transition>
```

## Title or image over video

An image is just a producer (`resource` = path to PNG with alpha). Composite it over the video track with `qtblend`. For text, render a PNG title (e.g. via ImageMagick or an exported Kdenlive title) and overlay it the same way — MLT also has `kdenlivetitle`, but a pre-rendered PNG is the most reliable headless route.

```xml
<producer id="title" in="0" out="100">
  <property name="resource">/path/lower-third.png</property>
</producer>
```

## Separate audio track (e.g. music bed)

```xml
<producer id="music" in="0" out="300"><property name="resource">/path/music.m4a</property></producer>
<playlist id="trackAudio"><entry producer="music" in="0" out="300"/></playlist>
<!-- add as another <track> in the tractor, then a mix transition -->
```
Lower a track's volume with a filter on its producer:
```xml
<filter mlt_service="avfilter.volume"><property name="av.volume">0.3</property></filter>
```

## Reframe 16:9 → 9:16 (crop + scale)

A consumer rescale distorts. To make a true vertical from horizontal footage, set the profile to the vertical target (e.g. 1520x2704 or 1080x1920) and crop+scale the source with avfilter. `avfilter.crop` takes `av.w av.h av.x av.y` in source pixels; the frame is then fit to the vertical profile.

```xml
<profile width="1080" height="1920" frame_rate_num="25" frame_rate_den="1"
         display_aspect_num="9" display_aspect_den="16"
         sample_aspect_num="1" sample_aspect_den="1"/>
<producer id="src" in="0" out="300">
  <property name="resource">/path/horizontal-4k.mp4</property>
  <!-- crop a 9:16 slice out of 3840x2160: width=1215, full height 2160, centred -->
  <filter mlt_service="avfilter.crop">
    <property name="av.w">1215</property>
    <property name="av.h">2160</property>
    <property name="av.x">1312</property>
    <property name="av.y">0</property>
  </filter>
</producer>
```
The cropped region is scaled to the profile automatically. Adjust `av.x` to pan the framing (0 = left edge, 3840-1215 = right edge).

## Frame-number reference

`in`/`out` and `-mix` are in frames. Convert seconds → frames with the project fps: `frames = seconds * fps`. At 25 fps, 6 seconds = 150. At 30 fps, 6 seconds = 180. Always check the source fps (`"$MELT" file.mp4 -consumer xml | grep frame_rate`) before computing in/out points.
