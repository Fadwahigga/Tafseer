# ربط الرفع التلقائي على يوتيوب (خطوة بخطوة)

الهدف: بعد ما يجهز GitHub الفيديو خمس مرات في اليوم (6 صباحاً، 9 صباحاً، 12 ظهراً، 3 عصراً، 6 مساءً بتوقيت الرياض)، يرفعه تلقائياً على قناتك، حلقة في كل مرة. الإعداد الحالي في ملف `.github/workflows/render.yml` هو الرفع **علني (public)**. تغيّرينه من سطر واحد (انظري الخطوة 8).

مهم: لا ترسلين أي مفتاح أو كود أو سر لأي أحد في محادثة، ولا لي. تدخلينها فقط في إعدادات GitHub Secrets.

## قبل ما تبدين
- لازم تكون القناة موجودة، ومفعّل عليها رفع الفيديوهات (قد يطلب يوتيوب توثيق الهاتف أول مرة، من https://www.youtube.com/verify).
- كل خطوات Google Cloud تسوينها من حسابك، من نفس حساب Google اللي عليه القناة.
- تحتاجين كمبيوتر فيه Python 3 للخطوة 6 (مرة وحدة بس).

## الخطوة 1: مشروع جديد في Google Cloud
1. افتحي https://console.cloud.google.com وسجلي بحساب Google حق القناة.
2. من القائمة العلوية للمشاريع اختاري **New project** وسميه مثلاً `tafseer-uploader`، ثم **Create**.

## الخطوة 2: تفعيل YouTube Data API v3
1. من القائمة: **APIs & Services** ثم **Library**.
2. ابحثي عن **YouTube Data API v3** وافتحيه ثم **Enable**.

## الخطوة 3: شاشة الموافقة (OAuth consent screen)
1. من **APIs & Services** ثم **OAuth consent screen** (أو **Google Auth Platform** في الواجهة الجديدة).
2. اختاري نوع المستخدم **Personal** إذا ظهر لك (هذا النوع لحسابك الشخصي فقط، وما ينتهي فيه الـ refresh token بعد 7 أيام، ولا يحتاج مراجعة تطبيق). إذا ما ظهر لك خيار Personal، اختاري **External**.
3. اكتبي اسم التطبيق (مثلاً Tafseer uploader) وبريدك.
4. إذا اخترتِ **External**: في **Audience** ضغطي **Publish app** عشان تصير الحالة **In production**. إذا تركتيها **Testing** فالـ refresh token ينتهي بعد 7 أيام وبيتوقف الرفع. (تطلع لك شاشة تحذير "Google hasn't verified this app" وقت الموافقة، تضغطين Advanced ثم Continue، لأن التطبيق حقك أنتِ.)
5. في **Scopes** أضيفي الصلاحيتين: `https://www.googleapis.com/auth/youtube.upload` و`https://www.googleapis.com/auth/youtube.force-ssl` (الثانية لازمة لإضافة الفيديو إلى قائمة التشغيل، ولرفع الترجمات، ولفحص القناة قبل الرفع عن فيديو بنفس العنوان).

## الخطوة 4: إنشاء OAuth client
1. **APIs & Services** ثم **Credentials** ثم **Create credentials** ثم **OAuth client ID**.
2. نوع التطبيق: **Desktop app**. الاسم أي شي. ثم **Create**.
3. بتظهر لك **Client ID** و**Client secret**. خليهم مفتوحين، تحتاجينهم في الخطوتين 5 و6. لا ترسلينهم لأحد.

## الخطوة 5: تحميل الملفات
حمّلي المستودع Tafseer على جهازك (`git clone` أو Download ZIP من GitHub) وافتحي الطرفية داخل المجلد.

## الخطوة 6: الحصول على الـ refresh token (مرة وحدة)
1. شغّلي: `python scripts/get_refresh_token.py`
2. الصقي Client ID، ثم Client secret (ما يظهر وأنتِ تكتبينه، هذا طبيعي).
3. يفتح المتصفح: اختاري حساب القناة ووافقي على الصلاحيتين (رفع الفيديو وإدارة حساب YouTube).
4. يطبع السكربت **refresh token** في الطرفية. انسخيه.
5. إذا ما طلع refresh token: افتحي https://myaccount.google.com/permissions وأزيلي وصول التطبيق، ثم أعيدي التشغيل.

## الخطوة 7: حفظ الأسرار في GitHub
في المستودع: **Settings** ثم **Secrets and variables** ثم **Actions** ثم **New repository secret**، وأضيفي ثلاثة أسرار بهذه الأسماء بالضبط:
- `YT_CLIENT_ID`
- `YT_CLIENT_SECRET`
- `YT_REFRESH_TOKEN`

بعدها امسحي الـ token من الطرفية والمحادثات والملاحظات.

كمان: **Settings** ثم **Actions** ثم **General** ثم **Workflow permissions** اختاري **Read and write permissions** (عشان يحفظ الـ workflow رقم الحلقة التالية وقائمة المرفوع).

## الخطوة 8: إعداد الخصوصية
في `.github/workflows/render.yml` السطر:
```
YOUTUBE_PRIVACY: "public"
```
(نفس الأسرار الثلاثة تخدم كل الـ workflows الخمسة: `render.yml` و`names.yml` و`surahs.yml` و`duas.yml` و`juz_amma.yml`، ولكل واحد منها سطر `YOUTUBE_PRIVACY` و`UPLOAD_TO_YOUTUBE` خاص فيه في أعلاه.)
القيم الممكنة: `public` (علني)، `unlisted` (غير مدرج)، `private` (خاص). غيّريه من هنا متى تبين.
وللإيقاف المؤقت: من **Actions** اختاري الـ workflow ثم **Disable workflow** (وارجعي فعّليه بعدين). لا تستخدمين `UPLOAD_TO_YOUTUBE: "false"` للإيقاف: التشغيل المجدول وقتها يسوي رندر بدون ما يحفظ الحالة، فالمجدول يعيد تشغيله كل ساعة على نفس الحلقة. هذا الخيار فقط لتشغيل يدوي تبين منه الفيديو في Artifacts بدون رفع.

## الخطوة 9: تجربة أولى
1. **Actions** ثم **Render and upload daily episode** ثم **Run workflow**، وخلي خانة episode فاضية عشان ياخذ الحلقة التالية من `state/next_episode.txt`. (رقم موجود في `state/uploaded.txt` ما ينرفع مرة ثانية: التشغيل ينجح بدون رفع.)
2. تأكدي أن كل الخطوات خضراء، وأن الفيديو ظهر في YouTube Studio.
3. نصيحة: أول تجربة غيّري `YOUTUBE_PRIVACY` إلى `private` أو `unlisted` عشان تتأكدين من شكل الفيديو، ثم رجّعيها `public`.

## ملاحظات
- الحصة: الرفع عبر `videos.insert` له حد يومي افتراضي 100 رفع، وكل رفع يحسب 1 (حسب صفحة الحصص في توثيق YouTube، التاريخ في آخر قسم). لكن القناة نفسها لها حد أضيق وغير ثابت: بين 2026-12-09 و2026-12-12 رفض YouTube الرفع برسالة "The user has exceeded the number of videos they may upload" لما كان قبله 10 أو 11 أو 12 رفع خلال 24 ساعة، وقبل كل رفع كان قبله 9 أو أقل. لذلك الجدول الحالي يرفع 9 يومياً (5 تفسير، 2 أسماء، 1 دعاء، 1 جزء عم)، والمجدول ما يبدأ أي رفع إلا إذا آخر 24 ساعة فيها 9 رفعات أو أقل. ولو رفض YouTube رفعاً مع ذلك، التشغيل ينتهي بنجاح بدون ما يحرّك المؤشر وبدون issue أو إيميل، ويوقف المجدول كل الرفع 3 ساعات (ملف `state/upload_pause_<workflow>.txt`)، وبعدها يعيد نفس الحلقة.
- مشاريع API غير الموثّقة ما عادت تُقفل على الخاص (حسب سجل التحديثات في توثيق YouTube)، فما تحتاجين تدقيق (audit) عشان ترفعين علني ضمن الحصة الافتراضية.
- لو فشلت خطوة الرفع برسالة `invalid_grant`: انتهى الـ token أو انلغى الوصول. كرري الخطوة 6 وحدّثي السر `YT_REFRESH_TOKEN`.
- لو فشل التشغيل برسالة "a YouTube secret is missing": الأسرار ما انحفظت بالأسماء الصحيحة.
- الفحص (check_sources) يعمل قبل الرندر والرفع. إذا فشل (أقل من مصدرين مثلاً)، ما ينرفع شي.
- لو فشل تشغيل مجدول لأي سبب: المؤشر (`state/next_episode.txt` أو `names_next.txt` أو `duas_next.txt` أو `juz_amma_next.txt`) ما يتحرك، فتشغيل المجدول (`scheduler.yml`، كل ساعة) التالي يعيد نفس الحلقة. المجدول يشغّله كل ساعة (الدقيقة 7) job في cron-job.org اسمه "Tafseer scheduler" بتوكن GitHub من نوع fine-grained (هذا المستودع فقط، صلاحية Actions: Read and write) ينتهي في 2027-12-10؛ قبلها جدّدي التوكن وحطّي الجديد في الـ header `Authorization` في نفس الـ job. مؤقّت GitHub نفسه باقٍ احتياطًا، وما تنفوّت أي حلقة. الرفع نفسه يعاد حتى ثلاث مرات عند أخطاء الشبكة أو أخطاء YouTube المؤقتة. وكل فشل يفتح issue في GitHub بعنوان "Scheduled run failed: episode N" (أو name N أو dua N أو juz amma N أو surahs <item>) ويقفل نفسه لما تنجح الحلقة. الـ issue الجديد فيه إشارة لصاحبة المستودع (@)، فيوصلك إيميل من GitHub، وكل تعليق "Failed again" بعده يوصلك كذلك. وكل جمعة قبل الساعة 6 صباحاً بتوقيت الرياض يشتغل فحص أسبوعي (`youtube_check.yml`) يقارن ملفات `state/` بالقناة، ولو لقى مشكلة يفتح issue بعنوان "YouTube check found problems" ويوصلك إيميل. الفحص ما يغيّر أي شي.
- المحتوى ما ينراجع قبل الرفع في الوضع العلني. لو تبين مراجعة قبل النشر، خلي الخصوصية `private` وانشريه يدوياً من YouTube Studio.
