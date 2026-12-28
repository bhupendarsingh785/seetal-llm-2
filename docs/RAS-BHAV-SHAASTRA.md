# Rasa-Bhava shaastra — poora Indian emotion system (research, 28 Dec 2026)

Natyashastra (Bharata) ke hisaab se **49 bhava** = 8 sthayi + 33 vyabhicari + 8 sattvika,
aur unse **9 rasa** bante hain.

## 1. Nau rasa (9) — sthayi bhava se
| Rasa | Sthayi bhava | English | Rang | Devta |
|---|---|---|---|---|
| शृंगार | rati (प्रेम) | erotic | श्याम | विष्णु |
| हास्य | hasa (हास) | comic | सफ़ेद | प्रमथ |
| करुणा | shoka (शोक) | pathetic | धूसर | यम |
| रौद्र | krodha (क्रोध) | furious | लाल | रुद्र |
| वीर | utsaha (उत्साह) | heroic | सुनहरा | इंद्र |
| भयानक | bhaya (भय) | terrible | काला | काल |
| बीभत्स | jugupsa (जुगुप्सा) | odious | नीला | महाकाल |
| अद्भुत | vismaya (विस्मय) | marvellous | पीला | ब्रह्मा |
| शांत | shama (शम) | tranquil | सफ़ेद | विष्णु |

## 2. 33 vyabhicari bhava (बदलते भाव)
निर्वेद, ग्लानि, शंका, असूया, मद, श्रम, आलस्य, दैन्य, चिंता, मोह, स्मृति, धृति,
व्रीड़ा, चपलता, हर्ष, आवेग, जड़ता, गर्व, विषाद, औत्सुक्य, निद्रा, अपस्मार, सुप्त,
विबोध, अमर्ष, अवहित्था, उग्रता, मति, व्याधि, उन्माद, मरण, त्रास, वितर्क

## 3. 8 sattvika bhava (शरीर के लक्षण)
स्तंभ, स्वेद, रोमांच, स्वरभेद, वेपथु, वैवर्ण्य, अश्रु, प्रलय

## 4. 6 shadripu (इच्छा/दोष) — `data/hindi-bhav-ichchha.jsonl`
काम, क्रोध, लोभ, मोह, अहंकार, मात्सर्य

## 5. Data files
- `data/hindi-ras-bhav.jsonl` — 9 rasa + 33 vyabhicari + 8 sattvika (naya)
- `data/hindi-bhav-ichchha.jsonl` — 15 bhav/ichchha (kaise bolo: rate, pitch, pause)
- `data/hindi-sambandh.jsonl` — 12 sambandh (तू/तुम/आप, tone)
- `data/hindi-bhav-vistar.jsonl` — 36 up-bhav (words, phrases, intensity)
- `data/hindi-emotion-lexicon.jsonl` — 10 bhav ke shabd + phrases
- `data/vaani-sentences.jsonl` — 400 sentences (10 bhav × 40)

## 6. Sources
- Natyashastra ch. 6-7 (rasa, sthayi/vyabhicari/sattvika bhava)
- Pustakalaya: Rasa, Bhava and Abhinaya
- wisdomlib: Natyashastra ch. VI
