# Piechota w umundurowaniu z 1939 r.

## Jak zbudowana jest piechota w grze

Żołnierz to jedna siatka `Soldat` (około 1400 wierzchołków) ze skinningiem na szkielecie Biped z 3ds Max. Szkielet ma 34 kości, a jeden wierzchołek może zależeć od trzech kości. Kości są zapisane w pliku jako węzły `Bip01 …`. Animacje (chód, bieg, czołganie, strzelanie, obsługa działa) są wspólne dla całej piechoty i działają na tym szkielecie. Nasza wtyczka nie eksportuje takiego skinningu, dlatego piechotę robimy przez **przemalowanie** modeli z gry, a nie przez nowe modele.

## Przemalowanie

Skrypt [`scripts/retexture_infantry.py`](../scripts/retexture_infantry.py) bierze polskich strzelców z gry (`Polish_Rifle` i `Polish_Rifle_2` z `POL/Infanterie.zip`, Polskie Siły Zbrojne na Zachodzie, 1944) i przemalowuje ich tekstury:

| Element | 1944 (gra) | 1939 (wynik) |
|---|---|---|
| Mundur | brązowy battledress | bardziej zielone khaki wz. 36 |
| Szelki, pas, ładownice | jasne parciane, brytyjskie | brązowa skóra |
| Hełm | z siatką maskującą i orłem | gładki, oliwkowy, bez oznak |
| Naszywka „POLAND” na rękawie | czerwona | usunięta |
| Plecak, chlebak, oporządzenie (`_equipment`) | parciane, oliwkowe | brązowe płótno i skóra |

Siatka, szkielet i wagi zostają bajt w bajt takie same jak w grze. W kopii pliku `.Ase2NdfBin` skrypt zmienia tylko nazwy tekstur w tabeli napisów (`STRG`), więc animacje z gry działają bez zmian. Wszystkie pozostałe sekcje pliku sprawdzono pod kątem identyczności z oryginałem.

**Ograniczenie:** kształt hełmu pozostaje brytyjski, bo jest zapisany w siatce. Hełm wz. 31 wymagałby edycji siatki z zachowaniem skinningu, a tego wtyczka jeszcze nie umie.

## Użycie

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
# POL\Infanterie.zip z Modding Assets rozpakowany do folderu, np. build\src\Infanterie
& $blender --background --factory-startup --python scripts\retexture_infantry.py -- build\src\Infanterie build\pol39
```

Wynik trafia do `build/pol39`: `POL39_Rifle`, `POL39_Rifle_2` i ich wersje `_LOW`, każda z plikami `.png`, `_SC` i `_GLO`. **Te pliki pochodzą z danych gry, więc nie trafiają do repozytorium.** Odtwarza się je skryptem.

Plik [`ndf/POL39_Infanterie.ndf`](../ndf/POL39_Infanterie.ndf) definiuje te modele dla moda, w tym `ModelFile_Servant_AT_POL39` i `_Secondary` dla obsługi działa. Aby armata wz. 36 miała obsługę z 1939 r., trzeba dodać te modele do moda i w `gun_depiction` w `scripts/create_battlegroup.py` zamienić `ModelFile_Servant_AT_POL` na `ModelFile_Servant_AT_POL39`.

## Jednostka „Strzelcy 1939” (30 listopada 2026 r.)

Wpis `STRZ39_POL` w `data/units.toml`, układ `infantry`. Drużyna jest kopią polskich strzelców z gry (`Rifle_POL`): dane, animacje i wartości broni.

| Co | Skąd |
|---|---|
| Figurki | przemalowani strzelcy `POL39_Rifle` i `POL39_Rifle_2`; buduje je `scripts/build_pol39.py` przy instalacji i kopiuje do moda `export_models.py` |
| Broń w rękach | modele z gry: Kar 98k zamiast Stena i Lee-Enfielda, BAR zamiast Brena (`depiction_replace`) |
| Broń w statystykach | kopie amunicji Kar 98k i BAR-a z polskimi nazwami (kb wz. 98a, rkm wz. 28); granaty bez zmian (brytyjskie) |
| Efekty strzału | Kar 98k i BAR z gry (`replace_fx`) |
| Karta | render przemalowanej figurki; ikona nad oddziałem i widok z góry z gry |
| Paczka | cena 15, zakładka piechoty, dwie drużyny na kartę, 3 karty, każda drużyna z ciężarówką Polski Fiat 621L z plandeką |

## Obsada kb ppanc wz. 35 „Ur” (30 listopada 2026 r.)

Wpis `UR39_POL`: dwóch żołnierzy, zamiennik obsady PIAT-a z gry (`PIAT_POL`), z której pochodzą dane i animacje.

| Co | Wartość |
|---|---|
| Kb ppanc | przebicie 3, zasięg 300 m, strzał co 6 s, celność 5, 24 naboje |
| Druga broń | 2 × kb Mauser, granaty |
| Wytrzymałość, maskowanie | 2, 8,0 (jak obsada PIAT-a) |
| Cena i paczka | 10 (PIAT 15), zakładka przeciwpancerna, dwie obsady na kartę, 3 karty |
| Transport | Fiat 508 Łazik bez broni (`LAZIKT_POL`), zob. [MODEL_LAZIK](MODEL_LAZIK.md) |

- **Wartości** wzorowane na brytyjskim karabinie ppanc Boys z gry (przebicie 3, strzał co 5 s). 7TP ma w modzie pancerz czołowy 2, Panzer II w grze 3, R35 5. Danych balistycznych Ura nie przeliczano.
- **Wpis amunicji** kopiuje PIAT-a, żeby zachować zachowanie piechoty przeciwpancernej (zmiana broni w rękach, animacja), a pola pocisku są podmienione polem `set` w `units.toml`: pocisk zamiast granatu, przebicie malejące z odległością.
- **W rękach** własny model Ura (od 20 grudnia 2026 r., zob. [MODEL_UR](MODEL_UR.md)); wcześniej niemiecki PzB 39 z gry. Efekt strzału jak z Mausera, bo gra nie ma efektu karabinu ppanc dla piechoty.
- `salvos` w `units.toml` ustawia zapas wprost w seriach gry, w kolejności broni bazy.

## Dowódca plutonu 1939 (1 grudnia 2026 r.)

Wpis `DOW39_POL`: czteroosobowa drużyna dowodzenia, kopia polskiej drużyny dowódcy strzelców z gry (`Rifle_Leader_POL`).

| Co | Wartość |
|---|---|
| Broń | 2 × pm wz. 39 Mors (w grze Steny; od 9 grudnia 2026 r., zob. [MODEL_MORS](MODEL_MORS.md)), 2 × kb Mauser (w grze Lee-Enfieldy), kb ppanc Ur zamiast PIAT-a, granaty |
| Wytrzymałość, optyka, maskowanie | 4, 120, 4,0 (jak w grze) |
| Cena i paczka | 20, zakładka piechoty, 1 drużyna na kartę, 3 karty |
| Transport | Fiat 508 Łazik bez broni (`LAZIKT_POL`) |

- **Figurki** to przemalowani strzelcy. Oficer i podoficer z gry nie są jeszcze przemalowani na 1939 r., więc dowódca wygląda jak strzelec.

## Zwiadowcy 1939 (30 listopada 2026 r.)

Wpis `ZWIAD39_POL`: dwuosobowy patrol z lornetkami, rozpoznanie battlegroupy. Dane, rola i animacje z polskich zmotoryzowanych zwiadowców z gry (`Scout_Small_POL`).

| Co | Wartość |
|---|---|
| Broń | 2 × kb Mauser (w grze 2 × Sten), granaty |
| Optyka, maskowanie | 300 i 8,0, jak zwiadowcy w grze |
| Wytrzymałość | 2 |
| Cena i paczka | 15 (jak w grze), zakładka rozpoznania, jeden patrol na kartę, 3 karty |
| Transport | motocykl Sokół 1000 z wózkiem i rkm wz. 28 (`SOKOL_POL`), zob. [MODEL_SOKOL](MODEL_SOKOL.md) |

- **Lornetki** nie są osobnym modelem: w grze rozpoznanie piechoty to wartość optyki i ikona roli, a figurki trzymają broń.
- **Sokół** jest tylko transportem patrolu (cena 10, optyka 80 jak Jeep), nie osobną kartą rozpoznania. Po wysadzeniu zwiadowców zostaje jako pojazd z rkm-em.

W plikach gry drużyna piechoty składa się z kilku części i wszystkie kopiuje `build_infantry` w `create_battlegroup.py`:

- pliki figurek (`ModelFile_…` w `Gfx/Units/Common/Gfx_infanterie.ndf`); pole `figures` mówi, który nasz plik zastępuje którą figurkę bazy,
- efekty strzału każdej broni (`Weapon_…_n` w `Generated/Infanterie/GeneratedInfanterieWeaponsUnites.ndf`),
- wygląd drużyny z bronią w rękach (`SubDepiction_…`, `Gfx_…_Squad` i szablon siatek w `GeneratedDepictionInfantry.ndf`); szablon siatek dostaje `CivMask/MeshModding`, jak każda siatka moda,
- mapy efektów (`Weapons_…` i `Weapons_…_Arme_n` w `GeneratedDepictionUnitWeaponBlock.ndf`).

Ograniczenia: dowódca drużyny ma karabin zamiast pistoletu maszynowego, ale jego efekt strzału to efekt dwóch karabinów (gra nie ma efektu jednego Kar 98k). Oficer i podoficer z bazy są zastąpieni zwykłymi strzelcami, bo tylko oni są przemalowani. Hełmy mają brytyjski kształt.

