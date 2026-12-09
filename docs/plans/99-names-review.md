# 99 Names of Allah: draft list for review

Draft written 2026-12-09, audited twice the same evening (a mechanical quote check, then a one-by-one reading of all 99 entries), from `names/list.json`. Every quote below was verified verbatim against the Quran Foundation API text of the named tafsir (diacritics and whitespace ignored). This document is for the qualified reviewer; the JSON file is what the pipeline will read.

## Points for the reviewer

1. **The list follows the text of Jami' at-Tirmidhi 3507 exactly.** In that narration the first name is Allah and the list has Al-Wahid followed by As-Samad, with no Al-Ahad. Popular printed lists sometimes add Al-Ahad; this draft does not. The narration is graded weak by al-Albani (and others on the hadith CDN used here); the Darussalam grade shown on sunnah.com could not be opened from this session and must be confirmed.
2. **Five names carry a review flag** (Al-Wajid, Al-Muqaddim, Al-Mani', Ar-Rashid, As-Sabur). Al-Maajid has no flag but note that it shares verse 11:73 and the same al-Sa'di passage with Al-Majid, as a related form. Three of them (Al-Wajid, Ar-Rashid, As-Sabur) occur in no verse and in no hadith other than the Tirmidhi list itself, so their hadith reference is Tirmidhi 3507 and their explanation is drawn from al-Sa'di on a verse about the related meaning. The reviewer decides whether that is acceptable or whether these entries should quote a names-specific work instead (for example al-Sa'di's treatise on the names), which the pipeline cannot verify automatically.
3. **`ayah_note` tells the viewer what the verse shows.** `name`: the name appears verbatim. `verb`: only the attribute appears, as a verb or related form. `hadith`: the name is not in the Quran; a hadith is shown instead. Please check each `verb` classification. Note Al-Khafid: 56:3 describes the Hour as lowering and raising, so it is a related form, not a verb with Allah as subject.
4. **The English rendering of each name is the channel's translation**, not a quote. Say if any rendering should change.
5. **The vocalised Arabic form** shown on the title slide is copied from the Tirmidhi text itself (field `name_ar_vocalised`), so it carries the nominative ending (الرَّحْمَنُ). Say if you prefer the form without the final vowel.
6. **Transliteration scheme:** article with a hyphen, no diacritics, apostrophe for ayn and hamza, a doubled final letter where the Arabic has a final shadda (Al-'Aliyy, Al-Waliyy, Al-Qawiyy, Al-Ghaniyy, Al-Hayy, Al-'Afuww), so that Al-Waliyy (الولي) and Al-Wali (الوالي) stay distinct; Al-Maajid (الماجد) is spelled with a double a to stay distinct from Al-Majid (المجيد).
7. **Titles over 100 characters** (Malik al-Mulk and Dhul-Jalali wal-Ikram) drop the English rendering from the title; the generator will apply that rule.
8. **Sources used:** al-Sa'di (Arabic) for most names; al-Muyassar (Arabic, King Fahd Complex) where al-Sa'di's passage on the verse does not discuss the name. Ibn Kathir was not needed. Every word of every explanation line is covered by the quoted passage (words of the verse that al-Sa'di cites inside braces count as part of his passage).
9. **Slide fit:** every explanation line was checked with the row arithmetic from `scripts/batch_tools.py`; the tallest reach about 674 px of the 880 px budget, so no line needs shortening. The Docker measurement with real fonts remains the proof before upload.

## Index

| # | Name | Transliteration | Rendering | Verse | Shown as | Source | Flag |
|---|---|---|---|---|---|---|---|
| 1 | اللَّهُ | Allah | The One True God | 1:1 | name | al-Sa'di |  |
| 2 | الرَّحْمَنُ | Ar-Rahman | The Most Merciful | 59:22 | name | al-Sa'di |  |
| 3 | الرَّحِيمُ | Ar-Rahim | The Bestower of Mercy | 59:22 | name | al-Muyassar |  |
| 4 | الْمَلِكُ | Al-Malik | The King | 59:23 | name | al-Sa'di |  |
| 5 | الْقُدُّوسُ | Al-Quddus | The Most Holy | 59:23 | name | al-Sa'di |  |
| 6 | السَّلاَمُ | As-Salam | The Source of Peace | 59:23 | name | al-Sa'di |  |
| 7 | الْمُؤْمِنُ | Al-Mu'min | The Affirmer, Granter of Security | 59:23 | name | al-Sa'di |  |
| 8 | الْمُهَيْمِنُ | Al-Muhaymin | The Overseer | 59:23 | name | al-Muyassar |  |
| 9 | الْعَزِيزُ | Al-'Aziz | The Almighty | 59:23 | name | al-Sa'di |  |
| 10 | الْجَبَّارُ | Al-Jabbar | The Compeller | 59:23 | name | al-Sa'di |  |
| 11 | الْمُتَكَبِّرُ | Al-Mutakabbir | The Supreme in Greatness | 59:23 | name | al-Sa'di |  |
| 12 | الْخَالِقُ | Al-Khaliq | The Creator | 59:24 | name | al-Sa'di |  |
| 13 | الْبَارِئُ | Al-Bari' | The Originator | 59:24 | name | al-Muyassar |  |
| 14 | الْمُصَوِّرُ | Al-Musawwir | The Fashioner of Forms | 59:24 | name | al-Muyassar |  |
| 15 | الْغَفَّارُ | Al-Ghaffar | The Ever-Forgiving | 39:5 | name | al-Sa'di |  |
| 16 | الْقَهَّارُ | Al-Qahhar | The Subduer | 39:4 | name | al-Sa'di |  |
| 17 | الْوَهَّابُ | Al-Wahhab | The Bestower | 3:8 | name | al-Sa'di |  |
| 18 | الرَّزَّاقُ | Ar-Razzaq | The Provider | 51:58 | name | al-Sa'di |  |
| 19 | الْفَتَّاحُ | Al-Fattah | The Opener, The Judge | 34:26 | name | al-Sa'di, al-Muyassar |  |
| 20 | الْعَلِيمُ | Al-'Alim | The All-Knowing | 2:32 | name | al-Sa'di |  |
| 21 | الْقَابِضُ | Al-Qabid | The Withholder | 2:245 | verb | al-Sa'di |  |
| 22 | الْبَاسِطُ | Al-Basit | The Extender | 2:245 | verb | al-Sa'di |  |
| 23 | الْخَافِضُ | Al-Khafid | The Abaser | 56:3 | verb | al-Muyassar |  |
| 24 | الرَّافِعُ | Ar-Rafi' | The Exalter | 58:11 | verb | al-Sa'di |  |
| 25 | الْمُعِزُّ | Al-Mu'izz | The Giver of Honour | 3:26 | verb | al-Sa'di |  |
| 26 | الْمُذِلُّ | Al-Mudhill | The Giver of Humiliation | 3:26 | verb | al-Sa'di |  |
| 27 | السَّمِيعُ | As-Sami' | The All-Hearing | 42:11 | name | al-Sa'di |  |
| 28 | الْبَصِيرُ | Al-Basir | The All-Seeing | 42:11 | name | al-Sa'di |  |
| 29 | الْحَكَمُ | Al-Hakam | The Judge | 6:114 | name | al-Sa'di |  |
| 30 | الْعَدْلُ | Al-'Adl | The Utterly Just | 6:115 | verb | al-Sa'di |  |
| 31 | اللَّطِيفُ | Al-Latif | The Most Subtle and Kind | 42:19 | name | al-Sa'di |  |
| 32 | الْخَبِيرُ | Al-Khabir | The All-Aware | 67:14 | name | al-Sa'di |  |
| 33 | الْحَلِيمُ | Al-Halim | The Most Forbearing | 2:235 | name | al-Sa'di |  |
| 34 | الْعَظِيمُ | Al-'Azim | The Magnificent | 2:255 | name | al-Sa'di |  |
| 35 | الْغَفُورُ | Al-Ghafur | The All-Forgiving | 39:53 | name | al-Sa'di |  |
| 36 | الشَّكُورُ | Ash-Shakur | The Most Appreciative | 35:30 | name | al-Sa'di |  |
| 37 | الْعَلِيُّ | Al-'Aliyy | The Most High | 22:62 | name | al-Sa'di |  |
| 38 | الْكَبِيرُ | Al-Kabir | The Most Great | 22:62 | name | al-Sa'di |  |
| 39 | الْحَفِيظُ | Al-Hafiz | The Preserver | 34:21 | name | al-Sa'di |  |
| 40 | الْمُقِيتُ | Al-Muqit | The Sustainer | 4:85 | name | al-Sa'di |  |
| 41 | الْحَسِيبُ | Al-Hasib | The Reckoner | 4:86 | name | al-Sa'di |  |
| 42 | الْجَلِيلُ | Al-Jalil | The Majestic | 55:78 | verb | al-Sa'di |  |
| 43 | الْكَرِيمُ | Al-Karim | The Most Generous | 82:6 | name | al-Muyassar |  |
| 44 | الرَّقِيبُ | Ar-Raqib | The Watchful | 4:1 | name | al-Sa'di |  |
| 45 | الْمُجِيبُ | Al-Mujib | The Responsive | 11:61 | name | al-Sa'di |  |
| 46 | الْوَاسِعُ | Al-Wasi' | The All-Encompassing | 2:115 | name | al-Sa'di |  |
| 47 | الْحَكِيمُ | Al-Hakim | The All-Wise | 2:32 | name | al-Sa'di |  |
| 48 | الْوَدُودُ | Al-Wadud | The Most Loving | 85:14 | name | al-Sa'di |  |
| 49 | الْمَجِيدُ | Al-Majid | The Most Glorious | 11:73 | name | al-Sa'di |  |
| 50 | الْبَاعِثُ | Al-Ba'ith | The Resurrector | 22:7 | verb | al-Muyassar |  |
| 51 | الشَّهِيدُ | Ash-Shahid | The Witness | 5:117 | name | al-Sa'di |  |
| 52 | الْحَقُّ | Al-Haqq | The Truth | 22:62 | name | al-Sa'di |  |
| 53 | الْوَكِيلُ | Al-Wakil | The Trustee | 3:173 | name | al-Sa'di |  |
| 54 | الْقَوِيُّ | Al-Qawiyy | The All-Strong | 42:19 | name | al-Sa'di |  |
| 55 | الْمَتِينُ | Al-Matin | The Firm | 51:58 | name | al-Sa'di |  |
| 56 | الْوَلِيُّ | Al-Waliyy | The Protecting Friend | 42:9 | name | al-Sa'di |  |
| 57 | الْحَمِيدُ | Al-Hamid | The Praiseworthy | 35:15 | name | al-Sa'di |  |
| 58 | الْمُحْصِي | Al-Muhsi | The Reckoner of All | 72:28 | verb | al-Muyassar |  |
| 59 | الْمُبْدِئُ | Al-Mubdi' | The Originator | 85:13 | verb | al-Sa'di |  |
| 60 | الْمُعِيدُ | Al-Mu'id | The Restorer | 85:13 | verb | al-Sa'di |  |
| 61 | الْمُحْيِي | Al-Muhyi | The Giver of Life | 30:50 | name | al-Sa'di |  |
| 62 | الْمُمِيتُ | Al-Mumit | The Bringer of Death | 15:23 | verb | al-Sa'di |  |
| 63 | الْحَىُّ | Al-Hayy | The Ever-Living | 3:2 | name | al-Sa'di |  |
| 64 | الْقَيُّومُ | Al-Qayyum | The Self-Subsisting Sustainer | 3:2 | name | al-Sa'di |  |
| 65 | الْوَاجِدُ | Al-Wajid | The Finder | hadith: Jami' at-Tirmidhi 3507 | hadith | al-Sa'di on 35:15 | yes |
| 66 | الْمَاجِدُ | Al-Maajid | The Noble | 11:73 | verb | al-Sa'di |  |
| 67 | الْوَاحِدُ | Al-Wahid | The One | 2:163 | name | al-Sa'di |  |
| 68 | الصَّمَدُ | As-Samad | The Self-Sufficient Master | 112:2 | name | al-Sa'di |  |
| 69 | الْقَادِرُ | Al-Qadir | The All-Capable | 6:65 | name | al-Sa'di |  |
| 70 | الْمُقْتَدِرُ | Al-Muqtadir | The All-Powerful | 18:45 | name | al-Muyassar |  |
| 71 | الْمُقَدِّمُ | Al-Muqaddim | The One Who Brings Forward | hadith: Sahih al-Bukhari 1120 | hadith | al-Sa'di on 6:165 | yes |
| 72 | الْمُؤَخِّرُ | Al-Mu'akhkhir | The One Who Delays | 14:42 | verb | al-Sa'di |  |
| 73 | الأَوَّلُ | Al-Awwal | The First | 57:3 | name | al-Sa'di |  |
| 74 | الآخِرُ | Al-Akhir | The Last | 57:3 | name | al-Sa'di |  |
| 75 | الظَّاهِرُ | Az-Zahir | The Manifest | 57:3 | name | al-Sa'di |  |
| 76 | الْبَاطِنُ | Al-Batin | The Hidden | 57:3 | name | al-Sa'di |  |
| 77 | الْوَالِي | Al-Wali | The Governor | 13:11 | name | al-Sa'di |  |
| 78 | الْمُتَعَالِي | Al-Muta'ali | The Supremely Exalted | 13:9 | name | al-Sa'di |  |
| 79 | الْبَرُّ | Al-Barr | The Most Kind | 52:28 | name | al-Sa'di |  |
| 80 | التَّوَّابُ | At-Tawwab | The Acceptor of Repentance | 2:37 | name | al-Sa'di |  |
| 81 | الْمُنْتَقِمُ | Al-Muntaqim | The Avenger | 32:22 | verb | al-Sa'di |  |
| 82 | الْعَفُوُّ | Al-'Afuww | The Pardoner | 22:60 | name | al-Sa'di |  |
| 83 | الرَّءُوفُ | Ar-Ra'uf | The Most Compassionate | 2:143 | name | al-Sa'di |  |
| 84 | مَالِكُ الْمُلْكِ | Malik al-Mulk | Owner of All Sovereignty | 3:26 | name | al-Sa'di |  |
| 85 | ذُو الْجَلاَلِ وَالإِكْرَامِ | Dhul-Jalali wal-Ikram | Lord of Majesty and Honour | 55:27 | name | al-Sa'di |  |
| 86 | الْمُقْسِطُ | Al-Muqsit | The Equitable | 3:18 | verb | al-Sa'di |  |
| 87 | الْجَامِعُ | Al-Jami' | The Gatherer | 3:9 | name | al-Muyassar |  |
| 88 | الْغَنِيُّ | Al-Ghaniyy | The Self-Sufficient | 35:15 | name | al-Sa'di |  |
| 89 | الْمُغْنِي | Al-Mughni | The Enricher | 53:48 | verb | al-Sa'di |  |
| 90 | الْمَانِعُ | Al-Mani' | The Withholder | hadith: Sahih al-Bukhari 844 | hadith | al-Sa'di on 10:107 | yes |
| 91 | الضَّارُّ | Ad-Darr | The Bringer of Harm | 10:107 | verb | al-Sa'di |  |
| 92 | النَّافِعُ | An-Nafi' | The Bringer of Benefit | 10:107 | verb | al-Sa'di |  |
| 93 | النُّورُ | An-Nur | The Light | 24:35 | name | al-Sa'di |  |
| 94 | الْهَادِي | Al-Hadi | The Guide | 25:31 | name | al-Sa'di |  |
| 95 | الْبَدِيعُ | Al-Badi' | The Incomparable Originator | 2:117 | name | al-Sa'di |  |
| 96 | الْبَاقِي | Al-Baqi | The Everlasting | 55:27 | verb | al-Sa'di |  |
| 97 | الْوَارِثُ | Al-Warith | The Inheritor | 15:23 | verb | al-Sa'di |  |
| 98 | الرَّشِيدُ | Ar-Rashid | The Guide to the Right Way | hadith: Jami' at-Tirmidhi 3507 | hadith | al-Sa'di on 18:17 | yes |
| 99 | الصَّبُورُ | As-Sabur | The Most Patient | hadith: Jami' at-Tirmidhi 3507 | hadith | al-Sa'di on 35:45 | yes |

## The 99 entries

### 1. اللَّهُ (Allah, The One True God)
- **Verse:** 1:1 (Al-Fatihah), shown as `name`
  - بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ
  - In the name of Allāh, the Entirely Merciful, the Especially Merciful.
- **Explanation (ar):** الله هو المألوه المعبود، المستحق لإفراده بالعبادة، لما اتصف به من صفات الألوهية وهي صفات الكمال.
- **Explanation (en):** Allah is the One worshipped and alone deserving of worship, because He possesses the attributes of divinity, which are the attributes of perfection.
- **Quote, al-Sa'di:** هو المألوه المعبود, المستحق لإفراده بالعبادة, لما اتصف به من صفات الألوهية وهي صفات الكمال

### 2. الرَّحْمَنُ (Ar-Rahman, The Most Merciful)
- **Verse:** 59:22 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ۖ عَـٰلِمُ ٱلْغَيْبِ وَٱلشَّهَـٰدَةِ ۖ هُوَ ٱلرَّحْمَـٰنُ ٱلرَّحِيمُ
  - He is Allāh, other than whom there is no deity, Knower of the unseen and the witnessed. He is the Entirely Merciful, the Especially Merciful.
- **Explanation (ar):** الرحمن: ذو الرحمة العامة التي وسعت كل شيء ووصلت إلى كل حي.
- **Explanation (en):** Ar-Rahman: the One whose all-embracing mercy encompasses everything and reaches every living being.
- **Quote, al-Sa'di:** وبعموم رحمته التي وسعت كل شيء ووصلت إلى كل حي

### 3. الرَّحِيمُ (Ar-Rahim, The Bestower of Mercy)
- **Verse:** 59:22 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ۖ عَـٰلِمُ ٱلْغَيْبِ وَٱلشَّهَـٰدَةِ ۖ هُوَ ٱلرَّحْمَـٰنُ ٱلرَّحِيمُ
  - He is Allāh, other than whom there is no deity, Knower of the unseen and the witnessed. He is the Entirely Merciful, the Especially Merciful.
- **Explanation (ar):** الرحيم: الذي يخص أهل الإيمان به برحمته، بعد أن وسعت رحمته العامة كل شيء.
- **Explanation (en):** Ar-Rahim: the One especially merciful to those who believe in Him, while His general mercy embraces all things.
- **Quote, al-Muyassar:** هو الرحمن الذي وسعت رحمته كل شيء، الرحيم بأهل الإيمان به

### 4. الْمَلِكُ (Al-Malik, The King)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** الملك: المالك لجميع الممالك، فالعالم العلوي والسفلي وأهله كلهم مماليك لله، فقراء إليه مدبَّرون بأمره.
- **Explanation (en):** Al-Malik: the Owner of all dominion. The higher and lower worlds and all within them belong to Him, dependent on Him and governed by Him.
- **Quote, al-Sa'di:** وأنه المالك لجميع الممالك، فالعالم العلوي والسفلي وأهله، الجميع، مماليك لله، فقراء مدبرون

### 5. الْقُدُّوسُ (Al-Quddus, The Most Holy)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** القدوس: المنزَّه عن كل نقص، المعظَّم في أوصافه وجلاله.
- **Explanation (en):** Al-Quddus: the One free of every imperfection, exalted and glorified in His attributes and majesty.
- **Quote, al-Sa'di:** لأن القدوس يدل على التنزيه عن كل نقص، والتعظيم لله في أوصافه وجلاله

### 6. السَّلاَمُ (As-Salam, The Source of Peace)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** السلام: السالم من كل عيب وآفة ونقص، المعظَّم الممجَّد.
- **Explanation (en):** As-Salam: the One free from every defect, harm and deficiency, the Exalted and Glorified.
- **Quote, al-Sa'di:** المقدس السالم من كل عيب وآفة ونقص، المعظم الممجد

### 7. الْمُؤْمِنُ (Al-Mu'min, The Affirmer, Granter of Security)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** المؤمن: المصدِّق لرسله وأنبيائه فيما جاءوا به، بالآيات البينات والبراهين القاطعات.
- **Explanation (en):** Al-Mu'min: the One who affirms the truth of His messengers and prophets with clear signs and decisive proofs.
- **Quote, al-Sa'di:** المصدق لرسله وأنبيائه بما جاءوا به، بالآيات البينات، والبراهين القاطعات، والحجج الواضحات

### 8. الْمُهَيْمِنُ (Al-Muhaymin, The Overseer)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** المهيمن: الرقيب على كل خلقه في أعمالهم.
- **Explanation (en):** Al-Muhaymin: the Watcher over all His creation in everything they do.
- **Quote, al-Muyassar:** الرقيب على كل خلقه في أعمالهم

### 9. الْعَزِيزُ (Al-'Aziz, The Almighty)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** العزيز: الذي لا يُغالَب ولا يُمانَع، قهر كل شيء وخضع له كل شيء.
- **Explanation (en):** Al-'Aziz: the One who can never be overcome or resisted. He has subdued all things and all things submit to Him.
- **Quote, al-Sa'di:** الذي لا يغالب ولا يمانع، بل قد قهر كل شيء، وخضع له كل شيء

### 10. الْجَبَّارُ (Al-Jabbar, The Compeller)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** الجبار: الذي قهر جميع العباد وأذعن له سائر الخلق، وهو الذي يجبر الكسير ويغني الفقير.
- **Explanation (en):** Al-Jabbar: the One to whom all servants are subdued and all creation submits, and who mends the broken and enriches the poor.
- **Quote, al-Sa'di:** الذي قهر جميع العباد، وأذعن له سائر الخلق، الذي يجبر الكسير، ويغني الفقير

### 11. الْمُتَكَبِّرُ (Al-Mutakabbir, The Supreme in Greatness)
- **Verse:** 59:23 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلَّذِى لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْمَلِكُ ٱلْقُدُّوسُ ٱلسَّلَـٰمُ ٱلْمُؤْمِنُ ٱلْمُهَيْمِنُ ٱلْعَزِيزُ ٱلْجَبَّارُ ٱلْمُتَكَبِّرُ ۚ سُبْحَـٰنَ ٱللَّهِ عَمَّا يُشْرِكُونَ
  - He is Allāh, other than whom there is no deity, the Sovereign, the Pure, the Perfection, the Grantor of Security, the Overseer, the Exalted in Might, the Compeller, the Superior. Exalted is Allāh above whatever they associate with Him.
- **Explanation (ar):** المتكبر: الذي له الكبرياء والعظمة، المتنزِّه عن جميع العيوب والظلم والجور.
- **Explanation (en):** Al-Mutakabbir: the One to whom all greatness and majesty belong, far above every defect, injustice and wrong.
- **Quote, al-Sa'di:** الذي له الكبرياء والعظمة، المتنزه عن جميع العيوب والظلم والجور

### 12. الْخَالِقُ (Al-Khaliq, The Creator)
- **Verse:** 59:24 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلْخَـٰلِقُ ٱلْبَارِئُ ٱلْمُصَوِّرُ ۖ لَهُ ٱلْأَسْمَآءُ ٱلْحُسْنَىٰ ۚ يُسَبِّحُ لَهُۥ مَا فِى ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۖ وَهُوَ ٱلْعَزِيزُ ٱلْحَكِيمُ
  - He is Allāh, the Creator, the Producer, the Fashioner; to Him belong the best names. Whatever is in the heavens and earth is exalting Him. And He is the Exalted in Might, the Wise.
- **Explanation (ar):** الخالق: خالق جميع المخلوقات، وقد انفرد الله بالخلق والتدبير والتقدير، لم يشاركه فيه مشارك.
- **Explanation (en):** Al-Khaliq: the Creator of all creation. Creating, governing and decreeing belong to Allah alone, with no partner in any of it.
- **Quote, al-Sa'di:** لجميع المخلوقات
- **Quote, al-Sa'di:** وهذه الأسماء متعلقة بالخلق والتدبير والتقدير، وأن ذلك كله قد انفرد الله به، لم يشاركه فيه مشارك

### 13. الْبَارِئُ (Al-Bari', The Originator)
- **Verse:** 59:24 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلْخَـٰلِقُ ٱلْبَارِئُ ٱلْمُصَوِّرُ ۖ لَهُ ٱلْأَسْمَآءُ ٱلْحُسْنَىٰ ۚ يُسَبِّحُ لَهُۥ مَا فِى ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۖ وَهُوَ ٱلْعَزِيزُ ٱلْحَكِيمُ
  - He is Allāh, the Creator, the Producer, the Fashioner; to Him belong the best names. Whatever is in the heavens and earth is exalting Him. And He is the Exalted in Might, the Wise.
- **Explanation (ar):** البارئ: المنشئ الموجد لخلقه على مقتضى حكمته.
- **Explanation (en):** Al-Bari': the One who brings His creation into existence, originating it according to His wisdom.
- **Quote, al-Muyassar:** البارئ المنشئ الموجد لهم على مقتضى حكمته

### 14. الْمُصَوِّرُ (Al-Musawwir, The Fashioner of Forms)
- **Verse:** 59:24 (Al-Hashr), shown as `name`
  - هُوَ ٱللَّهُ ٱلْخَـٰلِقُ ٱلْبَارِئُ ٱلْمُصَوِّرُ ۖ لَهُ ٱلْأَسْمَآءُ ٱلْحُسْنَىٰ ۚ يُسَبِّحُ لَهُۥ مَا فِى ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۖ وَهُوَ ٱلْعَزِيزُ ٱلْحَكِيمُ
  - He is Allāh, the Creator, the Producer, the Fashioner; to Him belong the best names. Whatever is in the heavens and earth is exalting Him. And He is the Exalted in Might, the Wise.
- **Explanation (ar):** المصور: الذي يصوِّر خلقه كيف يشاء.
- **Explanation (en):** Al-Musawwir: the One who gives His creation its forms however He wills.
- **Quote, al-Muyassar:** المصوِّر خلقه كيف يشاء

### 15. الْغَفَّارُ (Al-Ghaffar, The Ever-Forgiving)
- **Verse:** 39:5 (Az-Zumar), shown as `name`
  - خَلَقَ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضَ بِٱلْحَقِّ ۖ يُكَوِّرُ ٱلَّيْلَ عَلَى ٱلنَّهَارِ وَيُكَوِّرُ ٱلنَّهَارَ عَلَى ٱلَّيْلِ ۖ وَسَخَّرَ ٱلشَّمْسَ وَٱلْقَمَرَ ۖ كُلٌّ يَجْرِى لِأَجَلٍ مُّسَمًّى ۗ أَلَا هُوَ ٱلْعَزِيزُ ٱلْغَفَّـٰرُ
  - He created the heavens and earth in truth. He wraps the night over the day and wraps the day over the night and has subjected the sun and the moon, each running [its course] for a specified term. Unquestionably, He is the Exalted in Might, the Perpetual Forgiver.
- **Explanation (ar):** الغفار: غفّار ذنوب عباده التوابين المؤمنين، حتى من أشرك به ثم تاب وأناب.
- **Explanation (en):** Al-Ghaffar: the Ever-Forgiving of the sins of His repentant believing servants, even one who associated others with Him and then turned back to Him.
- **Quote, al-Sa'di:** لذنوب عباده التوابين المؤمنين
- **Quote, al-Sa'di:** الغفار لمن أشرك به بعد ما رأى من آياته العظيمة، ثم تاب وأناب

### 16. الْقَهَّارُ (Al-Qahhar, The Subduer)
- **Verse:** 39:4 (Az-Zumar), shown as `name`
  - لَّوْ أَرَادَ ٱللَّهُ أَن يَتَّخِذَ وَلَدًا لَّٱصْطَفَىٰ مِمَّا يَخْلُقُ مَا يَشَآءُ ۚ سُبْحَـٰنَهُۥ ۖ هُوَ ٱللَّهُ ٱلْوَٰحِدُ ٱلْقَهَّارُ
  - If Allāh had intended to take a son, He could have chosen from what He creates whatever He willed. Exalted is He; He is Allāh, the One, the Prevailing.
- **Explanation (ar):** القهار: قاهر جميع العالم العلوي والسفلي، فالواحد لا يكون إلا قهاراً، والقهار لا يكون إلا واحداً.
- **Explanation (en):** Al-Qahhar: the Subduer of the entire higher and lower worlds. Only the One can be the Subduer, and the Subduer can only be One.
- **Quote, al-Sa'di:** القهار لجميع العالم العلوي والسفلي
- **Quote, al-Sa'di:** فالواحد لا يكون إلا قهارا، والقهار لا يكون إلا واحدا

### 17. الْوَهَّابُ (Al-Wahhab, The Bestower)
- **Verse:** 3:8 (Ali 'Imran), shown as `name`
  - رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِن لَّدُنكَ رَحْمَةً ۚ إِنَّكَ أَنتَ ٱلْوَهَّابُ
  - [Who say], "Our Lord, let not our hearts deviate after You have guided us and grant us from Yourself mercy. Indeed, You are the Bestower.
- **Explanation (ar):** الوهاب: واسع العطايا والهبات، كثير الإحسان، الذي عمّ جوده جميع البريات.
- **Explanation (en):** Al-Wahhab: vast in His gifts and bestowals, abundant in kindness, whose generosity reaches all of creation.
- **Quote, al-Sa'di:** واسع العطايا والهبات، كثير الإحسان الذي عم جودك جميع البريات

### 18. الرَّزَّاقُ (Ar-Razzaq, The Provider)
- **Verse:** 51:58 (Adh-Dhariyat), shown as `name`
  - إِنَّ ٱللَّهَ هُوَ ٱلرَّزَّاقُ ذُو ٱلْقُوَّةِ ٱلْمَتِينُ
  - Indeed, it is Allāh who is the [continual] Provider, the firm possessor of strength.
- **Explanation (ar):** الرزاق: كثير الرزق، فما من دابة في الأرض ولا في السماء إلا على الله رزقها، ويعلم مستقرها ومستودعها.
- **Explanation (en):** Ar-Razzaq: abundant in provision. No creature on earth or in the heavens exists except that its provision is upon Allah, and He knows where it dwells and where it rests.
- **Quote, al-Sa'di:** كثير الرزق، الذي ما من دابة في الأرض ولا في السماء إلا على الله رزقها، ويعلم مستقرها ومستودعها

### 19. الْفَتَّاحُ (Al-Fattah, The Opener, The Judge)
- **Verse:** 34:26 (Saba), shown as `name`
  - قُلْ يَجْمَعُ بَيْنَنَا رَبُّنَا ثُمَّ يَفْتَحُ بَيْنَنَا بِٱلْحَقِّ وَهُوَ ٱلْفَتَّاحُ ٱلْعَلِيمُ
  - Say, "Our Lord will bring us together; then He will judge between us in truth. And He is the Knowing Judge."
- **Explanation (ar):** الفتاح: الحاكم بين خلقه، يحكم حكماً يتبين به الصادق من الكاذب، والمستحق للثواب من المستحق للعقاب.
- **Explanation (en):** Al-Fattah: the Judge between His creation, whose judgement makes clear the truthful from the liar and who deserves reward from who deserves punishment.
- **Quote, al-Sa'di:** يحكم بيننا حكما, يتبين به الصادق من الكاذب, والمستحق للثواب, من المستحق للعقاب
- **Quote, al-Muyassar:** وهو الفتَّاح الحاكم بين خلقه

### 20. الْعَلِيمُ (Al-'Alim, The All-Knowing)
- **Verse:** 2:32 (Al-Baqarah), shown as `name`
  - قَالُوا۟ سُبْحَـٰنَكَ لَا عِلْمَ لَنَآ إِلَّا مَا عَلَّمْتَنَآ ۖ إِنَّكَ أَنتَ ٱلْعَلِيمُ ٱلْحَكِيمُ
  - They said, "Exalted are You; we have no knowledge except what You have taught us. Indeed, it is You who is the Knowing, the Wise."
- **Explanation (ar):** العليم: الذي أحاط علماً بكل شيء، فلا يغيب عنه مثقال ذرة في السماوات والأرض، ولا أصغر من ذلك ولا أكبر.
- **Explanation (en):** Al-'Alim: the One whose knowledge encompasses everything. Not an atom's weight in the heavens or the earth escapes Him, nor anything smaller or greater.
- **Quote, al-Sa'di:** العليم الذي أحاط علما بكل شيء, فلا يغيب عنه ولا يعزب مثقال ذرة في السماوات والأرض, ولا أصغر من ذلك ولا أكبر

### 21. الْقَابِضُ (Al-Qabid, The Withholder)
- **Verse:** 2:245 (Al-Baqarah), shown as `verb`
  - مَّن ذَا ٱلَّذِى يُقْرِضُ ٱللَّهَ قَرْضًا حَسَنًا فَيُضَـٰعِفَهُۥ لَهُۥٓ أَضْعَافًا كَثِيرَةً ۚ وَٱللَّهُ يَقْبِضُ وَيَبْصُۜطُ وَإِلَيْهِ تُرْجَعُونَ
  - Who is it that would loan Allāh a goodly loan so He may multiply it for him many times over? And it is Allāh who withholds and grants abundance, and to Him you will be returned.
- **Explanation (ar):** القابض: الذي يقبض الرزق عمن يشاء، فالتصرف كله بيديه ومدار الأمور راجع إليه.
- **Explanation (en):** Al-Qabid: the One who withholds provision from whom He wills. All disposal of affairs is in His hands and everything returns to Him.
- **Quote, al-Sa'di:** يوسع الرزق على من يشاء ويقبضه عمن يشاء، فالتصرف كله بيديه ومدار الأمور راجع إليه

### 22. الْبَاسِطُ (Al-Basit, The Extender)
- **Verse:** 2:245 (Al-Baqarah), shown as `verb`
  - مَّن ذَا ٱلَّذِى يُقْرِضُ ٱللَّهَ قَرْضًا حَسَنًا فَيُضَـٰعِفَهُۥ لَهُۥٓ أَضْعَافًا كَثِيرَةً ۚ وَٱللَّهُ يَقْبِضُ وَيَبْصُۜطُ وَإِلَيْهِ تُرْجَعُونَ
  - Who is it that would loan Allāh a goodly loan so He may multiply it for him many times over? And it is Allāh who withholds and grants abundance, and to Him you will be returned.
- **Explanation (ar):** الباسط: الذي يوسع الرزق على من يشاء، فالإمساك لا يبسط الرزق والإنفاق لا يقبضه.
- **Explanation (en):** Al-Basit: the One who extends provision to whom He wills. Hoarding does not increase provision and spending does not reduce it.
- **Quote, al-Sa'di:** يوسع الرزق على من يشاء ويقبضه عمن يشاء
- **Quote, al-Sa'di:** فالإمساك لا يبسط الرزق، والإنفاق لا يقبضه

### 23. الْخَافِضُ (Al-Khafid, The Abaser)
- **Verse:** 56:3 (Al-Waqi'ah), shown as `verb`
  - خَافِضَةٌ رَّافِعَةٌ
  - It will bring down [some] and raise up [others].
- **Explanation (ar):** الخافض: القيامة خافضة لأعداء الله في النار، رافعة لأوليائه في الجنة.
- **Explanation (en):** Al-Khafid: on the Day of Resurrection the enemies of Allah are brought low into the Fire while His friends are raised into Paradise.
- **Quote, al-Muyassar:** إذا قامت القيامة، ليس لقيامها أحد يكذِّب به، هي خافضة لأعداء الله في النار، رافعة لأوليائه في الجنة

### 24. الرَّافِعُ (Ar-Rafi', The Exalter)
- **Verse:** 58:11 (Al-Mujadila), shown as `verb`
  - يَـٰٓأَيُّهَا ٱلَّذِينَ ءَامَنُوٓا۟ إِذَا قِيلَ لَكُمْ تَفَسَّحُوا۟ فِى ٱلْمَجَـٰلِسِ فَٱفْسَحُوا۟ يَفْسَحِ ٱللَّهُ لَكُمْ ۖ وَإِذَا قِيلَ ٱنشُزُوا۟ فَٱنشُزُوا۟ يَرْفَعِ ٱللَّهُ ٱلَّذِينَ ءَامَنُوا۟ مِنكُمْ وَٱلَّذِينَ أُوتُوا۟ ٱلْعِلْمَ دَرَجَـٰتٍ ۚ وَٱللَّهُ بِمَا تَعْمَلُونَ خَبِيرٌ
  - O you who have believed, when you are told, "Space yourselves" in assemblies, then make space; Allāh will make space for you. And when you are told, "Arise," then arise; Allāh will raise those who have believed among you and those who were given knowledge, by degrees. And Allāh is Aware of what you do.
- **Explanation (ar):** الرافع: يرفع الله أهل العلم والإيمان درجات بحسب ما خصهم به من العلم والإيمان.
- **Explanation (en):** Ar-Rafi': Allah raises the people of knowledge and faith in rank, according to the knowledge and faith He has granted them.
- **Quote, al-Sa'di:** والله تعالى يرفع أهل العلم والإيمان درجات بحسب ما خصهم الله به، من العلم والإيمان

### 25. الْمُعِزُّ (Al-Mu'izz, The Giver of Honour)
- **Verse:** 3:26 (Ali 'Imran), shown as `verb`
  - قُلِ ٱللَّهُمَّ مَـٰلِكَ ٱلْمُلْكِ تُؤْتِى ٱلْمُلْكَ مَن تَشَآءُ وَتَنزِعُ ٱلْمُلْكَ مِمَّن تَشَآءُ وَتُعِزُّ مَن تَشَآءُ وَتُذِلُّ مَن تَشَآءُ ۖ بِيَدِكَ ٱلْخَيْرُ ۖ إِنَّكَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ
  - Say, "O Allāh, Owner of Sovereignty, You give sovereignty to whom You will and You take sovereignty away from whom You will. You honor whom You will and You humble whom You will. In Your hand is [all] good. Indeed, You are over all things competent.
- **Explanation (ar):** المعز: الذي يعز من يشاء، وعزّه لعباده يكون بطاعتهم له.
- **Explanation (en):** Al-Mu'izz: the One who grants honour to whom He wills, and honour comes through obedience to Him.
- **Quote, al-Sa'di:** { وتعز من تشاء } بطاعتك { وتذل من تشاء } بمعصيتك

### 26. الْمُذِلُّ (Al-Mudhill, The Giver of Humiliation)
- **Verse:** 3:26 (Ali 'Imran), shown as `verb`
  - قُلِ ٱللَّهُمَّ مَـٰلِكَ ٱلْمُلْكِ تُؤْتِى ٱلْمُلْكَ مَن تَشَآءُ وَتَنزِعُ ٱلْمُلْكَ مِمَّن تَشَآءُ وَتُعِزُّ مَن تَشَآءُ وَتُذِلُّ مَن تَشَآءُ ۖ بِيَدِكَ ٱلْخَيْرُ ۖ إِنَّكَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ
  - Say, "O Allāh, Owner of Sovereignty, You give sovereignty to whom You will and You take sovereignty away from whom You will. You honor whom You will and You humble whom You will. In Your hand is [all] good. Indeed, You are over all things competent.
- **Explanation (ar):** المذل: الذي يذل من يشاء، والذل يكون بمعصيته.
- **Explanation (en):** Al-Mudhill: the One who humbles whom He wills, and humiliation comes through disobedience to Him.
- **Quote, al-Sa'di:** { وتعز من تشاء } بطاعتك { وتذل من تشاء } بمعصيتك

### 27. السَّمِيعُ (As-Sami', The All-Hearing)
- **Verse:** 42:11 (Ash-Shuraa), shown as `name`
  - فَاطِرُ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۚ جَعَلَ لَكُم مِّنْ أَنفُسِكُمْ أَزْوَٰجًا وَمِنَ ٱلْأَنْعَـٰمِ أَزْوَٰجًا ۖ يَذْرَؤُكُمْ فِيهِ ۚ لَيْسَ كَمِثْلِهِۦ شَىْءٌ ۖ وَهُوَ ٱلسَّمِيعُ ٱلْبَصِيرُ
  - [He is] Creator of the heavens and the earth. He has made for you from yourselves, mates, and among the cattle, mates; He multiplies you thereby. There is nothing like unto Him, and He is the Hearing, the Seeing.
- **Explanation (ar):** السميع: السميع لجميع الأصوات، باختلاف اللغات، على تفنن الحاجات.
- **Explanation (en):** As-Sami': the One who hears all voices, in all their different languages and all their varied needs.
- **Quote, al-Sa'di:** لجميع الأصوات، باختلاف اللغات، على تفنن الحاجات

### 28. الْبَصِيرُ (Al-Basir, The All-Seeing)
- **Verse:** 42:11 (Ash-Shuraa), shown as `name`
  - فَاطِرُ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۚ جَعَلَ لَكُم مِّنْ أَنفُسِكُمْ أَزْوَٰجًا وَمِنَ ٱلْأَنْعَـٰمِ أَزْوَٰجًا ۖ يَذْرَؤُكُمْ فِيهِ ۚ لَيْسَ كَمِثْلِهِۦ شَىْءٌ ۖ وَهُوَ ٱلسَّمِيعُ ٱلْبَصِيرُ
  - [He is] Creator of the heavens and the earth. He has made for you from yourselves, mates, and among the cattle, mates; He multiplies you thereby. There is nothing like unto Him, and He is the Hearing, the Seeing.
- **Explanation (ar):** البصير: يرى دبيب النملة السوداء في الليلة الظلماء على الصخرة الصماء، ويرى سريان القوت في أعضاء أصغر الحيوانات.
- **Explanation (en):** Al-Basir: He sees the black ant creeping on a solid rock in the dark of night, and sees nourishment flowing through the limbs of the tiniest creatures.
- **Quote, al-Sa'di:** يرى دبيب النملة السوداء، في الليلة الظلماء، على الصخرة الصماء، ويرى سريان القوت في أعضاء الحيوانات الصغيرة جدا

### 29. الْحَكَمُ (Al-Hakam, The Judge)
- **Verse:** 6:114 (Al-An'am), shown as `name`
  - أَفَغَيْرَ ٱللَّهِ أَبْتَغِى حَكَمًا وَهُوَ ٱلَّذِىٓ أَنزَلَ إِلَيْكُمُ ٱلْكِتَـٰبَ مُفَصَّلًا ۚ وَٱلَّذِينَ ءَاتَيْنَـٰهُمُ ٱلْكِتَـٰبَ يَعْلَمُونَ أَنَّهُۥ مُنَزَّلٌ مِّن رَّبِّكَ بِٱلْحَقِّ ۖ فَلَا تَكُونَنَّ مِنَ ٱلْمُمْتَرِينَ
  - [Say], "Then is it other than Allāh I should seek as judge while it is He who has revealed to you the Book [i.e., the Qur’ān] explained in detail?" And those to whom We [previously] gave the Scripture know that it is sent down from your Lord in truth, so never be among the doubters.
- **Explanation (ar):** الحكم: الذي يجب أن يُتخذ حاكماً هو الله وحده لا شريك له، الذي له الخلق والأمر.
- **Explanation (en):** Al-Hakam: the only One who must be taken as judge is Allah alone, without partner, to whom belong creation and command.
- **Quote, al-Sa'di:** وإنما الذي يجب أن يتخذ حاكما، فهو الله وحده لا شريك له، الذي له الخلق والأمر

### 30. الْعَدْلُ (Al-'Adl, The Utterly Just)
- **Verse:** 6:115 (Al-An'am), shown as `verb`
  - وَتَمَّتْ كَلِمَتُ رَبِّكَ صِدْقًا وَعَدْلًا ۚ لَّا مُبَدِّلَ لِكَلِمَـٰتِهِۦ ۚ وَهُوَ ٱلسَّمِيعُ ٱلْعَلِيمُ
  - And the word of your Lord has been fulfilled in truth and in justice. None can alter His words, and He is the Hearing, the Knowing.
- **Explanation (ar):** العدل: كلمته صدق في الأخبار وعدل في الأمر والنهي، فلا أصدق من أخبار الله ولا أعدل من أوامره ونواهيه.
- **Explanation (en):** Al-'Adl: His word is truth in what it tells and justice in what it commands and forbids. Nothing is truer than His reports and nothing more just than His commands.
- **Quote, al-Sa'di:** صدقا في الأخبار، وعدلا في الأمر والنهي. فلا أصدق من أخبار الله التي أودعها هذا الكتاب العزيز، ولا أعدل من أوامره ونواهيه

### 31. اللَّطِيفُ (Al-Latif, The Most Subtle and Kind)
- **Verse:** 42:19 (Ash-Shuraa), shown as `name`
  - ٱللَّهُ لَطِيفٌۢ بِعِبَادِهِۦ يَرْزُقُ مَن يَشَآءُ ۖ وَهُوَ ٱلْقَوِىُّ ٱلْعَزِيزُ
  - Allāh is Subtle with His servants; He gives provision to whom He wills. And He is the Powerful, the Exalted in Might.
- **Explanation (ar):** اللطيف: الذي يدرك الضمائر والسرائر، ويوصل عباده، وخصوصاً المؤمنين، إلى ما فيه الخير لهم من حيث لا يعلمون ولا يحتسبون.
- **Explanation (en):** Al-Latif: the One who perceives the innermost secrets and brings His servants, especially the believers, to what is good for them in ways they neither know nor expect.
- **Quote, al-Sa'di:** الذي يدرك الضمائر والسرائر، الذي يوصل عباده -وخصوصا المؤمنين- إلى ما فيه الخير لهم من حيث لا يعلمون ولا يحتسبون

### 32. الْخَبِيرُ (Al-Khabir, The All-Aware)
- **Verse:** 67:14 (Al-Mulk), shown as `name`
  - أَلَا يَعْلَمُ مَنْ خَلَقَ وَهُوَ ٱللَّطِيفُ ٱلْخَبِيرُ
  - Does He who created not know, while He is the Subtle, the Aware?
- **Explanation (ar):** الخبير: الذي لطف علمه وخبره حتى أدرك السرائر والضمائر والخبايا.
- **Explanation (en):** Al-Khabir: the One whose knowledge and awareness are so fine that they reach every secret, every hidden thought and everything concealed.
- **Quote, al-Sa'di:** الذي لطف علمه وخبره، حتى أدرك السرائر والضمائر، والخبايا

### 33. الْحَلِيمُ (Al-Halim, The Most Forbearing)
- **Verse:** 2:235 (Al-Baqarah), shown as `name`
  - وَلَا جُنَاحَ عَلَيْكُمْ فِيمَا عَرَّضْتُم بِهِۦ مِنْ خِطْبَةِ ٱلنِّسَآءِ أَوْ أَكْنَنتُمْ فِىٓ أَنفُسِكُمْ ۚ عَلِمَ ٱللَّهُ أَنَّكُمْ سَتَذْكُرُونَهُنَّ وَلَـٰكِن لَّا تُوَاعِدُوهُنَّ سِرًّا إِلَّآ أَن تَقُولُوا۟ قَوْلًا مَّعْرُوفًا ۚ وَلَا تَعْزِمُوا۟ عُقْدَةَ ٱلنِّكَاحِ حَتَّىٰ يَبْلُغَ ٱلْكِتَـٰبُ أَجَلَهُۥ ۚ وَٱعْلَمُوٓا۟ أَنَّ ٱللَّهَ يَعْلَمُ مَا فِىٓ أَنفُسِكُمْ فَٱحْذَرُوهُ ۚ وَٱعْلَمُوٓا۟ أَنَّ ٱللَّهَ غَفُورٌ حَلِيمٌ
  - There is no blame upon you for that to which you [indirectly] allude concerning a proposal to women or for what you conceal within yourselves. Allāh knows that you will have them in mind. But do not promise them secretly except for saying a proper saying. And do not determine to undertake a marriage contract until the decreed period reaches its end. And know that Allāh knows what is within yourselves, so beware of Him. And know that Allāh is Forgiving and Forbearing.
- **Explanation (ar):** الحليم: الذي لا يعاجل العاصين على معاصيهم، مع قدرته عليهم.
- **Explanation (en):** Al-Halim: the One who does not hasten to punish sinners for their sins, though He has full power over them.
- **Quote, al-Sa'di:** حيث لم يعاجل العاصين على معاصيهم, مع قدرته عليهم

### 34. الْعَظِيمُ (Al-'Azim, The Magnificent)
- **Verse:** 2:255 (Al-Baqarah), shown as `name`
  - ٱللَّهُ لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْحَىُّ ٱلْقَيُّومُ ۚ لَا تَأْخُذُهُۥ سِنَةٌ وَلَا نَوْمٌ ۚ لَّهُۥ مَا فِى ٱلسَّمَـٰوَٰتِ وَمَا فِى ٱلْأَرْضِ ۗ مَن ذَا ٱلَّذِى يَشْفَعُ عِندَهُۥٓ إِلَّا بِإِذْنِهِۦ ۚ يَعْلَمُ مَا بَيْنَ أَيْدِيهِمْ وَمَا خَلْفَهُمْ ۖ وَلَا يُحِيطُونَ بِشَىْءٍ مِّنْ عِلْمِهِۦٓ إِلَّا بِمَا شَآءَ ۚ وَسِعَ كُرْسِيُّهُ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضَ ۖ وَلَا يَـُٔودُهُۥ حِفْظُهُمَا ۚ وَهُوَ ٱلْعَلِىُّ ٱلْعَظِيمُ
  - Allāh - there is no deity except Him, the Ever-Living, the Self-Sustaining. Neither drowsiness overtakes Him nor sleep. To Him belongs whatever is in the heavens and whatever is on the earth. Who is it that can intercede with Him except by His permission? He knows what is [presently] before them and what will be after them, and they encompass not a thing of His knowledge except for what He wills. His Kursī extends over the heavens and the earth, and their preservation tires Him not. And He is the Most High, the Most Great.
- **Explanation (ar):** العظيم: الذي تتضاءل عند عظمته جبروت الجبابرة، وتصغر في جانب جلاله أنوف الملوك القاهرة.
- **Explanation (en):** Al-'Azim: the One before whose greatness the might of tyrants dwindles and the pride of conquering kings shrinks to nothing.
- **Quote, al-Sa'di:** الذي تتضائل عند عظمته جبروت الجبابرة، وتصغر في جانب جلاله أنوف الملوك القاهرة

### 35. الْغَفُورُ (Al-Ghafur, The All-Forgiving)
- **Verse:** 39:53 (Az-Zumar), shown as `name`
  - ۞ قُلْ يَـٰعِبَادِىَ ٱلَّذِينَ أَسْرَفُوا۟ عَلَىٰٓ أَنفُسِهِمْ لَا تَقْنَطُوا۟ مِن رَّحْمَةِ ٱللَّهِ ۚ إِنَّ ٱللَّهَ يَغْفِرُ ٱلذُّنُوبَ جَمِيعًا ۚ إِنَّهُۥ هُوَ ٱلْغَفُورُ ٱلرَّحِيمُ
  - Say, "O My servants who have transgressed against themselves [by sinning], do not despair of the mercy of Allāh. Indeed, Allāh forgives all sins. Indeed, it is He who is the Forgiving, the Merciful."
- **Explanation (ar):** الغفور: المغفرة والرحمة وصفان لازمان لذاته لا تنفك عنهما، والعطاء أحب إليه من المنع، والرحمة سبقت الغضب وغلبته.
- **Explanation (en):** Al-Ghafur: forgiveness and mercy are inseparable attributes of His essence. Giving is dearer to Him than withholding, and His mercy precedes and prevails over His anger.
- **Quote, al-Sa'di:** وصفه المغفرة والرحمة، وصفان لازمان ذاتيان، لا تنفك ذاته عنهما
- **Quote, al-Sa'di:** والعطاء أحب إليه من المنع، والرحمة سبقت الغضب وغلبته

### 36. الشَّكُورُ (Ash-Shakur, The Most Appreciative)
- **Verse:** 35:30 (Fatir), shown as `name`
  - لِيُوَفِّيَهُمْ أُجُورَهُمْ وَيَزِيدَهُم مِّن فَضْلِهِۦٓ ۚ إِنَّهُۥ غَفُورٌ شَكُورٌ
  - That He may give them in full their rewards and increase for them of His bounty. Indeed, He is Forgiving and Appreciative.
- **Explanation (ar):** الشكور: الذي يغفر السيئات، ويقبل القليل من الحسنات، ويزيد عليها من فضله.
- **Explanation (en):** Ash-Shakur: the One who forgives bad deeds, accepts even a few good deeds, and adds to their reward from His bounty.
- **Quote, al-Sa'di:** غفر لهم السيئات، وقبل منهم القليل من الحسنات
- **Quote, al-Sa'di:** { وَيَزِيدَهُمْ مِنْ فَضْلِهِ } زيادة عن أجورهم

### 37. الْعَلِيُّ (Al-'Aliyy, The Most High)
- **Verse:** 22:62 (Al-Hajj), shown as `name`
  - ذَٰلِكَ بِأَنَّ ٱللَّهَ هُوَ ٱلْحَقُّ وَأَنَّ مَا يَدْعُونَ مِن دُونِهِۦ هُوَ ٱلْبَـٰطِلُ وَأَنَّ ٱللَّهَ هُوَ ٱلْعَلِىُّ ٱلْكَبِيرُ
  - That is because Allāh is the True Reality, and that which they call upon other than Him is falsehood, and because Allāh is the Most High, the Grand.
- **Explanation (ar):** العلي: العلي في ذاته فهو عالٍ على جميع المخلوقات، وفي قدره فهو كامل الصفات، وفي قهره لجميع المخلوقات.
- **Explanation (en):** Al-'Aliyy: High in His essence, above all creation; high in His worth, perfect in His attributes; and high in His dominance over all creation.
- **Quote, al-Sa'di:** العلي في ذاته، فهو عال على جميع المخلوقات وفي قدره، فهو كامل الصفات، وفي قهره لجميع المخلوقات

### 38. الْكَبِيرُ (Al-Kabir, The Most Great)
- **Verse:** 22:62 (Al-Hajj), shown as `name`
  - ذَٰلِكَ بِأَنَّ ٱللَّهَ هُوَ ٱلْحَقُّ وَأَنَّ مَا يَدْعُونَ مِن دُونِهِۦ هُوَ ٱلْبَـٰطِلُ وَأَنَّ ٱللَّهَ هُوَ ٱلْعَلِىُّ ٱلْكَبِيرُ
  - That is because Allāh is the True Reality, and that which they call upon other than Him is falsehood, and because Allāh is the Most High, the Grand.
- **Explanation (ar):** الكبير: الكبير في ذاته وأسمائه وصفاته، الذي من عظمته وكبريائه أن الأرض قبضته يوم القيامة والسماوات مطويات بيمينه.
- **Explanation (en):** Al-Kabir: Great in His essence, names and attributes. Of His greatness, the earth will be in His grasp on the Day of Resurrection and the heavens folded in His right hand.
- **Quote, al-Sa'di:** الكبير في ذاته، وفي أسمائه، وفي صفاته، الذي من عظمته وكبريائه، أن الأرض قبضته يوم القيامة، والسماوات مطويات بيمينه

### 39. الْحَفِيظُ (Al-Hafiz, The Preserver)
- **Verse:** 34:21 (Saba), shown as `name`
  - وَمَا كَانَ لَهُۥ عَلَيْهِم مِّن سُلْطَـٰنٍ إِلَّا لِنَعْلَمَ مَن يُؤْمِنُ بِٱلْـَٔاخِرَةِ مِمَّنْ هُوَ مِنْهَا فِى شَكٍّ ۗ وَرَبُّكَ عَلَىٰ كُلِّ شَىْءٍ حَفِيظٌ
  - And he had over them no authority except [it was decreed] that We might make evident who believes in the Hereafter from who is thereof in doubt. And your Lord, over all things, is Guardian.
- **Explanation (ar):** الحفيظ: يحفظ العباد، ويحفظ عليهم أعمالهم، ويحفظ جزاءها فيوفيهم إياه كاملاً موفَّراً.
- **Explanation (en):** Al-Hafiz: He preserves His servants, keeps a record of their deeds, and preserves their reward so that He pays it to them in full.
- **Quote, al-Sa'di:** يحفظ العباد, ويحفظ عليهم أعمالهم, ويحفظ تعالى جزاءها, فيوفيهم إياها, كاملة موفرة

### 40. الْمُقِيتُ (Al-Muqit, The Sustainer)
- **Verse:** 4:85 (An-Nisa), shown as `name`
  - مَّن يَشْفَعْ شَفَـٰعَةً حَسَنَةً يَكُن لَّهُۥ نَصِيبٌ مِّنْهَا ۖ وَمَن يَشْفَعْ شَفَـٰعَةً سَيِّئَةً يَكُن لَّهُۥ كِفْلٌ مِّنْهَا ۗ وَكَانَ ٱللَّهُ عَلَىٰ كُلِّ شَىْءٍ مُّقِيتًا
  - Whoever intercedes for a good cause will have a share [i.e., reward] therefrom; and whoever intercedes for an evil cause will have a portion [i.e., burden] therefrom. And ever is Allāh, over all things, a Keeper.
- **Explanation (ar):** المقيت: الشاهد الحفيظ الحسيب على الأعمال، فيجازي كلاً بما يستحقه.
- **Explanation (en):** Al-Muqit: the Witness, Preserver and Reckoner over all deeds, who repays each person what they deserve.
- **Quote, al-Sa'di:** شاهدًا حفيظًا حسيبًا على هذه الأعمال، فيجازي كُلًّا ما يستحقه

### 41. الْحَسِيبُ (Al-Hasib, The Reckoner)
- **Verse:** 4:86 (An-Nisa), shown as `name`
  - وَإِذَا حُيِّيتُم بِتَحِيَّةٍ فَحَيُّوا۟ بِأَحْسَنَ مِنْهَآ أَوْ رُدُّوهَآ ۗ إِنَّ ٱللَّهَ كَانَ عَلَىٰ كُلِّ شَىْءٍ حَسِيبًا
  - And when you are greeted with a greeting, greet [in return] with one better than it or [at least] return it [in a like manner]. Indeed Allāh is ever, over all things, an Accountant.
- **Explanation (ar):** الحسيب: يحفظ على العباد أعمالهم حسنها وسيئها، صغيرها وكبيرها، ثم يجازيهم بما اقتضاه فضله وعدله وحكمه المحمود.
- **Explanation (en):** Al-Hasib: He keeps account of His servants' deeds, good and bad, small and great, then repays them as His bounty, justice and praiseworthy judgement require.
- **Quote, al-Sa'di:** فيحفظ على العباد أعمالهم، حسنها وسيئها، صغيرها وكبيرها، ثم يجازيهم بما اقتضاه فضله وعدله وحكمه المحمود

### 42. الْجَلِيلُ (Al-Jalil, The Majestic)
- **Verse:** 55:78 (Ar-Rahman), shown as `verb`
  - تَبَـٰرَكَ ٱسْمُ رَبِّكَ ذِى ٱلْجَلَـٰلِ وَٱلْإِكْرَامِ
  - Blessed is the name of your Lord, Owner of Majesty and Honor.
- **Explanation (ar):** الجليل: الذي له الجلال الباهر، والمجد الكامل، والإكرام لأوليائه.
- **Explanation (en):** Al-Jalil: the One of dazzling majesty and perfect glory, who honours those devoted to Him.
- **Quote, al-Sa'di:** الذي له الجلال الباهر، والمجد الكامل، والإكرام لأوليائه

### 43. الْكَرِيمُ (Al-Karim, The Most Generous)
- **Verse:** 82:6 (Al-Infitar), shown as `name`
  - يَـٰٓأَيُّهَا ٱلْإِنسَـٰنُ مَا غَرَّكَ بِرَبِّكَ ٱلْكَرِيمِ
  - O mankind, what has deceived you concerning your Lord, the Generous,
- **Explanation (ar):** الكريم: الجواد كثير الخير، الحقيق بالشكر والطاعة.
- **Explanation (en):** Al-Karim: the Generous, abundant in goodness, who truly deserves gratitude and obedience.
- **Quote, al-Muyassar:** بربك الجواد كثير الخير الحقيق بالشكر والطاعة

### 44. الرَّقِيبُ (Ar-Raqib, The Watchful)
- **Verse:** 4:1 (An-Nisa), shown as `name`
  -  يَـٰٓأَيُّهَا ٱلنَّاسُ ٱتَّقُوا۟ رَبَّكُمُ ٱلَّذِى خَلَقَكُم مِّن نَّفْسٍ وَٰحِدَةٍ وَخَلَقَ مِنْهَا زَوْجَهَا وَبَثَّ مِنْهُمَا رِجَالًا كَثِيرًا وَنِسَآءً ۚ وَٱتَّقُوا۟ ٱللَّهَ ٱلَّذِى تَسَآءَلُونَ بِهِۦ وَٱلْأَرْحَامَ ۚ إِنَّ ٱللَّهَ كَانَ عَلَيْكُمْ رَقِيبًا
  - O mankind, fear your Lord, who created you from one soul and created from it its mate and dispersed from both of them many men and women. And fear Allāh, through whom you ask one another, and the wombs. Indeed Allāh is ever, over you, an Observer.
- **Explanation (ar):** الرقيب: المطلع على العباد في حركاتهم وسكونهم، وسرهم وعلنهم، وجميع أحوالهم.
- **Explanation (en):** Ar-Raqib: fully aware of His servants in their movement and stillness, their secret and open affairs, and all their states.
- **Quote, al-Sa'di:** مطلع على العباد في حال حركاتـهم وسكونـهم، وسرهم وعلنهم، وجميع أحوالهم

### 45. الْمُجِيبُ (Al-Mujib, The Responsive)
- **Verse:** 11:61 (Hud), shown as `name`
  - ۞ وَإِلَىٰ ثَمُودَ أَخَاهُمْ صَـٰلِحًا ۚ قَالَ يَـٰقَوْمِ ٱعْبُدُوا۟ ٱللَّهَ مَا لَكُم مِّنْ إِلَـٰهٍ غَيْرُهُۥ ۖ هُوَ أَنشَأَكُم مِّنَ ٱلْأَرْضِ وَٱسْتَعْمَرَكُمْ فِيهَا فَٱسْتَغْفِرُوهُ ثُمَّ تُوبُوٓا۟ إِلَيْهِ ۚ إِنَّ رَبِّى قَرِيبٌ مُّجِيبٌ
  - And to Thamūd [We sent] their brother Ṣāliḥ. He said, "O my people, worship Allāh; you have no deity other than Him. He has produced you from the earth and settled you in it, so ask forgiveness of Him and then repent to Him. Indeed, my Lord is near and responsive."
- **Explanation (ar):** المجيب: قريب ممن دعاه دعاء مسألة أو دعاء عبادة، يجيبه بإعطائه سؤله، وقبول عبادته، وإثابته عليها.
- **Explanation (en):** Al-Mujib: near to whoever calls on Him in supplication or worship, answering by granting the request, accepting the worship and rewarding it.
- **Quote, al-Sa'di:** قريب ممن دعاه دعاء مسألة، أو دعاء عبادة، يجيبه بإعطائه سؤله، وقبول عبادته، وإثابته عليها

### 46. الْوَاسِعُ (Al-Wasi', The All-Encompassing)
- **Verse:** 2:115 (Al-Baqarah), shown as `name`
  - وَلِلَّهِ ٱلْمَشْرِقُ وَٱلْمَغْرِبُ ۚ فَأَيْنَمَا تُوَلُّوا۟ فَثَمَّ وَجْهُ ٱللَّهِ ۚ إِنَّ ٱللَّهَ وَٰسِعٌ عَلِيمٌ
  - And to Allāh belongs the east and the west. So wherever you [might] turn, there is the Face of Allāh. Indeed, Allāh is all-Encompassing and Knowing.
- **Explanation (ar):** الواسع: واسع الفضل، عظيم الصفات، ومن سعته وعلمه أنه وسّع على عباده الأمر.
- **Explanation (en):** Al-Wasi': vast in bounty and immense in attributes. From His vastness and knowledge, He makes matters easy and wide for His servants.
- **Quote, al-Sa'di:** واسع الفضل والصفات عظيمها, عليم بسرائركم ونياتكم. فمن سعته وعلمه, وسع لكم الأمر

### 47. الْحَكِيمُ (Al-Hakim, The All-Wise)
- **Verse:** 2:32 (Al-Baqarah), shown as `name`
  - قَالُوا۟ سُبْحَـٰنَكَ لَا عِلْمَ لَنَآ إِلَّا مَا عَلَّمْتَنَآ ۖ إِنَّكَ أَنتَ ٱلْعَلِيمُ ٱلْحَكِيمُ
  - They said, "Exalted are You; we have no knowledge except what You have taught us. Indeed, it is You who is the Knowing, the Wise."
- **Explanation (ar):** الحكيم: من له الحكمة التامة، فما خلق شيئاً إلا لحكمة ولا أمر بشيء إلا لحكمة، والحكمة وضع الشيء في موضعه اللائق به.
- **Explanation (en):** Al-Hakim: the One of perfect wisdom. He created nothing and commanded nothing except for a wise purpose, and wisdom is placing each thing in its rightful place.
- **Quote, al-Sa'di:** الحكيم: من له الحكمة التامة التي لا يخرج عنها مخلوق, ولا يشذ عنها مأمور، فما خلق شيئا إلا لحكمة: ولا أمر بشيء إلا لحكمة، والحكمة: وضع الشيء في موضعه اللائق به

### 48. الْوَدُودُ (Al-Wadud, The Most Loving)
- **Verse:** 85:14 (Al-Buruj), shown as `name`
  - وَهُوَ ٱلْغَفُورُ ٱلْوَدُودُ
  - And He is the Forgiving, the Affectionate,
- **Explanation (ar):** الودود: الوادّ لأحبابه، والمودة هي المحبة الصافية، وأهل الذنوب إذا تابوا إلى الله وأنابوا غفر لهم ذنوبهم وأحبهم.
- **Explanation (en):** Al-Wadud: the One who loves those devoted to Him with pure love, and when sinners repent and return to Him, He forgives them and loves them.
- **Quote, al-Sa'di:** وهو تعالى الودود، الواد لأحبابه
- **Quote, al-Sa'di:** والمودة هي المحبة الصافية
- **Quote, al-Sa'di:** أهل الذنوب إذا تابوا إلى الله وأنابوا، غفر لهم ذنوبهم وأحبهم

### 49. الْمَجِيدُ (Al-Majid, The Most Glorious)
- **Verse:** 11:73 (Hud), shown as `name`
  - قَالُوٓا۟ أَتَعْجَبِينَ مِنْ أَمْرِ ٱللَّهِ ۖ رَحْمَتُ ٱللَّهِ وَبَرَكَـٰتُهُۥ عَلَيْكُمْ أَهْلَ ٱلْبَيْتِ ۚ إِنَّهُۥ حَمِيدٌ مَّجِيدٌ
  - They said, "Are you amazed at the decree of Allāh? May the mercy of Allāh and His blessings be upon you, people of the house. Indeed, He is Praiseworthy and Honorable."
- **Explanation (ar):** المجيد: المجد عظمة الصفات وسعتها، فله صفات الكمال، وله من كل صفة كمال أكملها وأتمها وأعمها.
- **Explanation (en):** Al-Majid: glory is the greatness and vastness of attributes. His are the attributes of perfection, and of each He has the most complete, perfect and far-reaching.
- **Quote, al-Sa'di:** مجيد، والمجد: هو عظمة الصفات وسعتها، فله صفات الكمال، وله من كل صفة كمال أكملها وأتمها وأعمها

### 50. الْبَاعِثُ (Al-Ba'ith, The Resurrector)
- **Verse:** 22:7 (Al-Hajj), shown as `verb`
  - وَأَنَّ ٱلسَّاعَةَ ءَاتِيَةٌ لَّا رَيْبَ فِيهَا وَأَنَّ ٱللَّهَ يَبْعَثُ مَن فِى ٱلْقُبُورِ
  - And [that they may know] that the Hour is coming - no doubt about it - and that Allāh will resurrect those in the graves.
- **Explanation (ar):** الباعث: الذي يبعث الموتى من قبورهم لحسابهم وجزائهم.
- **Explanation (en):** Al-Ba'ith: the One who raises the dead from their graves for their reckoning and recompense.
- **Quote, al-Muyassar:** وأن الله يبعث الموتى مِن قبورهم لحسابهم وجزائهم

### 51. الشَّهِيدُ (Ash-Shahid, The Witness)
- **Verse:** 5:117 (Al-Ma'idah), shown as `name`
  - مَا قُلْتُ لَهُمْ إِلَّا مَآ أَمَرْتَنِى بِهِۦٓ أَنِ ٱعْبُدُوا۟ ٱللَّهَ رَبِّى وَرَبَّكُمْ ۚ وَكُنتُ عَلَيْهِمْ شَهِيدًا مَّا دُمْتُ فِيهِمْ ۖ فَلَمَّا تَوَفَّيْتَنِى كُنتَ أَنتَ ٱلرَّقِيبَ عَلَيْهِمْ ۚ وَأَنتَ عَلَىٰ كُلِّ شَىْءٍ شَهِيدٌ
  - I said not to them except what You commanded me - to worship Allāh, my Lord and your Lord. And I was a witness over them as long as I was among them; but when You took me up, You were the Observer over them, and You are, over all things, Witness.
- **Explanation (ar):** الشهيد: شهيد على كل شيء علماً وسمعاً وبصراً، فعلمه أحاط بالمعلومات، وسمعه بالمسموعات، وبصره بالمبصرات.
- **Explanation (en):** Ash-Shahid: Witness over everything by knowledge, hearing and sight. His knowledge encompasses all that can be known, His hearing all that can be heard, His sight all that can be seen.
- **Quote, al-Sa'di:** علما وسمعا وبصرا، فعلمك قد أحاط بالمعلومات، وسمعك بالمسموعات، وبصرك بالمبصرات

### 52. الْحَقُّ (Al-Haqq, The Truth)
- **Verse:** 22:62 (Al-Hajj), shown as `name`
  - ذَٰلِكَ بِأَنَّ ٱللَّهَ هُوَ ٱلْحَقُّ وَأَنَّ مَا يَدْعُونَ مِن دُونِهِۦ هُوَ ٱلْبَـٰطِلُ وَأَنَّ ٱللَّهَ هُوَ ٱلْعَلِىُّ ٱلْكَبِيرُ
  - That is because Allāh is the True Reality, and that which they call upon other than Him is falsehood, and because Allāh is the Most High, the Grand.
- **Explanation (ar):** الحق: الثابت الذي لا يزال ولا يزول، كامل الأسماء والصفات، صادق الوعد، ودينه حق وعبادته هي الحق.
- **Explanation (en):** Al-Haqq: the Ever-Existing who never ceases, perfect in names and attributes, true in His promise. His religion is true and worship of Him is the truth.
- **Quote, al-Sa'di:** الثابت، الذي لا يزال ولا يزول
- **Quote, al-Sa'di:** كامل الأسماء والصفات، صادق الوعد
- **Quote, al-Sa'di:** ودينه حق، وعبادته هي الحق

### 53. الْوَكِيلُ (Al-Wakil, The Trustee)
- **Verse:** 3:173 (Ali 'Imran), shown as `name`
  - ٱلَّذِينَ قَالَ لَهُمُ ٱلنَّاسُ إِنَّ ٱلنَّاسَ قَدْ جَمَعُوا۟ لَكُمْ فَٱخْشَوْهُمْ فَزَادَهُمْ إِيمَـٰنًا وَقَالُوا۟ حَسْبُنَا ٱللَّهُ وَنِعْمَ ٱلْوَكِيلُ
  - Those to whom people [i.e., hypocrites] said, "Indeed, the people have gathered against you, so fear them." But it [merely] increased them in faith, and they said, "Sufficient for us is Allāh, and [He is] the best Disposer of affairs."
- **Explanation (ar):** الوكيل: المفوَّض إليه تدبير عباده، والقائم بمصالحهم.
- **Explanation (en):** Al-Wakil: the One to whom the affairs of His servants are entrusted, and who takes care of their interests.
- **Quote, al-Sa'di:** المفوض إليه تدبير عباده، والقائم بمصالحهم

### 54. الْقَوِيُّ (Al-Qawiyy, The All-Strong)
- **Verse:** 42:19 (Ash-Shuraa), shown as `name`
  - ٱللَّهُ لَطِيفٌۢ بِعِبَادِهِۦ يَرْزُقُ مَن يَشَآءُ ۖ وَهُوَ ٱلْقَوِىُّ ٱلْعَزِيزُ
  - Allāh is Subtle with His servants; He gives provision to whom He wills. And He is the Powerful, the Exalted in Might.
- **Explanation (ar):** القوي: الذي له القوة كلها، فلا حول ولا قوة لأحد من المخلوقين إلا به.
- **Explanation (en):** Al-Qawiyy: the One to whom all strength belongs. No created being has any power or strength except through Him.
- **Quote, al-Sa'di:** الذي له القوة كلها، فلا حول ولا قوة لأحد من المخلوقين إلا به

### 55. الْمَتِينُ (Al-Matin, The Firm)
- **Verse:** 51:58 (Adh-Dhariyat), shown as `name`
  - إِنَّ ٱللَّهَ هُوَ ٱلرَّزَّاقُ ذُو ٱلْقُوَّةِ ٱلْمَتِينُ
  - Indeed, it is Allāh who is the [continual] Provider, the firm possessor of strength.
- **Explanation (ar):** المتين: الذي له القوة والقدرة كلها، أوجد بها الأجرام العظيمة، فما شاء الله كان وما لم يشأ لم يكن، ولا يعجزه هارب.
- **Explanation (en):** Al-Matin: the One of complete strength and power, by which He brought the great bodies of the universe into being. What He wills comes to be, what He does not will does not, and none can escape Him.
- **Quote, al-Sa'di:** الذي له القوة والقدرة كلها، الذي أوجد بها الأجرام العظيمة
- **Quote, al-Sa'di:** فما شاء الله كان، وما لم يشأ لم يكن، ولا يعجزه هارب

### 56. الْوَلِيُّ (Al-Waliyy, The Protecting Friend)
- **Verse:** 42:9 (Ash-Shuraa), shown as `name`
  - أَمِ ٱتَّخَذُوا۟ مِن دُونِهِۦٓ أَوْلِيَآءَ ۖ فَٱللَّهُ هُوَ ٱلْوَلِىُّ وَهُوَ يُحْىِ ٱلْمَوْتَىٰ وَهُوَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ
  - Or have they taken protectors [or allies] besides Him? But Allāh - He is the Protector, and He gives life to the dead, and He is over all things competent.
- **Explanation (ar):** الولي: يتولى عباده عموماً بتدبيره، ويتولى المؤمنين خصوصاً بإخراجهم من الظلمات إلى النور، وتربيتهم بلطفه، وإعانتهم في جميع أمورهم.
- **Explanation (en):** Al-Waliyy: He takes charge of all His servants through His governance, and of the believers especially, bringing them from darkness into light, nurturing them gently and helping them in all their affairs.
- **Quote, al-Sa'di:** ويتولى عباده عموما بتدبيره، ونفوذ القدر فيهم، ويتولى عباده المؤمنين خصوصا، بإخراجهم من الظلمات إلى النور، وتربيتهم بلطفه، وإعانتهم في جميع أمورهم

### 57. الْحَمِيدُ (Al-Hamid, The Praiseworthy)
- **Verse:** 35:15 (Fatir), shown as `name`
  - ۞ يَـٰٓأَيُّهَا ٱلنَّاسُ أَنتُمُ ٱلْفُقَرَآءُ إِلَى ٱللَّهِ ۖ وَٱللَّهُ هُوَ ٱلْغَنِىُّ ٱلْحَمِيدُ
  - O mankind, you are those in need of Allāh, while Allāh is the Free of need, the Praiseworthy.
- **Explanation (ar):** الحميد: المحمود في ذاته، وأسمائه لأنها حسنى، وأوصافه لكونها عليا، وأفعاله لأنها فضل وإحسان وعدل وحكمة ورحمة.
- **Explanation (en):** Al-Hamid: praised in His essence, in His names because they are most beautiful, in His attributes because they are most exalted, and in His acts because they are bounty, kindness, justice, wisdom and mercy.
- **Quote, al-Sa'di:** الحميد في ذاته، وأسمائه، لأنها حسنى، وأوصافه، لكونها عليا، وأفعاله لأنها فضل وإحسان وعدل وحكمة ورحمة

### 58. الْمُحْصِي (Al-Muhsi, The Reckoner of All)
- **Verse:** 72:28 (Al-Jinn), shown as `verb`
  - لِّيَعْلَمَ أَن قَدْ أَبْلَغُوا۟ رِسَـٰلَـٰتِ رَبِّهِمْ وَأَحَاطَ بِمَا لَدَيْهِمْ وَأَحْصَىٰ كُلَّ شَىْءٍ عَدَدًۢا
  - That he [i.e., Muḥammad (ﷺ)] may know that they have conveyed the messages of their Lord; and He has encompassed whatever is with them and has enumerated all things in number.
- **Explanation (ar):** المحصي: أحصى كل شيء عدداً، فلم يخفَ عليه منه شيء.
- **Explanation (en):** Al-Muhsi: He has counted everything in exact number, and nothing of it is hidden from Him.
- **Quote, al-Muyassar:** وأنه تعالى أحصى كل شيء عددًا، فلم يَخْفَ عليه منه شيء

### 59. الْمُبْدِئُ (Al-Mubdi', The Originator)
- **Verse:** 85:13 (Al-Buruj), shown as `verb`
  - إِنَّهُۥ هُوَ يُبْدِئُ وَيُعِيدُ
  - Indeed, it is He who originates [creation] and repeats.
- **Explanation (ar):** المبدئ: المنفرد بإبداء الخلق، فلا مشارك له في ذلك.
- **Explanation (en):** Al-Mubdi': the One who alone originates creation, with no partner in that.
- **Quote, al-Sa'di:** هو المنفرد بإبداء الخلق وإعادته، فلا مشارك له في ذلك

### 60. الْمُعِيدُ (Al-Mu'id, The Restorer)
- **Verse:** 85:13 (Al-Buruj), shown as `verb`
  - إِنَّهُۥ هُوَ يُبْدِئُ وَيُعِيدُ
  - Indeed, it is He who originates [creation] and repeats.
- **Explanation (ar):** المعيد: المنفرد بإعادة الخلق، فلا مشارك له في ذلك.
- **Explanation (en):** Al-Mu'id: the One who alone brings creation back again, with no partner in that.
- **Quote, al-Sa'di:** هو المنفرد بإبداء الخلق وإعادته، فلا مشارك له في ذلك

### 61. الْمُحْيِي (Al-Muhyi, The Giver of Life)
- **Verse:** 30:50 (Ar-Rum), shown as `name`
  - فَٱنظُرْ إِلَىٰٓ ءَاثَـٰرِ رَحْمَتِ ٱللَّهِ كَيْفَ يُحْىِ ٱلْأَرْضَ بَعْدَ مَوْتِهَآ ۚ إِنَّ ذَٰلِكَ لَمُحْىِ ٱلْمَوْتَىٰ ۖ وَهُوَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ
  - So observe the effects of the mercy of Allāh - how He gives life to the earth after its lifelessness. Indeed, that [same one] will give life to the dead, and He is over all things competent.
- **Explanation (ar):** المحيي: الذي أحيا الأرض بعد موتها هو محيي الموتى، فقدرته لا يتعاصى عليها شيء.
- **Explanation (en):** Al-Muhyi: the One who revives the earth after its death is the One who gives life to the dead. Nothing resists His power.
- **Quote, al-Sa'di:** الذي أحيا الأرض بعد موتها { لَمُحْيِي الْمَوْتَى وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ } فقدرته تعالى لا يتعاصى عليها شيء

### 62. الْمُمِيتُ (Al-Mumit, The Bringer of Death)
- **Verse:** 15:23 (Al-Hijr), shown as `verb`
  - وَإِنَّا لَنَحْنُ نُحْىِۦ وَنُمِيتُ وَنَحْنُ ٱلْوَٰرِثُونَ
  - And indeed, it is We who give life and cause death, and We are the Inheritor.
- **Explanation (ar):** المميت: هو وحده الذي يحيي الخلق من العدم ويميتهم لآجالهم التي قدّرها.
- **Explanation (en):** Al-Mumit: He alone brings creation to life from nothing and causes them to die at the terms He has decreed.
- **Quote, al-Sa'di:** هو وحده لا شريك له الذي يحيي الخلق من العدم بعد أن لم يكونوا شيئا مذكورا ويميتهم لآجالهم التي قدرها

### 63. الْحَىُّ (Al-Hayy, The Ever-Living)
- **Verse:** 3:2 (Ali 'Imran), shown as `name`
  - ٱللَّهُ لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْحَىُّ ٱلْقَيُّومُ
  - Allāh - there is no deity except Him, the Ever-Living, the Self-Sustaining.
- **Explanation (ar):** الحي: من له الحياة العظيمة الكاملة المستلزمة لجميع الصفات التي لا تكمل الحياة إلا بها، كالسمع والبصر والقدرة والقوة والبقاء والدوام.
- **Explanation (en):** Al-Hayy: the One of perfect, complete life, which entails every attribute without which life is not complete: hearing, sight, power, strength, permanence and everlastingness.
- **Quote, al-Sa'di:** فالحي من له الحياة العظيمة الكاملة المستلزمة لجميع الصفات التي لا تتم ولا تكمل الحياة إلا بها كالسمع والبصر والقدرة والقوة والعظمة والبقاء والدوام

### 64. الْقَيُّومُ (Al-Qayyum, The Self-Subsisting Sustainer)
- **Verse:** 3:2 (Ali 'Imran), shown as `name`
  - ٱللَّهُ لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْحَىُّ ٱلْقَيُّومُ
  - Allāh - there is no deity except Him, the Ever-Living, the Self-Sustaining.
- **Explanation (ar):** القيوم: الذي قام بنفسه فاستغنى عن جميع مخلوقاته، وقام بغيره فافتقرت إليه جميع مخلوقاته في الإيجاد والإعداد والإمداد.
- **Explanation (en):** Al-Qayyum: self-subsisting, needing none of His creation, while sustaining all else, so that all creation depends on Him for its existence, its faculties and its continued provision.
- **Quote, al-Sa'di:** الذي قام بنفسه فاستغنى عن جميع مخلوقاته، وقام بغيره فافتقرت إليه جميع مخلوقاته في الإيجاد والإعداد والإمداد

### 65. الْوَاجِدُ (Al-Wajid, The Finder)
- **No verse; hadith shown instead:** Jami' at-Tirmidhi 3507, Da'if (al-Albani; Darussalam grade to confirm on sunnah.com), https://sunnah.com/tirmidhi:3507
  - إِنَّ لِلَّهِ تَعَالَى تِسْعَةً وَتِسْعِينَ اسْمًا مِائَةً غَيْرَ وَاحِدَةٍ مَنْ أَحْصَاهَا دَخَلَ الْجَنَّةَ
  - Indeed, Allah has ninety-nine Names, one hundred less one, whoever counts them shall enter Paradise
- **Tafsir quoted from verse:** 35:15
- **Explanation (ar):** الواجد: الذي له الغنى التام من جميع الوجوه، فلا يحتاج إلى ما يحتاج إليه خلقه، ولا يفتقر إلى شيء.
- **Explanation (en):** Al-Wajid: the One of complete sufficiency in every respect, who needs nothing that His creation needs and lacks nothing.
- **Quote, al-Sa'di:** الذي له الغنى التام من جميع الوجوه، فلا يحتاج إلى ما يحتاج إليه خلقه، ولا يفتقر إلى شيء مما يفتقر إليه الخلق
- **REVIEW FLAG:** List-only name (Tirmidhi 3507). Explanation drawn from al-Sa'di on al-Ghaniyy in 35:15; the quoted passage does not name al-Wajid

### 66. الْمَاجِدُ (Al-Maajid, The Noble)
- **Verse:** 11:73 (Hud), shown as `verb`
  - قَالُوٓا۟ أَتَعْجَبِينَ مِنْ أَمْرِ ٱللَّهِ ۖ رَحْمَتُ ٱللَّهِ وَبَرَكَـٰتُهُۥ عَلَيْكُمْ أَهْلَ ٱلْبَيْتِ ۚ إِنَّهُۥ حَمِيدٌ مَّجِيدٌ
  - They said, "Are you amazed at the decree of Allāh? May the mercy of Allāh and His blessings be upon you, people of the house. Indeed, He is Praiseworthy and Honorable."
- **Explanation (ar):** الماجد: من المجد، وهو عظمة الصفات وسعتها، فله من كل صفة كمال أكملها وأتمها.
- **Explanation (en):** Al-Maajid: from glory, the greatness and vastness of attributes. Of every attribute of perfection He has the most complete and perfect.
- **Quote, al-Sa'di:** والمجد: هو عظمة الصفات وسعتها، فله صفات الكمال، وله من كل صفة كمال أكملها وأتمها وأعمها

### 67. الْوَاحِدُ (Al-Wahid, The One)
- **Verse:** 2:163 (Al-Baqarah), shown as `name`
  - وَإِلَـٰهُكُمْ إِلَـٰهٌ وَٰحِدٌ ۖ لَّآ إِلَـٰهَ إِلَّا هُوَ ٱلرَّحْمَـٰنُ ٱلرَّحِيمُ
  - And your god is one God. There is no deity [worthy of worship] except Him, the Entirely Merciful, the Especially Merciful.
- **Explanation (ar):** الواحد: المتوحد المنفرد في ذاته وأسمائه وصفاته وأفعاله، فليس له شريك ولا سميّ ولا كفؤ ولا مثل ولا نظير.
- **Explanation (en):** Al-Wahid: uniquely One in His essence, names, attributes and acts. He has no partner, no namesake, no equal, no likeness and no peer.
- **Quote, al-Sa'di:** متوحد منفرد في ذاته, وأسمائه, وصفاته, وأفعاله، فليس له شريك في ذاته, ولا سَمِيَّ له ولا كُفُوَ له, ولا مِثْلَ, ولا نظير

### 68. الصَّمَدُ (As-Samad, The Self-Sufficient Master)
- **Verse:** 112:2 (Al-Ikhlas), shown as `name`
  - ٱللَّهُ ٱلصَّمَدُ
  - Allāh, the Eternal Refuge.
- **Explanation (ar):** الصمد: المقصود في جميع الحوائج، فأهل العالم العلوي والسفلي مفتقرون إليه غاية الافتقار، يسألونه حوائجهم، لأنه الكامل في أوصافه.
- **Explanation (en):** As-Samad: the One sought for every need. All in the higher and lower worlds depend on Him utterly and ask Him for their needs, because He is perfect in His attributes.
- **Quote, al-Sa'di:** المقصود في جميع الحوائج. فأهل العالم العلوي والسفلي مفتقرون إليه غاية الافتقار، يسألونه حوائجهم، ويرغبون إليه في مهماتهم، لأنه الكامل في أوصافه

### 69. الْقَادِرُ (Al-Qadir, The All-Capable)
- **Verse:** 6:65 (Al-An'am), shown as `name`
  - قُلْ هُوَ ٱلْقَادِرُ عَلَىٰٓ أَن يَبْعَثَ عَلَيْكُمْ عَذَابًا مِّن فَوْقِكُمْ أَوْ مِن تَحْتِ أَرْجُلِكُمْ أَوْ يَلْبِسَكُمْ شِيَعًا وَيُذِيقَ بَعْضَكُم بَأْسَ بَعْضٍ ۗ ٱنظُرْ كَيْفَ نُصَرِّفُ ٱلْـَٔايَـٰتِ لَعَلَّهُمْ يَفْقَهُونَ
  - Say, "He is the [one] Able to send upon you affliction from above you or from beneath your feet or to confuse you [so you become] sects and make you taste the violence of one another." Look how We diversify the signs that they might understand.
- **Explanation (ar):** القادر: قادر على إرسال العذاب على العصاة من كل جهة، فهو قادر على ذلك كله، فليُحذر من الإقامة على معاصيه.
- **Explanation (en):** Al-Qadir: able to send punishment on the disobedient from every direction. He is capable of all of it, so beware of persisting in disobedience to Him.
- **Quote, al-Sa'di:** هو تعالى قادر على إرسال العذاب إليكم من كل جهة
- **Quote, al-Sa'di:** فهو قادر على ذلك كله، فاحذروا من الإقامة على معاصيه

### 70. الْمُقْتَدِرُ (Al-Muqtadir, The All-Powerful)
- **Verse:** 18:45 (Al-Kahf), shown as `name`
  - وَٱضْرِبْ لَهُم مَّثَلَ ٱلْحَيَوٰةِ ٱلدُّنْيَا كَمَآءٍ أَنزَلْنَـٰهُ مِنَ ٱلسَّمَآءِ فَٱخْتَلَطَ بِهِۦ نَبَاتُ ٱلْأَرْضِ فَأَصْبَحَ هَشِيمًا تَذْرُوهُ ٱلرِّيَـٰحُ ۗ وَكَانَ ٱللَّهُ عَلَىٰ كُلِّ شَىْءٍ مُّقْتَدِرًا
  - And present to them the example of the life of this world, [its being] like rain which We send down from the sky, and the vegetation of the earth mingles with it and [then] it becomes dry remnants, scattered by the winds. And Allāh is ever, over all things, Perfect in Ability.
- **Explanation (ar):** المقتدر: ذو القدرة العظيمة على كل شيء.
- **Explanation (en):** Al-Muqtadir: the One of immense power over all things.
- **Quote, al-Muyassar:** وكان الله على كل شيء مقتدرًا، أي: ذا قدرة عظيمة على كل شيء

### 71. الْمُقَدِّمُ (Al-Muqaddim, The One Who Brings Forward)
- **No verse; hadith shown instead:** Sahih al-Bukhari 1120, Sahih (al-Bukhari), https://sunnah.com/bukhari:1120
  - أَنْتَ الْمُقَدِّمُ وَأَنْتَ الْمُؤَخِّرُ، لاَ إِلَهَ إِلاَّ أَنْتَ
  - You are the One who brings forward and You are the One who delays. There is none worthy of worship but You
- **Tafsir quoted from verse:** 6:165
- **Explanation (ar):** المقدم: يقدّم بعض خلقه على بعض درجات في القوة والعافية والرزق والخَلق والخُلق، ليبلوهم فيما آتاهم.
- **Explanation (en):** Al-Muqaddim: He advances some of His creation over others in degrees of strength, health, provision, form and character, to test them in what He has given.
- **Quote, al-Sa'di:** { وَرَفَعَ بَعْضَكُمْ فَوْقَ بَعْضٍ دَرَجَاتٍ } في القوة والعافية، والرزق والخَلْق والخُلُق. { لِيَبْلُوَكُمْ فِيمَا آتَاكُمْ } فتفاوتت أعمالكم
- **REVIEW FLAG:** Name from the hadith of Bukhari 1120. Explanation drawn from al-Sa'di on 6:165 (raising some above others in rank); the passage does not name al-Muqaddim

### 72. الْمُؤَخِّرُ (Al-Mu'akhkhir, The One Who Delays)
- **Verse:** 14:42 (Ibrahim), shown as `verb`
  - وَلَا تَحْسَبَنَّ ٱللَّهَ غَـٰفِلًا عَمَّا يَعْمَلُ ٱلظَّـٰلِمُونَ ۚ إِنَّمَا يُؤَخِّرُهُمْ لِيَوْمٍ تَشْخَصُ فِيهِ ٱلْأَبْصَـٰرُ
  - And never think that Allāh is unaware of what the wrongdoers do. He only delays them [i.e., their account] for a Day when eyes will stare [in horror].
- **Explanation (ar):** المؤخر: يملي للظالم ويمهله ويؤخره إلى يوم القيامة، حتى إذا أخذه لم يفلته.
- **Explanation (en):** Al-Mu'akhkhir: He gives the wrongdoer respite and delays him until the Day of Resurrection, and when He finally seizes him, He does not let him go.
- **Quote, al-Sa'di:** فإن الله يملي للظالم ويمهله ليزداد إثما، حتى إذا أخذه لم يفلته
- **Quote, al-Sa'di:** { إِنَّمَا يُؤَخِّرُهُمْ لِيَوْمٍ تَشْخَصُ فِيهِ الْأَبْصَارُ }

### 73. الأَوَّلُ (Al-Awwal, The First)
- **Verse:** 57:3 (Al-Hadid), shown as `name`
  - هُوَ ٱلْأَوَّلُ وَٱلْـَٔاخِرُ وَٱلظَّـٰهِرُ وَٱلْبَاطِنُ ۖ وَهُوَ بِكُلِّ شَىْءٍ عَلِيمٌ
  - He is the First and the Last, the Ascendant and the Intimate, and He is, of all things, Knowing.
- **Explanation (ar):** الأول: الذي ليس قبله شيء.
- **Explanation (en):** Al-Awwal: the First, before whom there is nothing.
- **Quote, al-Sa'di:** { هُوَ الْأَوَّلُ } الذي ليس قبله شيء

### 74. الآخِرُ (Al-Akhir, The Last)
- **Verse:** 57:3 (Al-Hadid), shown as `name`
  - هُوَ ٱلْأَوَّلُ وَٱلْـَٔاخِرُ وَٱلظَّـٰهِرُ وَٱلْبَاطِنُ ۖ وَهُوَ بِكُلِّ شَىْءٍ عَلِيمٌ
  - He is the First and the Last, the Ascendant and the Intimate, and He is, of all things, Knowing.
- **Explanation (ar):** الآخر: الذي ليس بعده شيء.
- **Explanation (en):** Al-Akhir: the Last, after whom there is nothing.
- **Quote, al-Sa'di:** { وَالْآخِرُ } الذي ليس بعده شيء

### 75. الظَّاهِرُ (Az-Zahir, The Manifest)
- **Verse:** 57:3 (Al-Hadid), shown as `name`
  - هُوَ ٱلْأَوَّلُ وَٱلْـَٔاخِرُ وَٱلظَّـٰهِرُ وَٱلْبَاطِنُ ۖ وَهُوَ بِكُلِّ شَىْءٍ عَلِيمٌ
  - He is the First and the Last, the Ascendant and the Intimate, and He is, of all things, Knowing.
- **Explanation (ar):** الظاهر: الذي ليس فوقه شيء.
- **Explanation (en):** Az-Zahir: the Manifest, above whom there is nothing.
- **Quote, al-Sa'di:** { وَالظَّاهِرُ } الذي ليس فوقه شيء

### 76. الْبَاطِنُ (Al-Batin, The Hidden)
- **Verse:** 57:3 (Al-Hadid), shown as `name`
  - هُوَ ٱلْأَوَّلُ وَٱلْـَٔاخِرُ وَٱلظَّـٰهِرُ وَٱلْبَاطِنُ ۖ وَهُوَ بِكُلِّ شَىْءٍ عَلِيمٌ
  - He is the First and the Last, the Ascendant and the Intimate, and He is, of all things, Knowing.
- **Explanation (ar):** الباطن: الذي ليس دونه شيء.
- **Explanation (en):** Al-Batin: the Hidden, and nothing is nearer than He.
- **Quote, al-Sa'di:** { وَالْبَاطِنُ } الذي ليس دونه شيء

### 77. الْوَالِي (Al-Wali, The Governor)
- **Verse:** 13:11 (Ar-Ra'd), shown as `name`
  - لَهُۥ مُعَقِّبَـٰتٌ مِّنۢ بَيْنِ يَدَيْهِ وَمِنْ خَلْفِهِۦ يَحْفَظُونَهُۥ مِنْ أَمْرِ ٱللَّهِ ۗ إِنَّ ٱللَّهَ لَا يُغَيِّرُ مَا بِقَوْمٍ حَتَّىٰ يُغَيِّرُوا۟ مَا بِأَنفُسِهِمْ ۗ وَإِذَآ أَرَادَ ٱللَّهُ بِقَوْمٍ سُوٓءًا فَلَا مَرَدَّ لَهُۥ ۚ وَمَا لَهُم مِّن دُونِهِۦ مِن وَالٍ
  - For him [i.e., each one] are successive [angels] before and behind him who protect him by the decree of Allāh. Indeed, Allāh will not change the condition of a people until they change what is in themselves. And when Allāh intends for a people ill, there is no repelling it. And there is not for them besides Him any patron.
- **Explanation (ar):** الوالي: الذي يتولى أمور عباده، فيجلب لهم المحبوب، ويدفع عنهم المكروه، وليس لهم من دونه من وال.
- **Explanation (en):** Al-Wali: the One who governs the affairs of His servants, bringing them what they love and repelling what they dislike. Besides Him they have no governor.
- **Quote, al-Sa'di:** { وَمَا لَهُمْ مِنْ دُونِهِ مِنْ وَالٍ } يتولى أمورهم فيجلب لهم المحبوب، ويدفع عنهم المكروه

### 78. الْمُتَعَالِي (Al-Muta'ali, The Supremely Exalted)
- **Verse:** 13:9 (Ar-Ra'd), shown as `name`
  - عَـٰلِمُ ٱلْغَيْبِ وَٱلشَّهَـٰدَةِ ٱلْكَبِيرُ ٱلْمُتَعَالِ
  - [He is] Knower of the unseen and the witnessed, the Grand, the Exalted.
- **Explanation (ar):** المتعالي: المتعالي على جميع خلقه بذاته وقدرته وقهره.
- **Explanation (en):** Al-Muta'ali: exalted above all His creation in His essence, His power and His dominance.
- **Quote, al-Sa'di:** { الْمُتَعَالِ } على جميع خلقه بذاته وقدرته وقهره

### 79. الْبَرُّ (Al-Barr, The Most Kind)
- **Verse:** 52:28 (At-Tur), shown as `name`
  - إِنَّا كُنَّا مِن قَبْلُ نَدْعُوهُ ۖ إِنَّهُۥ هُوَ ٱلْبَرُّ ٱلرَّحِيمُ
  - Indeed, we used to supplicate Him before. Indeed, it is He who is the Beneficent, the Merciful."
- **Explanation (ar):** البر: من برّه بعباده ورحمته إياهم أن ينيلهم رضاه والجنة، ويقيهم سخطه والنار.
- **Explanation (en):** Al-Barr: of His kindness and mercy toward His servants, He grants them His pleasure and Paradise and protects them from His anger and the Fire.
- **Quote, al-Sa'di:** فمن بره بنا ورحمته إيانا، أنالنا رضاه والجنة، ووقانا سخطه والنار

### 80. التَّوَّابُ (At-Tawwab, The Acceptor of Repentance)
- **Verse:** 2:37 (Al-Baqarah), shown as `name`
  - فَتَلَقَّىٰٓ ءَادَمُ مِن رَّبِّهِۦ كَلِمَـٰتٍ فَتَابَ عَلَيْهِ ۚ إِنَّهُۥ هُوَ ٱلتَّوَّابُ ٱلرَّحِيمُ
  - Then Adam received from his Lord [some] words, and He accepted his repentance. Indeed, it is He who is the Accepting of Repentance, the Merciful.
- **Explanation (ar):** التواب: يتوب على من تاب إليه وأناب، وتوبته نوعان: توفيقه للتوبة أولاً، ثم قبوله لها إذا اجتمعت شروطها.
- **Explanation (en):** At-Tawwab: He turns toward whoever repents and returns to Him, in two ways: first enabling the repentance, then accepting it when its conditions are met.
- **Quote, al-Sa'di:** لمن تاب إليه وأناب. وتوبته نوعان: توفيقه أولا, ثم قبوله للتوبة إذا اجتمعت شروطها ثانيا

### 81. الْمُنْتَقِمُ (Al-Muntaqim, The Avenger)
- **Verse:** 32:22 (As-Sajdah), shown as `verb`
  - وَمَنْ أَظْلَمُ مِمَّن ذُكِّرَ بِـَٔايَـٰتِ رَبِّهِۦ ثُمَّ أَعْرَضَ عَنْهَآ ۚ إِنَّا مِنَ ٱلْمُجْرِمِينَ مُنتَقِمُونَ
  - And who is more unjust than one who is reminded of the verses of his Lord; then he turns away from them? Indeed We, from the criminals, will take retribution.
- **Explanation (ar):** المنتقم: ينتقم من المجرمين الذين ذُكِّروا بآيات ربهم ثم أعرضوا عنها، فهم يستحقون شديد النقمة.
- **Explanation (en):** Al-Muntaqim: He takes retribution from the criminals who are reminded of their Lord's signs and then turn away, for they deserve severe retribution.
- **Quote, al-Sa'di:** ممن ذكر بآيات ربه، التي أوصلها إليه ربه
- **Quote, al-Sa'di:** فلم يؤمن بها، ولا اتبعها، بل أعرض عنها وتركها وراء ظهره، فهذا من أكبر المجرمين، الذين يستحقون شديد النقمة

### 82. الْعَفُوُّ (Al-'Afuww, The Pardoner)
- **Verse:** 22:60 (Al-Hajj), shown as `name`
  - ۞ ذَٰلِكَ وَمَنْ عَاقَبَ بِمِثْلِ مَا عُوقِبَ بِهِۦ ثُمَّ بُغِىَ عَلَيْهِ لَيَنصُرَنَّهُ ٱللَّهُ ۗ إِنَّ ٱللَّهَ لَعَفُوٌّ غَفُورٌ
  - That [is so]. And whoever responds [to injustice] with the equivalent of that with which he was harmed and then is tyrannized - Allāh will surely aid him. Indeed, Allāh is Pardoning and Forgiving.
- **Explanation (ar):** العفو: يعفو عن المذنبين فلا يعاجلهم بالعقوبة، ويغفر ذنوبهم فيزيلها ويزيل آثارها عنهم.
- **Explanation (en):** Al-'Afuww: He pardons sinners and does not hasten their punishment, and He forgives their sins, erasing them and their traces.
- **Quote, al-Sa'di:** يعفو عن المذنبين، فلا يعاجلهم بالعقوبة، ويغفر ذنوبهم فيزيلها، ويزيل آثارها عنهم

### 83. الرَّءُوفُ (Ar-Ra'uf, The Most Compassionate)
- **Verse:** 2:143 (Al-Baqarah), shown as `name`
  - وَكَذَٰلِكَ جَعَلْنَـٰكُمْ أُمَّةً وَسَطًا لِّتَكُونُوا۟ شُهَدَآءَ عَلَى ٱلنَّاسِ وَيَكُونَ ٱلرَّسُولُ عَلَيْكُمْ شَهِيدًا ۗ وَمَا جَعَلْنَا ٱلْقِبْلَةَ ٱلَّتِى كُنتَ عَلَيْهَآ إِلَّا لِنَعْلَمَ مَن يَتَّبِعُ ٱلرَّسُولَ مِمَّن يَنقَلِبُ عَلَىٰ عَقِبَيْهِ ۚ وَإِن كَانَتْ لَكَبِيرَةً إِلَّا عَلَى ٱلَّذِينَ هَدَى ٱللَّهُ ۗ وَمَا كَانَ ٱللَّهُ لِيُضِيعَ إِيمَـٰنَكُمْ ۚ إِنَّ ٱللَّهَ بِٱلنَّاسِ لَرَءُوفٌ رَّحِيمٌ
  - And thus We have made you a median [i.e., just] community that you will be witnesses over the people and the Messenger will be a witness over you. And We did not make the qiblah which you used to face except that We might make evident who would follow the Messenger from who would turn back on his heels. And indeed, it is difficult except for those whom Allāh has guided. And never would Allāh have caused you to lose your faith [i.e., your previous prayers]. Indeed Allāh is, to the people, Kind and Merciful.
- **Explanation (ar):** الرؤوف: شديد الرحمة بعباده عظيمها، ومن رأفته بهم أن يتم عليهم نعمته التي ابتدأهم بها.
- **Explanation (en):** Ar-Ra'uf: intensely and greatly merciful to His servants. Of His compassion, He completes for them the blessing He first began.
- **Quote, al-Sa'di:** شديد الرحمة بهم عظيمها، فمن رأفته ورحمته بهم, أن يتم عليهم نعمته التي ابتدأهم بها

### 84. مَالِكُ الْمُلْكِ (Malik al-Mulk, Owner of All Sovereignty)
- **Verse:** 3:26 (Ali 'Imran), shown as `name`
  - قُلِ ٱللَّهُمَّ مَـٰلِكَ ٱلْمُلْكِ تُؤْتِى ٱلْمُلْكَ مَن تَشَآءُ وَتَنزِعُ ٱلْمُلْكَ مِمَّن تَشَآءُ وَتُعِزُّ مَن تَشَآءُ وَتُذِلُّ مَن تَشَآءُ ۖ بِيَدِكَ ٱلْخَيْرُ ۖ إِنَّكَ عَلَىٰ كُلِّ شَىْءٍ قَدِيرٌ
  - Say, "O Allāh, Owner of Sovereignty, You give sovereignty to whom You will and You take sovereignty away from whom You will. You honor whom You will and You humble whom You will. In Your hand is [all] good. Indeed, You are over all things competent.
- **Explanation (ar):** مالك الملك: الملك المالك لجميع الممالك، فصفة الملك المطلق له، والمملكة كلها علويها وسفليها له، والتصريف والتدبير كله له.
- **Explanation (en):** Malik al-Mulk: the King who owns all dominions. Absolute sovereignty is His, the whole kingdom above and below is His, and all disposal and governance is His.
- **Quote, al-Sa'di:** أنت الملك المالك لجميع الممالك، فصفة الملك المطلق لك، والمملكة كلها علويها وسفليها لك والتصريف والتدبير كله لك

### 85. ذُو الْجَلاَلِ وَالإِكْرَامِ (Dhul-Jalali wal-Ikram, Lord of Majesty and Honour)
- **Verse:** 55:27 (Ar-Rahman), shown as `name`
  - وَيَبْقَىٰ وَجْهُ رَبِّكَ ذُو ٱلْجَلَـٰلِ وَٱلْإِكْرَامِ
  - And there will remain the Face of your Lord, Owner of Majesty and Honor.
- **Explanation (ar):** ذو الجلال والإكرام: ذو العظمة والكبرياء والمجد الذي يُعظَّم ويُبجَّل لأجله، والإكرام الذي هو سعة الفضل والجود.
- **Explanation (en):** Dhul-Jalali wal-Ikram: Owner of greatness, grandeur and glory, for which He is exalted and revered, and of honour, which is the vastness of His bounty and generosity.
- **Quote, al-Sa'di:** ذو العظمة والكبرياء والمجد، الذي يعظم ويبجل ويجل لأجله، والإكرام الذي هو سعة الفضل والجود

### 86. الْمُقْسِطُ (Al-Muqsit, The Equitable)
- **Verse:** 3:18 (Ali 'Imran), shown as `verb`
  - شَهِدَ ٱللَّهُ أَنَّهُۥ لَآ إِلَـٰهَ إِلَّا هُوَ وَٱلْمَلَـٰٓئِكَةُ وَأُو۟لُوا۟ ٱلْعِلْمِ قَآئِمًۢا بِٱلْقِسْطِ ۚ لَآ إِلَـٰهَ إِلَّا هُوَ ٱلْعَزِيزُ ٱلْحَكِيمُ
  - Allāh witnesses that there is no deity except Him, and [so do] the angels and those of knowledge - [that He is] maintaining [creation] in justice. There is no deity except Him, the Exalted in Might, the Wise.
- **Explanation (ar):** المقسط: لم يزل متصفاً بالقسط في أفعاله وتدبيره بين عباده، فهو على صراط مستقيم فيما أمر به ونهى عنه وفيما خلقه وقدّره.
- **Explanation (en):** Al-Muqsit: ever just in His acts and in His governance among His servants, upon a straight path in what He commands and forbids and in what He creates and decrees.
- **Quote, al-Sa'di:** لم يزل متصفا بالقسط في أفعاله وتدبيره بين عباده، فهو على صراط مستقيم في ما أمر به ونهى عنه، وفيما خلقه وقدره

### 87. الْجَامِعُ (Al-Jami', The Gatherer)
- **Verse:** 3:9 (Ali 'Imran), shown as `name`
  - رَبَّنَآ إِنَّكَ جَامِعُ ٱلنَّاسِ لِيَوْمٍ لَّا رَيْبَ فِيهِ ۚ إِنَّ ٱللَّهَ لَا يُخْلِفُ ٱلْمِيعَادَ
  - Our Lord, surely You will gather the people for a Day about which there is no doubt. Indeed, Allāh does not fail in His promise."
- **Explanation (ar):** الجامع: الذي يجمع الناس في يوم لا شك فيه، وهو يوم القيامة، ولا يخلف ما وعد به عباده.
- **Explanation (en):** Al-Jami': the One who will gather all people on a Day about which there is no doubt, the Day of Resurrection, and He never fails what He promised His servants.
- **Quote, al-Muyassar:** بأنك ستجمع الناس في يوم لا شَكَّ فيه، وهو يوم القيامة، إنَّك لا تُخلف ما وعَدْتَ به عبادك

### 88. الْغَنِيُّ (Al-Ghaniyy, The Self-Sufficient)
- **Verse:** 35:15 (Fatir), shown as `name`
  - ۞ يَـٰٓأَيُّهَا ٱلنَّاسُ أَنتُمُ ٱلْفُقَرَآءُ إِلَى ٱللَّهِ ۖ وَٱللَّهُ هُوَ ٱلْغَنِىُّ ٱلْحَمِيدُ
  - O mankind, you are those in need of Allāh, while Allāh is the Free of need, the Praiseworthy.
- **Explanation (ar):** الغني: الذي له الغنى التام من جميع الوجوه، فلا يحتاج إلى ما يحتاج إليه خلقه، ومن غناه أن أغنى الخلق في الدنيا والآخرة.
- **Explanation (en):** Al-Ghaniyy: the One of complete self-sufficiency in every respect, needing nothing His creation needs. Of His richness, He enriches creation in this world and the next.
- **Quote, al-Sa'di:** الذي له الغنى التام من جميع الوجوه، فلا يحتاج إلى ما يحتاج إليه خلقه
- **Quote, al-Sa'di:** ومن غناه تعالى، أن أغنى الخلق في الدنيا والآخرة

### 89. الْمُغْنِي (Al-Mughni, The Enricher)
- **Verse:** 53:48 (An-Najm), shown as `verb`
  - وَأَنَّهُۥ هُوَ أَغْنَىٰ وَأَقْنَىٰ
  - And that it is He who enriches and suffices
- **Explanation (ar):** المغني: أغنى العباد بتيسير أمر معاشهم من التجارات وأنواع المكاسب، وأفادهم من الأموال بجميع أنواعها.
- **Explanation (en):** Al-Mughni: He enriches His servants by easing their livelihood through trade and every kind of earning, and gives them wealth of every sort.
- **Quote, al-Sa'di:** أغنى العباد بتيسير أمر معاشهم من التجارات وأنواع المكاسب، من الحرف وغيرها، وأقنى أي: أفاد عباده من الأموال بجميع أنواعها

### 90. الْمَانِعُ (Al-Mani', The Withholder)
- **No verse; hadith shown instead:** Sahih al-Bukhari 844, Sahih (al-Bukhari), https://sunnah.com/bukhari:844
  - اللَّهُمَّ لاَ مَانِعَ لِمَا أَعْطَيْتَ، وَلاَ مُعْطِيَ لِمَا مَنَعْتَ
  - O Allah, none can withhold what You give, and none can give what You withhold
- **Tafsir quoted from verse:** 10:107
- **Explanation (ar):** المانع: الله وحده المعطي المانع، النافع الضار، فإذا مسّ عبده بضرّ كفقر أو مرض فلا كاشف له إلا هو.
- **Explanation (en):** Al-Mani': Allah alone gives and withholds, benefits and harms. If He touches His servant with hardship such as poverty or illness, none can remove it but He.
- **Quote, al-Sa'di:** هذا من أعظم الأدلة على أن الله وحده المستحق للعبادة، فإنه النافع الضار، المعطي المانع، الذي إذا مس بضر، كفقر ومرض، ونحوها { فَلَا كَاشِفَ لَهُ إِلَّا هُوَ }
- **REVIEW FLAG:** Name from the hadith of Bukhari 844. Explanation from al-Sa'di on 10:107, which names Allah al-Mani' directly

### 91. الضَّارُّ (Ad-Darr, The Bringer of Harm)
- **Verse:** 10:107 (Yunus), shown as `verb`
  - وَإِن يَمْسَسْكَ ٱللَّهُ بِضُرٍّ فَلَا كَاشِفَ لَهُۥٓ إِلَّا هُوَ ۖ وَإِن يُرِدْكَ بِخَيْرٍ فَلَا رَآدَّ لِفَضْلِهِۦ ۚ يُصِيبُ بِهِۦ مَن يَشَآءُ مِنْ عِبَادِهِۦ ۚ وَهُوَ ٱلْغَفُورُ ٱلرَّحِيمُ
  - And if Allāh should touch you with adversity, there is no remover of it except Him; and if He intends for you good, then there is no repeller of His bounty. He causes it to reach whom He wills of His servants. And He is the Forgiving, the Merciful.
- **Explanation (ar):** الضار: الله وحده النافع الضار، فلو اجتمع الخلق على أن يضروا أحداً لم يقدروا على شيء من ضرره إذا لم يرده الله.
- **Explanation (en):** Ad-Darr: Allah alone benefits and harms. If all creation joined to harm someone, they could not harm him at all unless Allah willed it.
- **Quote, al-Sa'di:** هذا من أعظم الأدلة على أن الله وحده المستحق للعبادة، فإنه النافع الضار، المعطي المانع
- **Quote, al-Sa'di:** ولو اجتمعوا على أن يضروا أحدا، لم يقدروا على شيء من ضرره، إذا لم يرده الله

### 92. النَّافِعُ (An-Nafi', The Bringer of Benefit)
- **Verse:** 10:107 (Yunus), shown as `verb`
  - وَإِن يَمْسَسْكَ ٱللَّهُ بِضُرٍّ فَلَا كَاشِفَ لَهُۥٓ إِلَّا هُوَ ۖ وَإِن يُرِدْكَ بِخَيْرٍ فَلَا رَآدَّ لِفَضْلِهِۦ ۚ يُصِيبُ بِهِۦ مَن يَشَآءُ مِنْ عِبَادِهِۦ ۚ وَهُوَ ٱلْغَفُورُ ٱلرَّحِيمُ
  - And if Allāh should touch you with adversity, there is no remover of it except Him; and if He intends for you good, then there is no repeller of His bounty. He causes it to reach whom He wills of His servants. And He is the Forgiving, the Merciful.
- **Explanation (ar):** النافع: الله وحده النافع الضار، فلو اجتمع الخلق على أن ينفعوا بشيء لم ينفعوا إلا بما كتبه الله.
- **Explanation (en):** An-Nafi': Allah alone benefits and harms. If all creation joined to benefit someone, they could benefit him only with what Allah has written.
- **Quote, al-Sa'di:** هذا من أعظم الأدلة على أن الله وحده المستحق للعبادة، فإنه النافع الضار، المعطي المانع
- **Quote, al-Sa'di:** لو اجتمعوا على أن ينفعوا بشيء، لم ينفعوا إلا بما كتبه الله

### 93. النُّورُ (An-Nur, The Light)
- **Verse:** 24:35 (An-Nur), shown as `name`
  - ۞ ٱللَّهُ نُورُ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۚ مَثَلُ نُورِهِۦ كَمِشْكَوٰةٍ فِيهَا مِصْبَاحٌ ۖ ٱلْمِصْبَاحُ فِى زُجَاجَةٍ ۖ ٱلزُّجَاجَةُ كَأَنَّهَا كَوْكَبٌ دُرِّىٌّ يُوقَدُ مِن شَجَرَةٍ مُّبَـٰرَكَةٍ زَيْتُونَةٍ لَّا شَرْقِيَّةٍ وَلَا غَرْبِيَّةٍ يَكَادُ زَيْتُهَا يُضِىٓءُ وَلَوْ لَمْ تَمْسَسْهُ نَارٌ ۚ نُّورٌ عَلَىٰ نُورٍ ۗ يَهْدِى ٱللَّهُ لِنُورِهِۦ مَن يَشَآءُ ۚ وَيَضْرِبُ ٱللَّهُ ٱلْأَمْثَـٰلَ لِلنَّاسِ ۗ وَٱللَّهُ بِكُلِّ شَىْءٍ عَلِيمٌ
  - Allāh is the Light of the heavens and the earth. The example of His light is like a niche within which is a lamp; the lamp is within glass, the glass as if it were a pearly [white] star lit from [the oil of] a blessed olive tree, neither of the east nor of the west, whose oil would almost glow even if untouched by fire. Light upon light. Allāh guides to His light whom He wills. And Allāh presents examples for the people, and Allāh is Knowing of all things.
- **Explanation (ar):** النور: هو بذاته نور، وحجابه نور، وبه استنار العرش والكرسي والشمس والقمر، وكتابه نور، وشرعه نور، والإيمان في قلوب عباده المؤمنين نور.
- **Explanation (en):** An-Nur: He is Light in His essence, His veil is light, and by Him the Throne, the Kursi, the sun and the moon are lit. His Book is light, His law is light, and faith in the hearts of His believing servants is light.
- **Quote, al-Sa'di:** أنه تعالى بذاته نور، وحجابه -الذي لولا لطفه، لأحرقت سبحات وجهه ما انتهى إليه بصره من خلقه- نور، وبه استنار العرش، والكرسي، والشمس، والقمر
- **Quote, al-Sa'di:** فكتابه نور، وشرعه نور، والإيمان والمعرفة في قلوب رسله وعباده المؤمنين نور

### 94. الْهَادِي (Al-Hadi, The Guide)
- **Verse:** 25:31 (Al-Furqan), shown as `name`
  - وَكَذَٰلِكَ جَعَلْنَا لِكُلِّ نَبِىٍّ عَدُوًّا مِّنَ ٱلْمُجْرِمِينَ ۗ وَكَفَىٰ بِرَبِّكَ هَادِيًا وَنَصِيرًا
  - And thus have We made for every prophet an enemy from among the criminals. But sufficient is your Lord as a guide and a helper.
- **Explanation (ar):** الهادي: الذي يهدي عبده فيحصل له المطلوب ومصالح دينه ودنياه، وكفى به هادياً ونصيراً.
- **Explanation (en):** Al-Hadi: the One who guides His servant so that he attains what he seeks and the good of his religion and worldly life. Sufficient is He as guide and helper.
- **Quote, al-Sa'di:** { وَكَفَى بِرَبِّكَ هَادِيًا } يهديك فيحصل لك المطلوب ومصالح دينك ودنياك. { وَنَصِيرًا } ينصرك على أعدائك

### 95. الْبَدِيعُ (Al-Badi', The Incomparable Originator)
- **Verse:** 2:117 (Al-Baqarah), shown as `name`
  - بَدِيعُ ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ ۖ وَإِذَا قَضَىٰٓ أَمْرًا فَإِنَّمَا يَقُولُ لَهُۥ كُن فَيَكُونُ
  - Originator of the heavens and the earth. When He decrees a matter, He only says to it, "Be," and it is.
- **Explanation (ar):** البديع: خالق السماوات والأرض على وجه قد أتقنهما وأحسنهما، على غير مثال سبق.
- **Explanation (en):** Al-Badi': the Creator of the heavens and the earth, perfecting and beautifying them, without any prior model.
- **Quote, al-Sa'di:** { بَدِيعُ السَّمَاوَاتِ وَالْأَرْضِ } أي: خالقهما على وجه قد أتقنهما وأحسنهما على غير مثال سبق

### 96. الْبَاقِي (Al-Baqi, The Everlasting)
- **Verse:** 55:27 (Ar-Rahman), shown as `verb`
  - وَيَبْقَىٰ وَجْهُ رَبِّكَ ذُو ٱلْجَلَـٰلِ وَٱلْإِكْرَامِ
  - And there will remain the Face of your Lord, Owner of Majesty and Honor.
- **Explanation (ar):** الباقي: يبقى الحي الذي لا يموت، ذو الجلال والإكرام، ذو العظمة والكبرياء والمجد.
- **Explanation (en):** Al-Baqi: there remains the Ever-Living who does not die, Owner of Majesty and Honour, of greatness, grandeur and glory.
- **Quote, al-Sa'di:** ويبقى الحي الذي لا يموت { ذُو الْجَلَالِ وَالْإِكْرَامِ } أي: ذو العظمة والكبرياء والمجد

### 97. الْوَارِثُ (Al-Warith, The Inheritor)
- **Verse:** 15:23 (Al-Hijr), shown as `verb`
  - وَإِنَّا لَنَحْنُ نُحْىِۦ وَنُمِيتُ وَنَحْنُ ٱلْوَٰرِثُونَ
  - And indeed, it is We who give life and cause death, and We are the Inheritor.
- **Explanation (ar):** الوارث: هو الذي يحيي الخلق ويميتهم، ويرث الأرض ومن عليها، وإليه يُرجعون.
- **Explanation (en):** Al-Warith: He gives creation life and causes them to die, and He inherits the earth and all upon it, and to Him all are returned.
- **Quote, al-Sa'di:** هو وحده لا شريك له الذي يحيي الخلق من العدم بعد أن لم يكونوا شيئا مذكورا ويميتهم لآجالهم التي قدرها { وَنَحْنُ الْوَارِثُونَ } كقوله: { إِنَّا نَحْنُ نَرِثُ الْأَرْضَ وَمَنْ عَلَيْهَا وَإِلَيْنَا يُرْجَعُونَ }

### 98. الرَّشِيدُ (Ar-Rashid, The Guide to the Right Way)
- **No verse; hadith shown instead:** Jami' at-Tirmidhi 3507, Da'if (al-Albani; Darussalam grade to confirm on sunnah.com), https://sunnah.com/tirmidhi:3507
  - إِنَّ لِلَّهِ تَعَالَى تِسْعَةً وَتِسْعِينَ اسْمًا مِائَةً غَيْرَ وَاحِدَةٍ مَنْ أَحْصَاهَا دَخَلَ الْجَنَّةَ
  - Indeed, Allah has ninety-nine Names, one hundred less one, whoever counts them shall enter Paradise
- **Tafsir quoted from verse:** 18:17
- **Explanation (ar):** الرشيد: لا سبيل إلى نيل الهداية إلا من الله، فهو الهادي المرشد لمصالح الدارين.
- **Explanation (en):** Ar-Rashid: there is no way to attain guidance except from Allah. He is the Guide who directs to what is right in both this world and the next.
- **Quote, al-Sa'di:** لا سبيل إلى نيل الهداية إلا من الله، فهو الهادي المرشد لمصالح الدارين
- **REVIEW FLAG:** List-only name (Tirmidhi 3507). Explanation from al-Sa'di on 18:17 (al-Hadi al-Murshid); the passage does not use the form ar-Rashid

### 99. الصَّبُورُ (As-Sabur, The Most Patient)
- **No verse; hadith shown instead:** Jami' at-Tirmidhi 3507, Da'if (al-Albani; Darussalam grade to confirm on sunnah.com), https://sunnah.com/tirmidhi:3507
  - إِنَّ لِلَّهِ تَعَالَى تِسْعَةً وَتِسْعِينَ اسْمًا مِائَةً غَيْرَ وَاحِدَةٍ مَنْ أَحْصَاهَا دَخَلَ الْجَنَّةَ
  - Indeed, Allah has ninety-nine Names, one hundred less one, whoever counts them shall enter Paradise
- **Tafsir quoted from verse:** 35:45
- **Explanation (ar):** الصبور: من كمال حلمه شدة إمهاله وإنظاره أرباب الجرائم والذنوب، فهو يمهلهم ولا يهملهم.
- **Explanation (en):** As-Sabur: of His perfect forbearance, He grants long respite to those guilty of crimes and sins. He gives them time, but does not neglect them.
- **Quote, al-Sa'di:** كمال حلمه، وشدة إمهاله وإنظاره أرباب الجرائم والذنوب
- **Quote, al-Sa'di:** يمهلهم تعالى ولا يهملهم
- **REVIEW FLAG:** List-only name (Tirmidhi 3507). Explanation from al-Sa'di on 35:45 (forbearance and respite); the passage does not name as-Sabur
