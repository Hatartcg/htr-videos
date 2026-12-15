n49 news look (ep49-51, built 15 Dec 2026): Hadi's stream face cam (muted) full-frame or as a PIP from frame 1,
alternating face/card layouts every <=2.6 s, brand fonts via PIL raqm, smoothstep push-in 5%, gentle bob,
per-episode synthetic music (music.py: chart/record/battle), mono -16 LUFS.
mkcards.py <ep> <out_img_dir>  -> data cards;  mkspec.py <ep> <asr words json> -> spec.json;
face.mp4 = crop=576:650:<x>:0 of the 1080x1920 stream part (see used_streams.txt); mix.wav from music.py.
nbuild.py spec.json out.mp4   (FPS env for quick tests).  QA: OMP_THREAD_LIMIT=1 speeds tesseract ~100x under load.
