# Channel identity: The Light | المصباح

The chosen identity (option 1 of three, "Lantern in the niche"): YouTube banner and
profile photo, plus the channel name and description in English and Arabic. Open
`index.html` to see it all on one page.

- `banner.html`: the banner at YouTube's full size, 2560 x 1440. Everything that
  matters sits inside the central safe area of 1546 x 423, which is all a phone shows.
- `avatar.html`: the profile photo at 800 x 800. YouTube crops it to a circle.
- `watermark.html`: the video watermark at 150 x 150, transparent background (render with
  `--default-background-color=00000000`).
- `preview/banner.png`, `preview/avatar.png`, `preview/watermark.png`: the same files
  rendered by headless Chrome, ready to upload.

Re-render after editing an HTML file (fonts come from Google Fonts, so stay online):

```
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$C" --headless=new --disable-gpu --hide-scrollbars --window-size=2560,1440 \
  --virtual-time-budget=8000 --screenshot=preview/banner.png "file://$PWD/banner.html"
"$C" --headless=new --disable-gpu --hide-scrollbars --window-size=800,800 \
  --virtual-time-budget=4000 --screenshot=preview/avatar.png "file://$PWD/avatar.html"
```

Upload in YouTube Studio: Customisation, Branding (picture and banner image), then
Basic info (name and description).
