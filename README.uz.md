# UzMatch

[English](README.md) · [Brauzerda sinab koʻring](https://ravshanbek-ds.github.io/uzmatch/) · [PyPI](https://pypi.org/project/uzmatch/) · [Colab](https://colab.research.google.com/github/ravshanbek-ds/uzmatch/blob/main/examples/quickstart.ipynb) · [SQLite misoli](examples/catalog.py)

Python 3.10 yoki yangiroq · MIT · Qoʻshimcha kutubxona talab qilinmaydi

**UzMatch 0.4.0** · [PyPI](https://pypi.org/project/uzmatch/) · `oʻzbekiston` deb qidirsangiz, `Ўзбекистон`, `O‘zbekiston` va `Özbekiston` topiladi. `--count` barcha mosliklarni sanaydi. [Birinchi vazifangizni tanlang](https://github.com/ravshanbek-ds/uzmatch/issues?q=is%3Aopen%20is%3Aissue%20label%3A%22good%20first%20issue%22%20no%3Aassignee%20comments%3A0).

UzMatch lotin va kirill yozuvidagi oʻzbekcha matndan soʻz qidiradi. Masalan, mijoz `qoqon` deb yozsa, katalogdagi `Qo‘qon` va `Қўқон` nomlarini topish mumkin. Natijada katalogdagi asl yozuv saqlanadi.

## Oʻrnatish

```sh
python -m pip install uzmatch
```

[Demo sahifasida](https://ravshanbek-ds.github.io/uzmatch/) hech narsa oʻrnatmasdan qidirib koʻring. Matn va qidiruv soʻzini oʻzgartiring, soʻng “Kodni nusxalash” tugmasi bilan oʻzingizga mos Python kodini oling.

## Bot yoki saytda qidirish

```python
from uzmatch import finditer

matn = "Yoʻnalishlar: Qo‘qon, Қўқон, Qarshi"
for natija in finditer(matn, "qoqon", loose=True):
    print(natija.text)
```

Natija ikki qatorda chiqadi.

```text
Qo‘qon
Қўқон
```

- `natija.start` birinchi belgining oʻrni. Hisob noldan boshlanadi.
- `natija.end` topilgan soʻzdan keyingi oʻrin. `matn[natija.start:natija.end]` asl matndan aynan shu boʻlakni oladi.
- `whole_word=True` bilan `Toshkent` soʻrovi `Toshkentda` soʻzining ichidan natija qaytarmaydi.
- `loose=True` tutuq va harf belgilarini hisobga olmaydi. Masalan, `olma` va `oʻlma` bir xil chiqishi mumkin. Bu rejimni faqat kerak boʻlganda yoqing.
- Yangi alifbodagi `ö`, `ğ`, `ş`, `ç` harflari `oʻ`, `gʻ`, `sh`, `ch` bilan bir xil qidiriladi. Masalan, `toshkent` soʻrovi `Toşkent` va `Тошкент` soʻzlarini topadi.

## Saytda topilgan soʻzni ajratib koʻrsatish

```python
from uzmatch import highlight_html

print(highlight_html("Қўқон & Qo‘qon", "qoqon", loose=True))
# <mark>Қўқон</mark> &amp; <mark>Qo‘qon</mark>
```

Funksiyaga oddiy matn bering. U maxsus belgilarni HTML uchun kodlaydi va topilgan soʻzlarni `<mark>` ichiga oladi. Natijani faqat sahifa tanasiga joylang. JavaScript, CSS yoki HTML atributlari ichida ishlatmang.

## Jadvaldagi nomlarni guruhlash

```python
from uzmatch import search_key

assert search_key("G‘ijduvon") == search_key("Ғиждувон")
```

Bir nechta yozuv bir xil kalit berishi mumkin. Jadvalda asl nomni ham saqlang. Dastur matnni tarjima qilmaydi. Ayrim oʻzlashma soʻzlar va noodatiy imloda natija farq qilishi mumkin.

## JSON Lines faylida qidirish (0.4.0)

`places.jsonl` faylida `{"name":"Yangi Тошкент","notes":"Toshkent"}` qatori bor. Faqat ismni qidirish uchun quyidagi buyruqni ishlating.

```sh
uzmatch toshkent places.jsonl --json-field name
```

```jsonl
{"line": 1, "start": 6, "end": 13, "text": "Тошкент"}
```

Pozitsiyalar JSON oʻqilgandan keyingi `name` matnida hisoblanadi. Kalit yuqori darajadagi maydon nomiga aynan mos kelishi kerak. Boʻsh qatorlar, yoʻq yoki matn boʻlmagan maydonlar oʻtkazib yuboriladi. JSON xato boʻlsa yoki qator obyekt boʻlmasa, dastur qator raqamini koʻrsatib, 2 kodi bilan toʻxtaydi. Avvalgi natijalar ekranga chiqqan boʻlishi mumkin. Mosliklarni sanash uchun `--count` qoʻshing. Fayl berilmasa, dastur standart kirishdan oʻqiydi.

Bir soʻrovni koʻp matnda ishlatish uchun uni bir marta tayyorlang. Qidiruv kaliti boʻsh boʻlsa, `Query` yaratilganda `ValueError` yuz beradi.

```python
from uzmatch import Query

query = Query("toshkent", whole_word=True)
for name in ["Тошкент", "Toşkent", "Toshkentda"]:
    print([hit.text for hit in query.finditer(name)])
```

## Faylda tekshirish

Defis bilan boshlanuvchi soʻrovni qidirish uchun uning oldiga `--` qoʻying (masalan, `--whole-word` kabi bayroqlarni `--` dan oldin yozing):

```sh
python -m uzmatch -- -test
```

Kirish qatori `a -test b` boʻlsa, natija:

```jsonl
{"line": 1, "start": 2, "end": 7, "text": "-test"}
```

Loyiha papkasida quyidagi buyruqlarni bajaring.

```sh
python -m uzmatch toshkent examples/places.txt --whole-word
python -m unittest discover -s tests -v
```

Birinchi buyruq har bir natijani alohida JSON qatorida chiqaradi. `line` birinchi qator uchun 1 dan, `start` esa har bir qator ichida 0 dan boshlanadi. Qidiruv kompyuteringizda ishlaydi.

Faqat mosliklar sonini chiqarish uchun `python -m uzmatch olma --count` buyrugʻidan foydalaning. Birinchi qatorda ikkita, ikkinchi qatorda bitta moslik topilsa, natija `3` boʻladi. Moslik topilmasa, dastur `0` ni chiqaradi va 1 kodi bilan tugaydi.

`places.txt: invalid UTF-8 input` xabari chiqsa, faylni asl kodlashida oching va nusxasini UTF-8 formatida saqlang. `stdin: invalid UTF-8 input` chiqsa, UzMatch’ga matn uzatayotgan dastur sozlamasini tekshiring. Xatodan oldin ayrim natijalar ekranga chiqqan boʻlishi mumkin. Har ikki holatda dastur 2 kodi bilan tugaydi.

Xatoga duch kelsangiz, [misol yuboring](https://github.com/ravshanbek-ds/uzmatch/issues/new?template=matching.md). Matn, soʻrov va kutilgan natijani yozing. Shaxsiy maʼlumotlarni kiritmang.

## Birinchi hissangiz

[Ochiq vazifalardan birini tanlang](https://github.com/ravshanbek-ds/uzmatch/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22). Masalan, [ketma-ket tutuq belgilarini sinang](https://github.com/ravshanbek-ds/uzmatch/issues/19), [HTML natijasini ajratib koʻrsating](https://github.com/ravshanbek-ds/uzmatch/issues/35) yoki [oʻzbekcha yoʻriqnoma yozing](https://github.com/ravshanbek-ds/uzmatch/issues/16).

1. Izohlarda kimdir vazifani boshlaganini tekshiring. Boʻsh boʻlsa, qanday yechim taklif qilayotganingizni yozing.
2. Python va qoʻllanma uchun `main`, demo sayt uchun `gh-pages` tarmogʻidan boshlang.
3. Vazifadagi tekshiruvni bajaring. Oʻsha tarmoqqa PR yuboring va tavsifda vazifa raqami bilan tekshiruv natijasini yozing.

Savollarni oʻzbekcha yoki inglizcha berishingiz mumkin. [Hissa qoʻshish qoʻllanmasi](https://github.com/ravshanbek-ds/uzmatch/blob/main/CONTRIBUTING.md)
