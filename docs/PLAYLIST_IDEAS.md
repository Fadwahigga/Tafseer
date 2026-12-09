# Playlist ideas

Suggestions for new playlists that reuse the existing pipeline (Quran Foundation
API, EveryAyah recitation, `scripts/render.py`, the scheduled upload). Ranked by
expected views, effort and the availability of free data. The common thread:
none of them needs hand-written summary lines, which is the only step in the
tafseer playlist that costs a person's time.

Written 2026-12-09. The endpoints and datasets named below were not fetched when
this was written; confirm exact URLs, fields and licences before building.

## 1. Juz Amma, one surah per video

- **What:** each ayah on its own slide with its Alafasy recitation, then the
  next, through the whole surah. Translation under the Arabic.
- **Data:** verses and Saheeh International from the v4 API already used by
  `scripts/make_episodes.py`; per-ayah audio from EveryAyah.com.
- **Effort:** one new slide template and a surah list. No writing.
- **Size:** 37 surahs (78 to 114).
- **Why:** "Surah X with English translation" is one of the most searched Quran
  queries and the demand does not fade.
- **Variant, almost free:** a memorisation (hifz) version where every ayah
  repeats 3 times before moving on. Hifz repetition videos pull steady views for
  years.

## 2. Word by word Quran

- **What:** the verse on screen, the current word highlighted while its audio
  plays, with transliteration and English meaning for that word.
- **Data:** the same v4 API returns each word's Uthmani text, transliteration
  and translation when called with `words=true` and the word fields; Quran.com
  serves a free per-word audio clip (check the audio URL field and its terms).
- **Effort:** new template with per-word timing. No writing.
- **Size:** 114 surahs, or start with Juz Amma.
- **Why:** learners and non-Arabic speakers search this constantly, and nobody
  produces it by hand at scale, so automation is a real advantage.

## 3. Rabbana duas from the Quran

- **What:** the verses that begin with "Rabbana", with recitation and
  translation. Optionally one tafsir line later, using the current format.
- **Data:** the current episode pipeline with a different ayah selection and no
  tafsir requirement.
- **Effort:** a selection list. The renderer already does the rest.
- **Size:** about 40 duas.
- **Why:** very shareable, peaks every Ramadan.

## 4. Morning and evening adhkar, and Hisn al-Muslim

- **What:** Arabic text, transliteration, English, how many times and when to
  recite, and the hadith source.
- **Data:** free JSON datasets with audio exist (the hisnmuslim.com API and
  several GitHub mirrors). Verify licence.
- **Effort:** a new template. No writing.
- **Size:** morning and evening set first (about 30), then the full book
  (about 130 chapters).
- **Why:** adhkar videos are among the highest-view evergreen Islamic content.

## 5. 40 Hadith of Imam Nawawi, then Riyad as-Salihin

- **What:** Arabic and English text per hadith with its grading and reference.
  Text slides; a free recitation of the hadith could be added later.
- **Data:** the fawazahmed0 hadith CDN is free and keyless; the sunnah.com API
  is free but needs a key request.
- **Effort:** a new text-only template. No writing.
- **Size:** 42 for Nawawi, hundreds for Riyad as-Salihin.
- **Rule:** every hadith shows its collection, number and grading on screen,
  the same way every tafseer line names its source.

## 6. 99 Names of Allah

- **What:** the name, transliteration, meaning, and an ayah where it occurs
  with its recitation.
- **Data:** free datasets on GitHub for the names; the ayah and audio from the
  current pipeline.
- **Effort:** a new template plus a names-to-ayah mapping.
- **Size:** 99 episodes.
- **Why:** popular with families and children, steady search demand.

## 7. Weekly scheduled surahs

- **What:** Al-Kahf every Friday morning, Al-Mulk every night, Ayat al-Kursi
  and the last two ayahs of Al-Baqarah.
- **Data and effort:** the same renderer as item 1, plus a cron rule in
  `.github/workflows/render.yml`.
- **Why:** recurring search demand every week.

## 8. The tafseer episodes in other languages

- **What:** the same ayah and translation slides with Urdu, Indonesian,
  Turkish, French or Bengali translation. The API also carries some tafsirs in
  those languages.
- **Data:** the v4 API translations list.
- **Effort:** the ayah and translation slides need no writing. The summary
  lines would need a human translator, or are dropped for those channels.
- **Why:** Indonesia and Pakistan alone are a bigger audience than English.

## Recommendation

Start with item 1 (plus the hifz variant), then item 2. Both are fully automatic
from data the pipeline already fetches, so the only work is one new slide
template and a selection list, and they give two playlists with 37 and 114
videos ready to schedule.

## Cautions

- Check the Quran Foundation developer terms for the word-by-word audio, and the
  hisnmuslim and hadith datasets for their licences, before monetising.
- Keep the existing sourcing rule: every hadith or dhikr shows its source and
  grading on screen.

---

# أفكار قوائم تشغيل

اقتراحات لقوائم تشغيل جديدة تعيد استخدام الخط الحالي (واجهة Quran Foundation،
تلاوة EveryAyah، سكربت `scripts/render.py`، والرفع المجدول). مرتبة حسب المشاهدات
المتوقعة والجهد وتوفر بيانات مجانية. القاسم المشترك: لا يحتاج أي منها إلى كتابة
سطور ملخص يدوياً، وهي الخطوة الوحيدة في قائمة التفسير التي تكلف وقت إنسان.

كُتب في 2026-12-09. لم يتم جلب الروابط ومجموعات البيانات المذكورة أدناه عند
الكتابة؛ تأكد من الروابط والحقول والتراخيص قبل البناء.

## 1. جزء عمّ، سورة في كل فيديو

- **ما هو:** كل آية في شريحة مستقلة مع تلاوة العفاسي، ثم التي تليها حتى نهاية
  السورة. الترجمة تحت النص العربي.
- **البيانات:** الآيات وترجمة صحيح إنترناشيونال من واجهة v4 المستخدمة أصلاً في
  `scripts/make_episodes.py`، والصوت لكل آية من EveryAyah.com.
- **الجهد:** قالب شريحة جديد وقائمة سور. لا كتابة.
- **الحجم:** 37 سورة (78 إلى 114).
- **لماذا:** "سورة كذا مع الترجمة الإنجليزية" من أكثر عمليات البحث عن القرآن
  شيوعاً، والطلب لا يتراجع.
- **نسخة إضافية بلا تكلفة تقريباً:** نسخة للحفظ تتكرر فيها كل آية 3 مرات قبل
  الانتقال. فيديوهات التكرار للحفظ تجلب مشاهدات ثابتة لسنوات.

## 2. القرآن كلمة بكلمة

- **ما هو:** الآية على الشاشة، والكلمة الحالية مظللة أثناء تشغيل صوتها، مع
  النقحرة والمعنى الإنجليزي لتلك الكلمة.
- **البيانات:** نفس واجهة v4 تعيد نص كل كلمة بالرسم العثماني ونقحرتها وترجمتها
  عند استدعائها بـ `words=true` وحقول الكلمات؛ ويقدم Quran.com مقطعاً صوتياً
  مجانياً لكل كلمة (تحقق من حقل رابط الصوت وشروطه).
- **الجهد:** قالب جديد بتوقيت لكل كلمة. لا كتابة.
- **الحجم:** 114 سورة، أو ابدأ بجزء عمّ.
- **لماذا:** المتعلمون وغير الناطقين بالعربية يبحثون عن هذا باستمرار، ولا أحد
  ينتجه يدوياً بهذا الحجم، فالأتمتة هنا ميزة حقيقية.

## 3. أدعية "ربنا" من القرآن

- **ما هو:** الآيات التي تبدأ بـ"ربنا"، مع التلاوة والترجمة. ويمكن لاحقاً إضافة
  سطر تفسير واحد بالصيغة الحالية.
- **البيانات:** خط الحلقات الحالي مع اختيار آيات مختلف ودون اشتراط التفسير.
- **الجهد:** قائمة اختيار فقط. المُصيّر يقوم بالبقية.
- **الحجم:** نحو 40 دعاء.
- **لماذا:** قابلة للمشاركة جداً، وتبلغ ذروتها كل رمضان.

## 4. أذكار الصباح والمساء، وحصن المسلم

- **ما هو:** النص العربي، النقحرة، الإنجليزية، عدد مرات الذكر ووقته، ومصدر
  الحديث.
- **البيانات:** توجد مجموعات JSON مجانية مع صوت (واجهة hisnmuslim.com وعدة نسخ
  على GitHub). تحقق من الترخيص.
- **الجهد:** قالب جديد. لا كتابة.
- **الحجم:** أذكار الصباح والمساء أولاً (نحو 30)، ثم الكتاب كاملاً (نحو 130
  باباً).
- **لماذا:** فيديوهات الأذكار من أعلى المحتوى الإسلامي الدائم مشاهدةً.

## 5. الأربعون النووية، ثم رياض الصالحين

- **ما هو:** نص الحديث بالعربية والإنجليزية مع درجته ومرجعه. شرائح نصية، ويمكن
  لاحقاً إضافة قراءة صوتية مجانية للحديث.
- **البيانات:** شبكة توزيع fawazahmed0 للحديث مجانية وبلا مفتاح؛ وواجهة
  sunnah.com مجانية لكنها تحتاج طلب مفتاح.
- **الجهد:** قالب نصي جديد. لا كتابة.
- **الحجم:** 42 للنووية، ومئات لرياض الصالحين.
- **قاعدة:** كل حديث يعرض الكتاب والرقم والدرجة على الشاشة، كما يذكر كل سطر
  تفسير مصدره.

## 6. أسماء الله الحسنى

- **ما هو:** الاسم، النقحرة، المعنى، وآية ورد فيها مع تلاوتها.
- **البيانات:** مجموعات بيانات مجانية على GitHub للأسماء؛ والآية والصوت من الخط
  الحالي.
- **الجهد:** قالب جديد مع ربط الأسماء بالآيات.
- **الحجم:** 99 حلقة.
- **لماذا:** محبوبة لدى العائلات والأطفال، وطلب بحث ثابت.

## 7. سور مجدولة أسبوعياً

- **ما هو:** الكهف كل جمعة صباحاً، الملك كل ليلة، آية الكرسي وخواتيم البقرة.
- **البيانات والجهد:** نفس مُصيّر البند 1، مع قاعدة cron في
  `.github/workflows/render.yml`.
- **لماذا:** طلب بحث متكرر كل أسبوع.

## 8. حلقات التفسير بلغات أخرى

- **ما هو:** نفس شرائح الآية والترجمة بترجمة أردية أو إندونيسية أو تركية أو
  فرنسية أو بنغالية. وتحمل الواجهة أيضاً بعض التفاسير بتلك اللغات.
- **البيانات:** قائمة الترجمات في واجهة v4.
- **الجهد:** شرائح الآية والترجمة لا تحتاج كتابة. سطور الملخص تحتاج مترجماً
  بشرياً، أو تُحذف لتلك القنوات.
- **لماذا:** إندونيسيا وباكستان وحدهما جمهور أكبر من الجمهور الإنجليزي.

## التوصية

ابدأ بالبند 1 (مع نسخة الحفظ)، ثم البند 2. كلاهما آلي بالكامل من بيانات يجلبها
الخط أصلاً، فالعمل الوحيد قالب شريحة جديد وقائمة اختيار، وتحصل على قائمتَي تشغيل
بـ37 و114 فيديو جاهزة للجدولة.

## تحذيرات

- راجع شروط مطوري Quran Foundation لصوت الكلمة بكلمة، وتراخيص مجموعات حصن المسلم
  والحديث، قبل تحقيق الدخل.
- حافظ على قاعدة التوثيق الحالية: كل حديث أو ذكر يعرض مصدره ودرجته على الشاشة.
