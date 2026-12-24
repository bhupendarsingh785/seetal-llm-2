#!/usr/bin/env python3
"""build_bhavna.py — भावनाएँ + षड्रिपु (क्रोध, लोभ, मोह, माया...) ka training text.

    python3 scripts/build_bhavna.py
Output: data/hindi-bhavna.txt

Arjun: "bhavnaayen, or krodh, lobh, moho, maya, sab kuchh system ko acche se
samjhao aur tum bhi samjho... train karna hai acche se deep research deep
learning ke sath."

Source (research): Bhagavad Gita 2.62-63, 16.21 · Shandilya Upanishad (shadripu)
· Wikipedia Arishadvargas · Indian Journal of Psychiatry (emotions, rasas)
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "hindi-bhavna.txt")

# 8 rasa (bhav) — Bharata ke 8 bhava
RASA = [
    ("प्रेम", "prem", "स्नेह, लगाव", "दिल का जुड़ाव"),
    ("हास्य", "haasya", "हँसी, आनंद", "हँसी आना"),
    ("शोक", "shok", "दुख, उदासी", "मन भारी होना"),
    ("क्रोध", "krodh", "गुस्सा", "आग सा उठना"),
    ("उत्साह", "utsaah", "जोश, हिम्मत", "काम करने का जोश"),
    ("भय", "bhay", "डर", "डर लगना"),
    ("जुगुप्सा", "jugupsa", "घृणा", "मन का घिन करना"),
    ("विस्मय", "vismay", "आश्चर्य", "हैरान होना"),
]

# aam bhavnaayein
BHAV = [
    ("खुशी", "khushi", "आनंद", "मन प्रसन्न होना"),
    ("दुख", "dukh", "दर्द, उदासी", "मन भारी होना"),
    ("डर", "dar", "भय", "खतरे का एहसास"),
    ("गुस्सा", "gussa", "क्रोध", "नाराज़गी"),
    ("प्रेम", "prem", "स्नेह", "लगाव"),
    ("ईर्ष्या", "irshya", "जलन", "दूसरे की तरक्की देख न जलना"),
    ("लज्जा", "lajja", "शर्म", "शर्मिंदगी"),
    ("गर्व", "garv", "अभिमान", "अपने पर गर्व"),
    ("आशा", "aasha", "उम्मीद", "आगे की उम्मीद"),
    ("निराशा", "nirasha", "हताशा", "उम्मीद टूटना"),
]

# shadripu — chhah shatru (Shandilya Upanishad, Gita 16.21)
SHADRIPU = [
    ("काम", "kaam", "इच्छा, लालसा", "बार-बार और चाहना", "संयम, वैराग्य"),
    ("क्रोध", "krodh", "गुस्सा", "इच्छा रुकने पर उठता है", "क्षमा"),
    ("लोभ", "lobh", "लालच", "मिलने पर भी और चाहना", "संतोष, दान"),
    ("मोह", "moh", "माया, भ्रम", "अपना-पराया का भेद", "विवेक"),
    ("मद", "mad", "अहंकार", "मैं बड़ा हूँ", "विनय"),
    ("मत्सर", "matsar", "ईर्ष्या, जलन", "दूसरों की तरक्की पर जलना", "मुदिता"),
]

MAYA = [
    ("माया", "maya", "भ्रम, धोखा", "जो दिखता है वही सच नहीं होता"),
    ("अहंकार", "ahankaar", "मैं-पन", "मैं और मेरा का भाव"),
    ("विवेक", "vivek", "भेद-बुद्धि", "सही-गलत पहचानना"),
]

# upay (antidotes)
UPAY = [
    ("क्षमा", "kshama", "क्रोध का उपाय", "माफ़ करना"),
    ("संतोष", "santosh", "लोभ का उपाय", "जो है उसी में खुश रहना"),
    ("दान", "daan", "लोभ का उपाय", "दे देना, बाँटना"),
    ("विवेक", "vivek", "मोह का उपाय", "सही-गलत की पहचान"),
    ("विनय", "vinay", "मद का उपाय", "नम्रता"),
    ("मुदिता", "mudita", "मत्सर का उपाय", "दूसरों की खुशी में खुश होना"),
    ("वैराग्य", "vairagya", "काम का उपाय", "लगाव छोड़ना"),
    ("संयम", "sanyam", "काम का उपाय", "खुद पर काबू"),
]


def main():
    L = []
    L.append("# भावनाएँ और षड्रिपु — मन के छह शत्रु\n")
    L.append("भावनाएँ मन की हलचल हैं। षड्रिपु मन के छह शत्रु हैं: "
             "काम, क्रोध, लोभ, मोह, मद, मत्सर। हर एक का मतलब और उपाय नीचे है।\n")

    L.append("## भावनाएँ — आठ रस\n")
    for n, pr, mt, kd in RASA:
        L.append(f"{n} — भाव, उच्चारण: {pr}, मतलब: {mt}, कैसा लगता है: {kd}")
    L.append("")

    L.append("## आम भावनाएँ\n")
    for n, pr, mt, kd in BHAV:
        L.append(f"{n} — भावना, उच्चारण: {pr}, मतलब: {mt}, कैसा लगता है: {kd}")
    L.append("")

    L.append("## षड्रिपु — छह शत्रु\n")
    for n, pr, mt, kd, up in SHADRIPU:
        L.append(f"{n} — षड्रिपु, उच्चारण: {pr}, मतलब: {mt}, कैसे उठता है: {kd}, उपाय: {up}")
    L.append("")

    # lobh ke prakar — Jain (Rajavartika: 4 by object) + modern psychology
    # (DOSPEG 2023: 10 domains of greed)
    L.append("## लोभ के प्रकार — जैन (चार)\n")
    for n, pr, mt in [
        ("जीवनलोभ", "jeevan lobh", "जीवन बचाने की लालसा"),
        ("आरोग्यलोभ", "aarogya lobh", "सेहत की लालसा"),
        ("इंद्रियलोभ", "indriya lobh", "इंद्रियों के सुख की लालसा"),
        ("उपभोगलोभ", "upabhog lobh", "भोग की लालसा"),
    ]:
        L.append(f"{n} — लोभ का प्रकार, उच्चारण: {pr}, मतलब: {mt}")
    L.append("")

    L.append("## लोभ के प्रकार — तीव्रता (जैन, चार)\n")
    for n, pr, mt in [
        ("अनंतानुबंधी लोभ", "anantaanubandhi lobh", "सबसे तीव्र, कृमि रंग जैसा, छूटता नहीं"),
        ("अप्रत्याख्यानी लोभ", "apratyakhyani lobh", "कीचड़ जैसा, कठिनाई से छूटता है"),
        ("प्रत्याख्यानी लोभ", "pratyakhyani lobh", "खंजन रंग जैसा, थोड़ी मेहनत से छूटता है"),
        ("संज्वलन लोभ", "sanjvalan lobh", "हल्दी जैसा, झटपट मिट जाता है"),
    ]:
        L.append(f"{n} — लोभ की तीव्रता, उच्चारण: {pr}, मतलब: {mt}")
    L.append("")

    L.append("## लोभ के प्रकार — आधुनिक (दस क्षेत्र)\n")
    for n, pr, mt in [
        ("पैसे का लोभ", "paise ka lobh", "धन की लालसा"),
        ("सामान का लोभ", "samaan ka lobh", "चीज़ों की लालसा"),
        ("ताकत का लोभ", "taakat ka lobh", "पावर की लालसा"),
        ("पहचान का लोभ", "pahchaan ka lobh", "नाम की लालसा"),
        ("प्रदर्शन का लोभ", "pradarshan ka lobh", "काम में आगे निकलने की लालसा"),
        ("ज्ञान का लोभ", "gyaan ka lobh", "जानकारी की लालसा"),
        ("रुतबे का लोभ", "rutbe ka lobh", "ओहदे की लालसा"),
        ("खाने का लोभ", "khaane ka lobh", "खाने की लालसा"),
        ("सुख का लोभ", "sukh ka lobh", "भोग की लालसा"),
        ("समय का लोभ", "samay ka lobh", "समय बचाने की लालसा"),
    ]:
        L.append(f"{n} — लोभ का क्षेत्र, उच्चारण: {pr}, मतलब: {mt}")
    L.append("")

    L.append("## लोभ और ईर्ष्या का फर्क\n")
    L.append("लोभ — अंदर से आता है: और चाहिए।")
    L.append("ईर्ष्या — बाहर से आती है: दूसरे के पास है, मुझे भी चाहिए।")
    L.append("")

    # irshya ke prakar — modern psychology (Van de Ven 2009: benign vs
    # malicious) + Indian tradition (matsarya, asuya, irshya)
    L.append("## ईर्ष्या के प्रकार — आधुनिक (दो)\n")
    for n, pr, mt in [
        ("सौम्य ईर्ष्या", "saumya irshya", "benign envy — आगे बढ़ने की चाह, खुद को ऊपर उठाना"),
        ("द्वेषपूर्ण ईर्ष्या", "dveshpurna irshya", "malicious envy — दूसरे को नीचे गिराने की चाह"),
    ]:
        L.append(f"{n} — ईर्ष्या का प्रकार, उच्चारण: {pr}, मतलब: {mt}")
    L.append("")

    L.append("## ईर्ष्या के प्रकार — भारतीय\n")
    for n, pr, mt in [
        ("मात्सर्य", "matsarya", "दूसरे की उन्नति देखकर जलना — षड्रिपु का छठा"),
        ("असूया", "asuya", "दूसरे के गुण में दोष ढूँढना, प्रशंसा सहन न करना"),
        ("ईर्ष्या", "irshya", "दूसरे को सुख देखकर जलना — उसे भी वैसा दुख न होने का बुरा लगना"),
    ]:
        L.append(f"{n} — ईर्ष्या का रूप, उच्चारण: {pr}, मतलब: {mt}")
    L.append("")

    L.append("## ईर्ष्या के मेल\n")
    L.append("ईर्ष्या + घमंड = असूया।")
    L.append("ईर्ष्या + लोभ = मात्सर्य।")
    L.append("ईर्ष्या + काम = क्रोध।")
    L.append("")

    L.append("## ईर्ष्या का उपाय\n")
    L.append("मुदिता — दूसरे की खुशी में खुश होना।")
    L.append("")

    L.append("## माया और भ्रम\n")
    for n, pr, mt, kd in MAYA:
        L.append(f"{n} — उच्चारण: {pr}, मतलब: {mt}, कैसा: {kd}")
    L.append("")

    L.append("## उपाय — शत्रु से जीत\n")
    for n, pr, mt, kd in UPAY:
        L.append(f"{n} — उपाय, उच्चारण: {pr}, किसका: {mt}, मतलब: {kd}")
    L.append("")

    # 24 Dec 2026 — research (Memory Dial ACL 2026: frequent seq easier to
    # memorize). 2 upay lines (वैराग्य, संयम) dono "किसका: काम का उपाय" ->
    # near-duplicate -> confuse. abhyas me 3x repeat.
    L.append("## अभ्यास — काम के दो उपाय\n")
    for _ in range(3):
        for n, pr, mt, kd in UPAY:
            if mt.startswith("काम"):
                L.append(f"{n} — उपाय, उच्चारण: {pr}, किसका: {mt}, मतलब: {kd}")
    L.append("")

    L.append("## गीता की बात\n")
    L.append("भगवद्गीता 2.62: इच्छा से क्रोध पैदा होता है।")
    L.append("भगवद्गीता 2.63: क्रोध से भ्रम, भ्रम से स्मृति भ्रम, स्मृति भ्रम से बुद्धि नाश।")
    L.append("भगवद्गीता 16.21: काम, क्रोध और लोभ — ये तीन नरक के द्वार हैं।")
    L.append("")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"likha: {OUT} ({len(text)} chars, {len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
