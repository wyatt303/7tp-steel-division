# Karabin przeciwpancerny wz. 35 „Ur”

Polski karabin przeciwpancerny konstrukcji Józefa Maroszka, kaliber 7,92 mm, z bardzo długą lufą i nabojem o dużej prędkości początkowej. W 1939 r. był w kompaniach strzeleckich i szwadronach kawalerii.

| Dane | Wartość |
|---|---|
| Nabój | 7,92 × 107 mm DS |
| Magazynek | pudełkowy, 4 naboje, pod komorą zamkową |
| Długość / lufa | 1760 mm / 1200 mm |
| Masa | około 9 kg (z dwójnogiem około 10 kg) |
| Zamek | ślizgowo-obrotowy, typu Mauser |

## Model

Własny model, zbudowany z liczb przez `scripts/build_ur.py` (bez danych gry), więc jest w repozytorium: `models/UR35`.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python scripts\build_ur.py -- models\UR35
```

Zastępuje niemiecki PzB 39 z gry, który do 20 grudnia 2026 r. udawał Ura w rękach żołnierzy. Trzyma jego miejsca, żeby pasował do rąk i do ziemi:

- jedna siatka `Arme_1`, początek układu w dłoni strzelającej, stopka kolby 0,48 m za nią,
- oś lufy 0,105 m nad początkiem układu,
- stopy rozłożonego dwójnogu 0,33 m pod początkiem układu, w tym samym miejscu wzdłuż broni co w PzB 39,
- pomocnik błysku strzału `Fx_Tir_01` na wylocie lufy,
- jeden plik, bez wersji Mid i Low; jedna tekstura 256 × 256 (drewno, stal, magazynek) z mapami `_SC` i `_GLO`, bez mapy normalnych.

Model ma 476 trójkątów (PzB 39 z gry: 800). Części: drewniana kolba z łożem i płytką stopki, komora zamkowa, zamek z rączką po prawej, lufa zwężająca się ku wylotowi, hamulec wylotowy, magazynek, kabłąk i spust, szczerbinka i muszka, bączek na końcu łoża, dwójnóg ze stopkami, strzemiączka pasa.

Wspólny kod broni ręcznej (siatka, tekstury, zapis sceny) jest w `scripts/hand_weapon.py`.

Uproszczenia: kształty są z opisu i ogólnego wyglądu broni, bez rysunku wymiarowego; dwójnóg jest zawsze rozłożony (jak w PzB 39 z gry); nie ma pasa.

## W grze

- **Kto go ma:** obsada kb ppanc (`UR39_POL`) i drużyna dowódcy plutonu (`DOW39_POL`), w miejscu PIAT-a z bazowych jednostek gry.
- **Wartości broni:** bez zmian, `Ammo_kb_ppanc_wz35` (zob. [PIECHOTA_1939](PIECHOTA_1939.md)).
- **Wygląd:** wpis `[hand_weapons.Ur35]` w `data/units.toml`. Generator dodaje plik modelu (`ModelFile_Ur35`) i szablon wyglądu `Gfx_Ur35`, skopiowany z szablonu PzB 39, z maską `CivMask/MeshModding`.

Czy gra pokazuje model w rękach żołnierzy i czy dwójnóg stoi na ziemi, trzeba sprawdzić w grze.
