#!/usr/bin/env python3
"""Fetch the text of the "Duas of the Prophets and the Righteous in the Quran" playlist from the
Quran Foundation API (free, no key).

DUAS is the well-known list of the forty "Rabbana" duas of the Quran, grouped by ayah because the
recitation comes one file per ayah: 2:286 holds three duas, 3:193, 40:7-9 and 59:10 two each, so
the forty duas are 35 videos. Duas said by the people of the Fire (23:106-107, 35:37 and others)
are left out. Each entry has a short label (the dua's opening words, in plain spelling for search),
a transliteration of that label, and who says it in the Quran.

Writes duas/duas.json with the Uthmani text and the Saheeh International translation of every
ayah. `check` (run by `fetch`) fails when a label's words are not in its ayah, or when Alafasy's
recitation of an ayah is missing on EveryAyah.com.

Usage: python scripts/make_duas.py fetch
       python scripts/make_duas.py check
"""
import concurrent.futures
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_episodes import TRANSLATION_ID, get  # noqa: E402
from make_surahs import clean, has_file  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "duas", "duas.json")
RECITER = dict(folder="Alafasy_128kbps", name_ar="مشاري راشد العفاسي", name_en="Mishary Rashid Alafasy")

# (surah, first ayah, last ayah, label, transliteration, who says it in Arabic, in English)
IBRAHIM_ISMAIL = ("إبراهيم وإسماعيل عليهما السلام", "Ibrahim and Isma'il")
ULUL_ALBAB = ("أولو الألباب", "the people of understanding")
RASIKHUN = ("الراسخون في العلم", "those firm in knowledge")
IBRAHIM = ("إبراهيم عليه السلام", "Ibrahim")
IBRAHIM_WITH = ("إبراهيم عليه السلام والذين معه", "Ibrahim and those with him")
IBAD_RAHMAN = ("عباد الرحمن", "the servants of the Most Merciful")
THRONE = ("الملائكة حملة العرش", "the angels who carry the Throne")
DUAS = [
    (2, 127, 127, "ربنا تقبل منا", "Rabbana Taqabbal Minna", *IBRAHIM_ISMAIL),
    (2, 128, 128, "ربنا واجعلنا مسلمين لك", "Rabbana Waj'alna Muslimayni Lak", *IBRAHIM_ISMAIL),
    (2, 201, 201, "ربنا آتنا في الدنيا حسنة", "Rabbana Atina Fid-Dunya Hasanah", "المؤمنون", "the believers"),
    (2, 250, 250, "ربنا أفرغ علينا صبرا", "Rabbana Afrigh 'Alayna Sabran",
     "المؤمنون مع طالوت", "the believers with Talut"),
    (2, 286, 286, "ربنا لا تؤاخذنا إن نسينا أو أخطأنا", "Rabbana La Tu'akhidhna In Nasina",
     "الرسول ﷺ والمؤمنون", "the Messenger (ﷺ) and the believers"),
    (3, 8, 8, "ربنا لا تزغ قلوبنا", "Rabbana La Tuzigh Qulubana", *RASIKHUN),
    (3, 9, 9, "ربنا إنك جامع الناس", "Rabbana Innaka Jami'un-Nas", *RASIKHUN),
    (3, 16, 16, "ربنا إننا آمنا فاغفر لنا ذنوبنا", "Rabbana Innana Amanna", "المتقون", "the righteous"),
    (3, 53, 53, "ربنا آمنا بما أنزلت", "Rabbana Amanna Bima Anzalta", "الحواريون", "the disciples of 'Isa"),
    (3, 147, 147, "ربنا اغفر لنا ذنوبنا وإسرافنا في أمرنا", "Rabbanaghfir Lana Dhunubana wa Israfana",
     "الربيون مع الأنبياء", "the godly men who fought beside the prophets"),
    (3, 191, 191, "ربنا ما خلقت هذا باطلا", "Rabbana Ma Khalaqta Hadha Batila", *ULUL_ALBAB),
    (3, 192, 192, "ربنا إنك من تدخل النار فقد أخزيته", "Rabbana Innaka Man Tudkhilin-Nar", *ULUL_ALBAB),
    (3, 193, 193, "ربنا إننا سمعنا مناديا ينادي للإيمان", "Rabbana Innana Sami'na Munadiya", *ULUL_ALBAB),
    (3, 194, 194, "ربنا وآتنا ما وعدتنا على رسلك", "Rabbana wa Atina Ma Wa'adtana", *ULUL_ALBAB),
    (5, 83, 83, "ربنا آمنا فاكتبنا مع الشاهدين", "Rabbana Amanna Faktubna Ma'ash-Shahidin",
     "الذين فاضت أعينهم لما سمعوا القرآن", "those whose eyes overflowed on hearing the Quran"),
    (5, 114, 114, "اللهم ربنا أنزل علينا مائدة من السماء", "Allahumma Rabbana Anzil 'Alayna Ma'idah",
     "عيسى ابن مريم عليه السلام", "'Isa son of Maryam"),
    (7, 23, 23, "ربنا ظلمنا أنفسنا", "Rabbana Zalamna Anfusana", "آدم وحواء عليهما السلام", "Adam and Hawwa"),
    (7, 47, 47, "ربنا لا تجعلنا مع القوم الظالمين", "Rabbana La Taj'alna Ma'al-Qawmiz-Zalimin",
     "أصحاب الأعراف", "the people of the Heights"),
    (7, 89, 89, "ربنا افتح بيننا وبين قومنا بالحق", "Rabbanaftah Baynana wa Bayna Qawmina bil-Haqq",
     "شعيب عليه السلام والذين آمنوا معه", "Shu'ayb and those who believed with him"),
    (7, 126, 126, "ربنا أفرغ علينا صبرا وتوفنا مسلمين", "Rabbana Afrigh 'Alayna Sabran wa Tawaffana Muslimin",
     "سحرة فرعون بعد إيمانهم", "Pharaoh's magicians after they believed"),
    (10, 85, 86, "ربنا لا تجعلنا فتنة للقوم الظالمين", "Rabbana La Taj'alna Fitnatan lil-Qawmiz-Zalimin",
     "قوم موسى عليه السلام", "the people of Musa"),
    (14, 38, 38, "ربنا إنك تعلم ما نخفي وما نعلن", "Rabbana Innaka Ta'lamu Ma Nukhfi wa Ma Nu'lin", *IBRAHIM),
    (14, 40, 40, "رب اجعلني مقيم الصلاة ومن ذريتي", "Rabbij'alni Muqimas-Salati wa min Dhurriyyati", *IBRAHIM),
    (14, 41, 41, "ربنا اغفر لي ولوالدي وللمؤمنين", "Rabbanaghfir Li wa li-Walidayya wa lil-Mu'minin", *IBRAHIM),
    (18, 10, 10, "ربنا آتنا من لدنك رحمة", "Rabbana Atina Min Ladunka Rahmah",
     "أصحاب الكهف", "the youths of the Cave"),
    (20, 45, 45, "ربنا إننا نخاف أن يفرط علينا", "Rabbana Innana Nakhafu An Yafruta 'Alayna",
     "موسى وهارون عليهما السلام", "Musa and Harun"),
    (23, 109, 109, "ربنا آمنا فاغفر لنا وارحمنا", "Rabbana Amanna Faghfir Lana Warhamna",
     "فريق من عباد الله", "a party of Allah's servants"),
    (25, 65, 66, "ربنا اصرف عنا عذاب جهنم", "Rabbanasrif 'Anna 'Adhaba Jahannam", *IBAD_RAHMAN),
    (25, 74, 74, "ربنا هب لنا من أزواجنا وذرياتنا قرة أعين", "Rabbana Hab Lana Min Azwajina wa Dhurriyyatina",
     *IBAD_RAHMAN),
    (40, 7, 7, "ربنا وسعت كل شيء رحمة وعلما", "Rabbana Wasi'ta Kulla Shay'in Rahmatan wa 'Ilma", *THRONE),
    (40, 8, 9, "ربنا وأدخلهم جنات عدن", "Rabbana wa Adkhilhum Jannati 'Adn", *THRONE),
    (59, 10, 10, "ربنا اغفر لنا ولإخواننا الذين سبقونا بالإيمان", "Rabbanaghfir Lana wa li-Ikhwanina",
     "الذين جاءوا من بعد المهاجرين والأنصار", "those who came after the Muhajirun and the Ansar"),
    (60, 4, 4, "ربنا عليك توكلنا وإليك أنبنا", "Rabbana 'Alayka Tawakkalna wa Ilayka Anabna", *IBRAHIM_WITH),
    (60, 5, 5, "ربنا لا تجعلنا فتنة للذين كفروا", "Rabbana La Taj'alna Fitnatan lilladhina Kafaru", *IBRAHIM_WITH),
    (66, 8, 8, "ربنا أتمم لنا نورنا واغفر لنا", "Rabbana Atmim Lana Nurana Waghfir Lana",
     "المؤمنون يوم القيامة", "the believers on the Day of Resurrection"),
]


def skeleton(s):
    """Letters only, with every alif, hamza and ya/alif-maqsura form folded, so the plain spelling of
    a label ("آتنا", "باطلا") matches the Uthmani script ("ءَاتِنَا", "بَٰطِلًا")."""
    s = re.sub(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]", "", s)
    s = re.sub(r"[اٱأإآءؤئ]", "", s)
    s = s.replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"[^ء-ي]", "", s)
    s = re.sub(r"(صل|زك|حي)وه", r"\1ه", s)  # the Uthmani waw of "ٱلصَّلَوٰة"
    return s.replace("ي", "")  # the Uthmani script drops some ya's ("نخفي" is "نُخْفِى" but "ذريتي" varies)


def fetch():
    out, chapters = [], {}
    for n, (surah, first, last, label, translit, who_ar, who_en) in enumerate(DUAS, start=1):
        if surah not in chapters:
            verses = {v["verse_key"]: v["text_uthmani"].strip()
                      for v in get("/quran/verses/uthmani", chapter_number=surah)["verses"]}
            tr = get(f"/quran/translations/{TRANSLATION_ID}", chapter_number=surah)["translations"]
            if len(tr) != len(verses):  # the chapter translation comes back in verse order without keys
                raise SystemExit(f"surah {surah}: {len(verses)} verses but {len(tr)} translations")
            ch = get(f"/chapters/{surah}", language="en")["chapter"]
            chapters[surah] = (verses, {f"{surah}:{i}": clean(t["text"]) for i, t in enumerate(tr, start=1)}, ch)
        verses, tr, ch = chapters[surah]
        ayahs = [dict(key=f"{surah}:{a}", text_ar=verses[f"{surah}:{a}"], translation_en=tr[f"{surah}:{a}"])
                 for a in range(first, last + 1)]
        for a in ayahs:
            if not a["text_ar"] or not a["translation_en"]:
                raise SystemExit(f"dua {n}: empty text for {a['key']}")
        out.append(dict(n=n, surah=surah, first=first, last=last, label_ar=label, translit=translit,
                        who_ar=who_ar, who_en=who_en, surah_name_ar=ch["name_arabic"],
                        surah_name_en=ch["name_simple"], ayahs=ayahs))
    data = dict(translation_edition="Saheeh International", reciter=RECITER,
                text_source=f"Quran Foundation API v4, quran/verses/uthmani and quran/translations/{TRANSLATION_ID}, "
                            f"retrieved {datetime.date.today().isoformat()}",
                duas=out)
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Wrote {PATH}: {len(out)} duas, {sum(len(d['ayahs']) for d in out)} ayat")


def check():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    bad = 0
    for d in data["duas"]:
        text = skeleton(" ".join(a["text_ar"] for a in d["ayahs"]))
        if skeleton(d["label_ar"]) not in text:
            print(f"LABEL NOT IN AYAH: dua {d['n']} {d['label_ar']} ({d['ayahs'][0]['key']})")
            bad += 1
    keys = [tuple(int(x) for x in a["key"].split(":")) for d in data["duas"] for a in d["ayahs"]]
    folder = data["reciter"]["folder"]
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        found = list(ex.map(lambda k: has_file(folder, *k), keys))
    for (s, a), ok in zip(keys, found):
        if not ok:
            print(f"MISSING RECITATION: {folder} {s}:{a}")
            bad += 1
    print(f"{len(data['duas'])} duas, {len(keys)} ayat checked; {bad} problem(s)")
    return 1 if bad else 0


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("fetch", "check"):
        print(__doc__)
        return 2
    if sys.argv[1] == "fetch":
        fetch()
    return check()


if __name__ == "__main__":
    sys.exit(main())
