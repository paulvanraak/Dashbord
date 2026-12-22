# Pad door Nederland

3D-landschap met een pad van 140 stapstenen, van de Limburgse heuvels tot een vuurtoren op de Wadden.

| Map | Inhoud |
| --- | --- |
| `model/landschap.glb` | Compleet model met texturen en draaiende wieken en rotoren (Babylon, three.js, Maya, Unity) |
| `model/landschap.blend` | Bewerkbaar Blender-bestand (5.x), per onderdeel in collecties |
| `model/pad.json` | Positie en richting van iedere steen, in vlakke coördinaten (u, v, h, draaiing) |
| `viewer/` | Mobiele viewer; start met `npx serve viewer` |
| `renders/` | Stills uit Cycles |
| `bron/` | Python-code die alles opbouwt |

Iedere steen is een eigen groep `StepStones1` t/m `StepStones140`, met `StepStone_Goud_n` en `StepStone_Voet_n` (marine, oranje of cyaan).

## Opnieuw bouwen

    pip install bpy shapely scipy pillow triangle   # Python 3.13
    python bron/bouw.py        # model
    sh bron/web.sh             # webversie voor de viewer
    python bron/render.py 01   # still(s), of alles zonder nummer

Na `web.sh` met een andere bestandsgrootte: pas het getal bij `landschap.json` in `viewer/viewer.js` aan (alleen voor de laadbalk).
