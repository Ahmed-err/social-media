# SarmadaX brand kit

- Background: `#000F21` (rgb 0,15,33), cards `#071C36`
- Accent gradient: `#1DA1F2` → `#12D8EA`, accent text `#19C3EE`
- Arabic font: Tajawal (Google Fonts), weights 500/700/800
- Slide footer logo: `logo-horizontal-cropped.png` (64px high)
- Carousel size: 1080x1350 JPEG

Render a post: `node templates/render.js <abs path to slides.html> <abs output dir>` (run from outside the repo; needs Playwright).
Each `<section class="s">` in the HTML becomes one slide. See `posts/2026-12-09/slides.html` for the template.
