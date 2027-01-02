# Re-create the seven-shot intro storyboard

The archived output is a silent 14-second storyboard from seven 768×432 stills, not an
animation (new static image every two seconds). To recreate it, install Python 3 with
Pillow and FFmpeg/libx264. Supply local fonts (the original used Playfair Display Regular
and DejaVu Sans; both are freely available, fonts not embedded or redistributed here).

```sh
python3 build_storyboard.py \
  --output /tmp/noorigin-storyboard \
  --title-font /path/to/PlayfairDisplay-Regular.ttf \
  --text-font /path/to/DejaVuSans.ttf
```

It reads the actual archived surface/dungeon plates relative to this script, writes both
boards, seven captioned cut frames, a ZIP of raw stills, and the 14-second MP4.
Different fonts or software versions can alter typography or encoded video bytes. The
original output is preserved here. Exact recreated binaries matched in the original
Linux software environment.
