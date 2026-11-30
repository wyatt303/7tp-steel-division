# Armata polowa 75 mm wz. 1897 (Schneider)

Podstawowa armata artylerii lekkiej Wojska Polskiego. Steel Division: Normandy 44 nie ma jej modelu, więc źródłem jest model Eugen z oficjalnej paczki **Steel Division 2 Modding Assets** (`HON/Canon.zip`, `Howz_M1897_75mm_HON`: wersja na drewnianych kołach, bez hamulca wylotowego). Skrypt `scripts/build_arm75.py` buduje model przy każdej instalacji moda; **potrzebna jest ta paczka** (inny folder niż domyślny: zmienna `SD2_MODDING_ASSETS`). Wynik trafia do `build/generated/ARM75` i nie wchodzi do repozytorium.

## Układ węzłów z sIG 33

Nasza wtyczka nie eksportuje animacji, więc armata korzysta z animacji niemieckiego działa 15 cm sIG 33 z gry. To najbliższe działo w grze: ma pojedynczy ogon i koła o promieniu 0,56 m (wz. 1897: 0,62 m). Animacje zapisują położenie każdego animowanego węzła, dlatego model ma węzły sIG 33, w tej samej kolejności i z tymi samymi osiami (`PIVOTS` w skrypcie).

| Zmiana | Skutek w grze |
|---|---|
| Tarcza, łoże górne i ogon są częścią `Chassis` (sIG nie ma siatki `Tourelle_01` ani ogona osobno) | tarcza nie obraca się z lufą; w prawdziwej armacie też była nieruchoma względem łoża |
| Oś kół leży na osi sIG, 6 cm niżej niż własna | koła i lemiesz zagłębiają się w ziemię o 6 cm |
| Kołyska obraca się wokół punktu z sIG: 0,74 m za czopami i 0,27 m nad nimi | przy dużym podniesieniu lufa odrywa się od łoża (przy 20° o około 25 cm) |
| Koła obracają się wokół punktów z sIG, 13 cm szerzej niż stoją | bez skutku, przesunięcie jest wzdłuż osi obrotu |

Inne działa były gorsze: leFH 14/19 ma oś 10 cm wyżej, więc koła wisiałyby nad ziemią, a 25-funtówka i leIG 18 mają koła dużo mniejsze. Ostatni wiersz i odrywanie lufy to rzeczy do obejrzenia w grze.

## Malowanie

Węgierski niebieskozielony lakier zastępuje kamuflaż z 1936 r., jak w [haubicy 100 mm](MODEL_HOW100.md). Drewno, stal i rdza zostają.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 7496 | 2048 × 2048 |
| Mid | 3006 | 1024 × 1024 |
| Low | 326 | 256 × 256 |

## Jednostka (30 listopada 2026 r.)

Wpis `ARM75_POL` w `data/units.toml`.

| Co | Wartość |
|---|---|
| Dane jednostki | polska 25-funtówka (`Canon_25pdr_POL`), jak haubica 100 mm |
| Wygląd, obsługa, animacje | sIG 33 (`weapon_base = Howz_sIG_33_150mm`), polska obsługa |
| Broń i efekty strzału | 7,5 cm FK 18 (`fire_base = Howz_FK18_75mm`): ogień pośredni i na wprost, 60 nabojów |
| Wytrzymałość, maskowanie | 6, 1,5 (jak FK 18) |
| Prędkość | 10 km/h |
| Obrót | ±15°, jak armaty w grze (prawdziwa: 6°) |
| Cena i paczka | 70 (FK 18: 80), zakładka artylerii, dwie armaty z Fiatami 621L na kartę, 2 karty |

`fire_base` to nowe pole: broń i efekty strzału z innego wpisu gry niż wygląd. sIG 33 strzela w grze tylko na wprost, a armata polowa powinna też strzelać ogniem pośrednim. Wartości broni są z FK 18 bez zmian; danych wz. 1897 (zasięg 11 km, szybkostrzelność) nie przeliczano na skalę gry.
