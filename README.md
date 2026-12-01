# Social Media Skills 🚀

مجموعة منتقاة من **Claude Skills و Plugins** للسوشيال ميديا، التسويق، صناعة المحتوى، الريتش، والتفاعل — مجمّعة من أفضل المستودعات المفتوحة على GitHub في مكان واحد.

> A curated collection of open-source Claude Code skills & plugins for social media, marketing, content creation, reach and engagement.

- **728 سكيل** من **30 مصدر**
- كل المصادر مرخّصة **MIT** أو **Apache-2.0** — الرخصة الأصلية محفوظة داخل كل مجلد في `vendor/`
- الصور والفيديوهات والملفات المضغوطة اتشالت عشان الحجم؛ النصوص والسكربتات زي ما هي

## التثبيت

### 1) كـ Plugin Marketplace (Claude Code)
```
/plugin marketplace add Ahmed-err/social-media
/plugin install coreyhaines31-marketingskills@social-media-skills
```
اسم كل بلاجن موجود في الجدول تحت (عمود "Plugin").

### 2) نسخ السكيلز مباشرة
```bash
git clone https://github.com/Ahmed-err/social-media
cd social-media
./install.sh                    # كل السكيلز -> ~/.claude/skills
./install.sh tiktok viral       # بس المصادر اللي اسمها فيه tiktok أو viral
TARGET=.claude/skills ./install.sh   # داخل مشروع معيّن
```
> ⚠️ تثبيت الـ728 مرة واحدة هيخلي Claude يحمّل أوصاف كتير؛ الأفضل تختار المصادر اللي محتاجها.

### 3) claude.ai
اضغط مجلد أي سكيل (اللي فيه `SKILL.md`) كـ zip وارفعه من Settings → Capabilities → Skills.

## الكتالوج

| التصنيف | المصدر | عدد السكيلز | الوصف | Plugin |
|---|---|---|---|---|
| Official | [`anthropics/knowledge-work-plugins (marketing)`](https://github.com/anthropics/knowledge-work-plugins) | 8 | البلاجن الرسمي من Anthropic: content-creation, campaign-plan, brand-review | `knowledge-work-marketing` |
| Viral | [`artemnovitckii/content-skills`](https://github.com/artemnovitckii/content-skills) | 4 | viral-hooks, storytelling, anti-ai-writing, dumbify | `artemnovitckii-content-skills` |
| Viral | [`trananhtung/viral-content-skills`](https://github.com/trananhtung/viral-content-skills) | 2 | كتابة وتقييم المحتوى بإطار STEPPS و SUCCESs | `trananhtung-viral-content-skills` |
| Viral | [`ItsRealAJ/Viral-Short-Form-Script-Skill`](https://github.com/ItsRealAJ/Viral-Short-Form-Script-Skill) | 1 | سكربتات ريلز/شورتس فايرل | `itsrealaj-viral-short-form-script-skill` |
| Viral | [`aaaronmiller/create-viral-content`](https://github.com/aaaronmiller/create-viral-content) | 1 | محتوى فايرل يبان بشري: هوكات، عناوين، thumbnails، قواعد المنصات | `aaaronmiller-create-viral-content` |
| Social | [`social-media-skills/skills`](https://github.com/social-media-skills/skills) | 106 | 106 سكيل سوشيال: استراتيجية، كتابة، فيديو، نمو، نشر، تحليلات | `social-media-skills-skills` |
| Social | [`gokulsvision/Crewm8-Social-Media-Manager-Skill-Graph`](https://github.com/gokulsvision/Crewm8-Social-Media-Manager-Skill-Graph) | 41 | 37 سكيل لمدير سوشيال ميديا (X, LinkedIn, IG, TikTok) | `gokulsvision-crewm8-social-media-manager-skill-graph` |
| Social | [`blacktwist/social-media-skills`](https://github.com/blacktwist/social-media-skills) | 14 | استراتيجية وكتابة وتحليل لمنصات النص (X, Threads, LinkedIn) | `blacktwist-social-media-skills` |
| Social | [`stevenflanagan1/social-ai-team`](https://github.com/stevenflanagan1/social-ai-team) | 10 | فريق سوشيال للمشاريع الصغيرة: براند، تقويم، كابشن، أداء | `stevenflanagan1-social-ai-team` |
| Social | [`EshaRana17/claude-social-content-skill`](https://github.com/EshaRana17/claude-social-content-skill) | 1 | إعادة تدوير المحتوى لثريدات وكاروسيل وسكربتات وتقويم | `esharana17-social-content-skill` |
| Social | [`rediumvex/social-media-caption-generator-claude`](https://github.com/rediumvex/social-media-caption-generator-claude) | 1 | كابشنات Reels/Carousel/TikTok/Threads/Shorts | `rediumvex-social-media-caption-generator` |
| Platform | [`sergebulaev/tiktok-skills`](https://github.com/sergebulaev/tiktok-skills) | 18 | تيك توك: هوك 3 ثواني، كابشن، ترندات، خطة أسبوعية | `sergebulaev-tiktok-skills` |
| Video | [`rediumvex/ai-video-generator-claude`](https://github.com/rediumvex/ai-video-generator-claude) | 10 | برومبتات فيديو AI (Seedance/Higgsfield) بهوكات فايرل | `rediumvex-ai-video-generator` |
| Research | [`ScrapeCreators/social-media-research-skills`](https://github.com/ScrapeCreators/social-media-research-skills) | 13 | بحث: بوستات outlier، تحليل تعليقات ومنافسين وترندات (يحتاج ScrapeCreators API) | `scrapecreators-social-media-research-skills` |
| Research | [`bradautomates/head-of-content`](https://github.com/bradautomates/head-of-content) | 6 | بحث محتوى وتسويق (Head of Content) | `bradautomates-head-of-content` |
| Research | [`lennoxsaint/ai-content-forensics`](https://github.com/lennoxsaint/ai-content-forensics) | 1 | تحليل استراتيجية أي يوتيوبر: عناوين، هوكات، بنية | `lennoxsaint-ai-content-forensics` |
| Publishing | [`ndesv21/socialclaw`](https://github.com/ndesv21/socialclaw) | 4 | جدولة ونشر لأكثر من 10 منصات | `ndesv21-socialclaw` |
| Publishing | [`Hao0321/claude-skill-social-post`](https://github.com/Hao0321/claude-skill-social-post) | 2 | يتعلم صوتك وينشر على FB/IG/Threads/X + تقويم 14 يوم | `hao0321-skill-social-post` |
| Publishing | [`guyaga/claude-code-social-media-skill`](https://github.com/guyaga/claude-code-social-media-skill) | 1 | نشر على كل المنصات عبر Upload Post API | `guyaga-social-media-skill` |
| Arabic | [`smeseik-ai/arabic-content-studio`](https://github.com/smeseik-ai/arabic-content-studio) | 8 | محتوى عربي: إنتاج، ثقافة، SEO، صوت البراند | `smeseik-ai-arabic-content-studio` |
| Marketing | [`kostja94/marketing-skills`](https://github.com/kostja94/marketing-skills) | 177 | 177 سكيل: SEO، سوشيال، مؤثرين، قنوات، صفحات | `kostja94-marketing-skills` |
| Marketing | [`thatrebeccarae/claude-marketing`](https://github.com/thatrebeccarae/claude-marketing) | 56 | قسم تسويق كامل: Klaviyo, Shopify, GA4, paid media | `thatrebeccarae-marketing` |
| Marketing | [`coreyhaines31/marketingskills`](https://github.com/coreyhaines31/marketingskills) | 53 | تسويق شامل: social, copywriting, CRO, SEO, launch | `coreyhaines31-marketingskills` |
| Marketing | [`alirezarezvani/claude-skills (marketing-skill)`](https://github.com/alirezarezvani/claude-skills) | 52 | 52 سكيل تسويق ومحتوى وفيديو | `alirezarezvani-marketing-skill` |
| Marketing | [`hyperfx-ai/marketing-skills`](https://github.com/hyperfx-ai/marketing-skills) | 30 | إعلانات، سوشيال، SEO، منافسين، كرييتف (Hyper MCP) | `hyperfx-ai-marketing-skills` |
| Marketing | [`BrianRWagner/ai-marketing-skills`](https://github.com/BrianRWagner/ai-marketing-skills) | 20 | 20 سكيل تسويق عملية | `brianrwagner-ai-marketing-skills` |
| Marketing | [`zubair-trabzada/ai-marketing-claude`](https://github.com/zubair-trabzada/ai-marketing-claude) | 15 | 15 سكيل: تدقيق، كوبي، إيميلات، حملات، تقويم محتوى | `zubair-trabzada-ai-marketing` |
| Marketing | [`alirezarezvani/claude-skills (marketing)`](https://github.com/alirezarezvani/claude-skills) | 7 | LinkedIn ولاندنج بيجز | `alirezarezvani-marketing-extra` |
| Ads | [`irinabuht12-oss/marketing-skills`](https://github.com/irinabuht12-oss/marketing-skills) | 49 | Google Ads, Meta Ads, SEO, AI visibility | `irinabuht12-oss-marketing-skills` |
| Frameworks | [`wondelai/skills (subset)`](https://github.com/wondelai/skills) | 17 | أطر من كتب: Contagious, Made to Stick, Influence, StoryBrand, Hooked | `wondelai-marketing-skills` |

## ملاحظات
- كل سكيل ملكية صاحبه الأصلي؛ راجع `LICENSE` و `README.md` داخل مجلده.
- بعض السكيلز محتاجة API keys لخدمات خارجية (ScrapeCreators, Upload Post, Hyper, Publora...) — مكتوب في الـREADME بتاع كل مصدر.
- اتستبعد `prateekjain98/social-media-manager-skills` لأنه بيعتمد على متصفح متخفّي للمتابعة واللايكات الآلية (تفاعل وهمي بيخالف شروط المنصات).
- اتنسخت لقطة من كل مصدر بتاريخ 2026-11-30؛ للتحديثات ارجع للمستودع الأصلي.
