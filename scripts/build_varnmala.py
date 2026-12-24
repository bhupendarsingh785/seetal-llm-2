#!/usr/bin/env python3
"""build_varnmala.py — Hindi varnmala ka training text + uchcharan (pronunciation).

    python3 scripts/build_varnmala.py

Output: data/hindi-varnmala.txt
  swar (13) · vyanjan (33 + 4) · matra (13) · ank (0-9)
  har akshar ka uchcharan + har udaharan shabd ka uchcharan.

Arjun: "ab hindi varnmala ko train karo system ko or tumko bhi"
       + "or sath main shabdon ko bolne ka uccharan"
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "hindi-varnmala.txt")
ABHYAS_REPEAT = 150

# (akshar, naam, uchcharan, [(shabd, uchcharan), ...])
SWAR = [
    ("अ", "अ", "a", [("अनार", "anaar"), ("अमरूद", "amrood"), ("अब", "ab")]),
    ("आ", "आ", "aa", [("आम", "aam"), ("आँख", "aankh"), ("आकाश", "aakaash")]),
    ("इ", "इ", "i", [("इमली", "imli"), ("इतिहास", "itihaas"), ("इंद्रधनुष", "indradhanush")]),
    ("ई", "ई", "ee", [("ईख", "eekh"), ("ईमान", "eemaan"), ("ईश्वर", "eeshwar")]),
    ("उ", "उ", "u", [("उल्लू", "ulloo"), ("उजला", "ujla"), ("उपहार", "upahaar")]),
    ("ऊ", "ऊ", "oo", [("ऊन", "oon"), ("ऊँचा", "ooncha"), ("ऊर्जा", "oorja")]),
    ("ऋ", "ऋ", "ri", [("ऋषि", "rishi"), ("ऋण", "rin"), ("ऋतु", "ritu")]),
    ("ए", "ए", "e", [("एक", "ek"), ("एड़ी", "edi"), ("एहसास", "ehsaas")]),
    ("ऐ", "ऐ", "ai", [("ऐरावत", "airavat"), ("ऐश्वर्य", "aishwarya"), ("ऐनक", "ainak")]),
    ("ओ", "ओ", "o", [("ओखली", "okhli"), ("ओस", "os"), ("ओज", "oj")]),
    ("औ", "औ", "au", [("औरत", "aurat"), ("औषधि", "aushadhi"), ("औज़ार", "auzaar")]),
    ("अं", "अं", "an", [("अंगूर", "angoor"), ("अंक", "ank"), ("अंधेरा", "andhera")]),
    ("अः", "अः", "ah", [("अतः", "atah"), ("अंतः", "antah"), ("प्रातः", "praatah")]),
]

# (akshar, varg, uchcharan, [(shabd, uchcharan), ...])
VYANJAN = [
    ("क", "कवर्ग", "ka", [("कमल", "kamal"), ("कबूतर", "kabootar"), ("किताब", "kitaab")]),
    ("ख", "कवर्ग", "kha", [("खरगोश", "khargosh"), ("खिड़की", "khidki"), ("खाना", "khaana")]),
    ("ग", "कवर्ग", "ga", [("गाय", "gaay"), ("गमला", "gamla"), ("गाना", "gaana")]),
    ("घ", "कवर्ग", "gha", [("घर", "ghar"), ("घड़ी", "ghadi"), ("घास", "ghaas")]),
    ("ङ", "कवर्ग", "nga", [("वङ्मय", "vangmaya"), ("गङ्गा", "ganga")]),
    ("च", "चवर्ग", "cha", [("चाँद", "chaand"), ("चम्मच", "chammach"), ("चाय", "chaay")]),
    ("छ", "चवर्ग", "chha", [("छत", "chhat"), ("छाता", "chhaata"), ("छोटा", "chhota")]),
    ("ज", "चवर्ग", "ja", [("जल", "jal"), ("जहाज़", "jahaaz"), ("जंगल", "jangal")]),
    ("झ", "चवर्ग", "jha", [("झंडा", "jhanda"), ("झरना", "jharna"), ("झूला", "jhoola")]),
    ("ञ", "चवर्ग", "nya", [("चञ्चल", "chanchal"), ("पञ्च", "pancha")]),
    ("ट", "टवर्ग", "ta (मूर्धन्य)", [("टमाटर", "tamaatar"), ("टोपी", "topi"), ("टहल", "tahal")]),
    ("ठ", "टवर्ग", "tha (मूर्धन्य)", [("ठंड", "thand"), ("ठेला", "thela"), ("ठहरना", "thaharna")]),
    ("ड", "टवर्ग", "da (मूर्धन्य)", [("डमरू", "damroo"), ("डाकिया", "daakiya"), ("डर", "dar")]),
    ("ढ", "टवर्ग", "dha (मूर्धन्य)", [("ढोल", "dhol"), ("ढक्कन", "dhakkan"), ("ढलान", "dhalaan")]),
    ("ण", "टवर्ग", "na (मूर्धन्य)", [("बाण", "baan"), ("रामायण", "raamaayan"), ("पाणि", "paani")]),
    ("त", "तवर्ग", "ta (दन्त्य)", [("तारा", "taara"), ("तस्वीर", "tasveer"), ("तालाब", "taalaab")]),
    ("थ", "तवर्ग", "tha (दन्त्य)", [("थाली", "thaali"), ("थर्मस", "tharmas"), ("थकान", "thakaan")]),
    ("द", "तवर्ग", "da (दन्त्य)", [("दवा", "dawa"), ("दरवाज़ा", "darwaaza"), ("दिन", "din")]),
    ("ध", "तवर्ग", "dha (दन्त्य)", [("धन", "dhan"), ("धरती", "dharti"), ("धागा", "dhaaga")]),
    ("न", "तवर्ग", "na (दन्त्य)", [("नदी", "nadi"), ("नमक", "namak"), ("नाव", "naav")]),
    ("प", "पवर्ग", "pa", [("पतंग", "patang"), ("पानी", "paani"), ("पर्वत", "parvat")]),
    ("फ", "पवर्ग", "pha", [("फल", "phal"), ("फूल", "phool"), ("फसल", "fasal")]),
    ("ब", "पवर्ग", "ba", [("बकरी", "bakri"), ("बस्ता", "basta"), ("बादल", "baadal")]),
    ("भ", "पवर्ग", "bha", [("भालू", "bhaaloo"), ("भोजन", "bhojan"), ("भाई", "bhaai")]),
    ("म", "पवर्ग", "ma", [("मछली", "machhli"), ("माता", "maata"), ("मकान", "makaan")]),
    ("य", "अंतःस्थ", "ya", [("यज्ञ", "yagya"), ("यात्रा", "yaatra"), ("याद", "yaad")]),
    ("र", "अंतःस्थ", "ra", [("राजा", "raaja"), ("रोटी", "roti"), ("रात", "raat")]),
    ("ल", "अंतःस्थ", "la", [("लड़का", "ladka"), ("लड्डू", "laddoo"), ("लकड़ी", "lakdi")]),
    ("व", "अंतःस्थ", "va", [("वकील", "vakeel"), ("वर्षा", "varsha"), ("वन", "van")]),
    ("श", "ऊष्म", "sha", [("शेर", "sher"), ("शहर", "shahar"), ("शिक्षा", "shiksha")]),
    ("ष", "ऊष्म", "sha (मूर्धन्य)", [("षट्कोण", "shatkon"), ("भाषा", "bhaasha"), ("विष", "vish")]),
    ("स", "ऊष्म", "sa", [("सूरज", "sooraj"), ("सपना", "sapna"), ("सड़क", "sadak")]),
    ("ह", "ऊष्म", "ha", [("हाथी", "haathi"), ("हवा", "hawa"), ("हल", "hal")]),
]

SANYUKT = [
    ("क्ष", "क् + ष", "ksha", [("क्षत्रिय", "kshatriya"), ("क्षेत्र", "kshetra"), ("अक्षर", "akshar")]),
    ("त्र", "त् + र", "tra", [("त्रिशूल", "trishool"), ("पत्र", "patra"), ("त्रिकोण", "trikon")]),
    ("ज्ञ", "ज् + ञ", "gya", [("ज्ञान", "gyaan"), ("ज्ञात", "gyaat"), ("विज्ञान", "vigyaan")]),
    ("श्र", "श् + र", "shra", [("श्रम", "shram"), ("श्रद्धा", "shraddha"), ("श्री", "shree")]),
]

# (matra, naam, uchcharan, [(shabd, uchcharan), ...])
MATRA = [
    ("ा", "आ की मात्रा (काना)", "aa", [("का", "kaa"), ("माला", "maala"), ("कान", "kaan")]),
    ("ि", "इ की मात्रा (छोटी इ)", "i", [("कि", "ki"), ("मिल", "mil"), ("दिन", "din")]),
    ("ी", "ई की मात्रा (बड़ी ई)", "ee", [("की", "kee"), ("नदी", "nadee"), ("सीता", "seeta")]),
    ("ु", "उ की मात्रा (छोटा उ)", "u", [("कु", "ku"), ("गुलाब", "gulaab"), ("सुनना", "sunna")]),
    ("ू", "ऊ की मात्रा (बड़ा ऊ)", "oo", [("कू", "koo"), ("फूल", "phool"), ("दूध", "doodh")]),
    ("ृ", "ऋ की मात्रा", "ri", [("कृपा", "kripa"), ("मृग", "mrig"), ("वृक्ष", "vriksh")]),
    ("े", "ए की मात्रा", "e", [("के", "ke"), ("मेला", "mela"), ("खेल", "khel")]),
    ("ै", "ऐ की मात्रा", "ai", [("कै", "kai"), ("बैल", "bail"), ("मैदान", "maidaan")]),
    ("ो", "ओ की मात्रा", "o", [("को", "ko"), ("मोर", "mor"), ("सोना", "sona")]),
    ("ौ", "औ की मात्रा", "au", [("कौ", "kau"), ("कौन", "kaun"), ("दौड़", "daud")]),
    ("ं", "अनुस्वार", "an", [("रंग", "rang"), ("चंदा", "chanda"), ("गंगा", "ganga")]),
    ("ँ", "चंद्रबिंदु", "an (नाक से)", [("चाँद", "chaand"), ("गाँव", "gaanv"), ("पाँच", "paanch")]),
    ("ः", "विसर्ग", "ah", [("रामः", "raamah"), ("अतः", "atah"), ("प्रातः", "praatah")]),
]

ANK = [("०", "शून्य", "shunya"), ("१", "एक", "ek"), ("२", "दो", "do"),
       ("३", "तीन", "teen"), ("४", "चार", "chaar"), ("५", "पाँच", "paanch"),
       ("६", "छह", "chhah"), ("७", "सात", "saat"), ("८", "आठ", "aath"),
       ("९", "नौ", "nau")]


def _ex(pairs):
    return ", ".join(f"{w} ({p})" for w, p in pairs)


def main():
    L = []
    L.append("# हिंदी वर्णमाला — उच्चारण के साथ\n")
    L.append("हिंदी वर्णमाला में स्वर, व्यंजन, मात्राएँ और अंक होते हैं। "
             "हर अक्षर और शब्द का उच्चारण (pronunciation) नीचे दिया है।\n")

    L.append("## स्वर (13)\n")
    L.append("स्वर वे अक्षर हैं जो अपने आप बोले जाते हैं: अ आ इ ई उ ऊ ऋ ए ऐ ओ औ अं अः।\n")
    for ch, nm, pr, ex in SWAR:
        L.append(f"{ch} — स्वर, उच्चारण: {pr}, उदाहरण: {_ex(ex)}")
    L.append("")

    L.append("## व्यंजन (33)\n")
    L.append("व्यंजन वे अक्षर हैं जो स्वर के सहारे बोले जाते हैं: क ख ग घ ङ, च छ ज झ ञ, "
             "ट ठ ड ढ ण, त थ द ध न, प फ ब भ म, य र ल व, श ष स ह।\n")
    for ch, varg, pr, ex in VYANJAN:
        L.append(f"{ch} — व्यंजन, {varg}, उच्चारण: {pr}, उदाहरण: {_ex(ex)}")
    L.append("")

    L.append("## संयुक्त व्यंजन (4)\n")
    for ch, how, pr, ex in SANYUKT:
        L.append(f"{ch} — संयुक्त व्यंजन ({how}), उच्चारण: {pr}, उदाहरण: {_ex(ex)}")
    L.append("")

    L.append("## मात्राएँ (13)\n")
    for m, nm, pr, ex in MATRA:
        # "मात्रा," category — warna swar line se confuse hota hai
        # (uchcharan same: o, au, an, ah)
        L.append(f"{m} — मात्रा, {nm}, उच्चारण: {pr}, उदाहरण: {_ex(ex)}")
    L.append("")

    L.append("## अंक (0-9)\n")
    for d, nm, pr in ANK:
        L.append(f"{d} — {nm}, उच्चारण: {pr}")
    L.append("")

    # 24 Dec 2026 — research: frequent sequences easier to memorize
    # (Memory Dial ACL 2026); skewed frequency hurts (Cram Less to Fit More).
    # 3 matra lines (ं ँ ः) swar अं/अः se near-duplicate -> confuse.
    # unko abhyas me 3 baar dohrao (frequency up).
    L.append("## अभ्यास — अनुस्वार, चंद्रबिंदु, विसर्ग\n")
    for _ in range(3):
        for m, nm, pr, ex in MATRA[-3:]:
            L.append(f"{m} — मात्रा, {nm}, उच्चारण: {pr}, उदाहरण: {_ex(ex)}")
    L.append("")

    L.append("## क्रम\n")
    L.append("वर्णमाला का क्रम: क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह।")
    L.append("स्वर का क्रम: अ आ इ ई उ ऊ ऋ ए ऐ ओ औ अं अः।")
    L.append("")

    # 24 Dec 2026 — sab datasets ke saath train karte waqt varnmala ka abhyas
    # chahiye tha (sirf 4854 tokens = 0.22% tha -> model ne seekha hi nahi).
    # Baaki datasets jaisa: sab content lines barabar 150x.
    content = list(dict.fromkeys(x for x in L if "—" in x and not x.startswith("#")))
    L.append("## अभ्यास — सभी पंक्तियाँ\n")
    for _ in range(ABHYAS_REPEAT):
        L.extend(content)
    L.append("")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"likha: {OUT} ({len(text)} chars, {len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
