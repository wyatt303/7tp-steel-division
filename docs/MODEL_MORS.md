# Pistolet maszynowy wz. 39 Mors

Polski pistolet maszynowy konstrukcji Piotra Wilniewczyca i Jana Skrzypińskiego, kaliber 9 mm Parabellum. Do września 1939 r. powstała tylko seria próbna, około 39 sztuk; trafiły m.in. do 3. Batalionu Strzelców i kompanii sztabowej 39. Dywizji Piechoty (z pamięci, do sprawdzenia w źródłach).

| Dane | Wartość |
|---|---|
| Nabój | 9 × 19 mm Parabellum |
| Magazynek | 24 naboje, wkładany od dołu w drewniany chwyt przedni |
| Długość / lufa | 970 mm / 300 mm |

## Model

Własny model, zbudowany z liczb przez `scripts/build_mors.py` (bez danych gry), więc jest w repozytorium: `models/MORS`.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python scripts\build_mors.py -- models\MORS
```

Budowa jest taka jak broni ręcznej z gry (Sten, MP40, Thompson):

- jedna siatka `Arme_1`, początek układu w dłoni strzelającej, lufa wzdłuż osi do przodu, 7 cm nad początkiem,
- pomocnik błysku strzału `Fx_Tir_01` pod `Arme_1`, na wylocie lufy,
- jeden plik, bez wersji Mid i Low,
- jedna tekstura 256 × 256 (drewno, stal, magazynek) z mapami `_SC` i `_GLO`, bez mapy normalnych.

Model ma 328 trójkątów (Thompson z gry 298, MP40 590, Sten 624). Części: drewniana kolba z łożem, chwyt pistoletowy, drewniany chwyt przedni z magazynkiem, rurowa komora zamkowa, osłona lufy, lufa z urządzeniem wylotowym, kabłąk i spust, celownik, muszka, rączka zamka, strzemiączka pasa.

Uproszczenia: kształty są z opisu i ogólnego wyglądu broni, bez rysunku wymiarowego; nie ma składanej podpórki w chwycie ani pasa.

## W grze

- **Kto go ma:** drużyna dowódcy plutonu (`DOW39_POL`), dwa pistolety w miejscu dwóch Stenów z bazowej drużyny z gry.
- **Wartości broni:** `Ammo_pm_Mors_x2`, kopia `Ammo_Sten_x2` (dwa Steny) z polską nazwą „9mm pm wz.39 Mors”. Dźwięk i efekt strzału Stena.
- **Wygląd:** wpis `[hand_weapons.Mors]` w `data/units.toml`. Generator dodaje plik modelu (`ModelFile_Mors`) i szablon wyglądu `Gfx_Mors`, skopiowany z szablonu Stena, z maską `CivMask/MeshModding` jak każda siatka moda.

## Co zmieniono w narzędziach

- **Wtyczka eksportu** przyjmuje scenę z siatką `Arme_1` bez `Chassis` (broń ręczna).
- **Importer** (`scripts/import_ase2ndfbin.py`) czyta broń ręczną z gry: plik pomija wektory zerowe i importer się na tym wywracał.
- **`scripts/export_models.py`** ma listę `WEAPONS`: modele z jednym plikiem, do `POL/Armes`.
- **`scripts/create_battlegroup.py`** obsługuje sekcję `[hand_weapons]`.

To pierwsza własna broń ręczna w modzie; czy gra pokaże ją w rękach żołnierzy, trzeba sprawdzić w grze.
