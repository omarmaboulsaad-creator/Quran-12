# Quran Super App v2

## The fixed-page fix
This version intentionally prevents document/page vertical scrolling. `html`, `body`, `#root`, `.app`, `.reader`, and `.page` are bounded to the viewport with `overflow:hidden`. Page navigation is an overlay. The mobile reader scales the text to the available viewport.

## Deploy frontend to Vercel
`npm install` then `npm run build`. Vercel uses `vercel.json` with output `dist`.

## AI
The browser records audio and sends it to `VITE_AI_API_BASE/v1/recite`. The separate FastAPI backend uses Faster-Whisper with word timestamps and alignment. The model is downloaded at first inference and is not bundled into Vercel.

## Important
The sample page text is a fallback/demo. For an exact 604-page Madinah Mushaf with exact page breaks and Tajweed colors, configure a licensed Quran data/font source (for example QCF V2/V4). This project does not claim the demo fallback itself is a complete licensed 604-page Quran dataset.
