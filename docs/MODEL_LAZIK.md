# Polski Fiat 508 Łazik

> **20 grudnia 2026 r.:** jednostka z rkm-em (`LAZIK_POL`) została usunięta z battlegroupy, a jej rkm wz. 28 przeszedł na Sokoła 1000 (zob. [MODEL_SOKOL](MODEL_SOKOL.md)). W modzie został Łazik bez broni, `LAZIKT_POL`. Model `LAZIK` nadal powstaje przy instalacji, bo z niego brany jest karabin. Opis jednostki z rkm-em poniżej jest historyczny.

Model pochodzi ze Steel Division 2 (`POL/Vehicule/Fiat_508_Lazik_POL`), przemalowany w kamuflaż z 1936 r. Instalator czyta go z zainstalowanej gry przy każdej instalacji moda, więc **do instalacji potrzebne jest Steel Division 2** (inny folder niż domyślny: zmienna `SD2_DIR`). Wynik trafia do `build/generated/LAZIK` i nie wchodzi do repozytorium.

Model nie pochodzi z oficjalnej paczki do modowania, tylko z archiwów gry. Zgodę twórców na takie użycie potwierdził właściciel projektu; warunków licencji nie sprawdzano osobno.

## Jak powstaje

| Skrypt | Co robi |
|---|---|
| `scripts/sd2_mesh.py` | czytnik plików SD2: archiwa `.dat`, siatki i szkielety `.spk`, tekstury `.tgv` (DXT5, BC4, DXN) |
| `scripts/sd2_build.py` | funkcje wspólne z [PZL.43A](MODEL_PZL43A.md) |
| `scripts/build_lazik.py` | składa High i Mid, robi Low z Mid, przemalowuje, układa węzły jak w Jeepie z SD44 |

Kodek wierzchołków (`VBUF`) pierwszy opisał projekt [warno-blender-plugin](https://github.com/kilivan4iK/warno-blender-plugin). Nasz czytnik jest napisany od nowa; na Łaziku dał ten sam wynik co tamten dekoder (położenia, UV, trójkąty).

- **Węzły** z oryginalnego szkieletu: `Chassis` (z szybą jako drugim materiałem, zob. [SZYBY](SZYBY.md)), `Tourelle_01` → `Axe_Canon_01` → `Canon_01` (rkm), `Roue_02`, `Roue_Droite_01`, `Roue_Gauche_01`, `Driver`, `Remorque_1`, efekty.
- **Malowanie:** plamy i znaki AK zastępuje kamuflaż z 1936 r. Skóra, brezent, opony, lampy, tablice i broń zostają. Felgi są oliwkowe.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 8483 | 2048 × 2048 |
| Mid | 3171 | 1024 × 1024 |
| Low | 615 | 256 × 256 |

## Jednostka (30 listopada 2026 r.)

Wpis `LAZIK_POL` w `data/units.toml`, układ `vehicle` (pojazd z bronią bazy bez zmian).

| Co | Wartość |
|---|---|
| Baza | polski Jeep z karabinem (`Jeep_MMG_POL`) |
| Broń | rkm wz. 28: 600 m, 1020 nabojów, 189 strz./min w oknie gry, celność 4 / 2 |
| Prędkość | 25 km/h, 80 km/h po drodze |
| Wytrzymałość, maskowanie, optyka | 4, 2,5, 120 |
| Cena i paczka | 15, zakładka rozpoznania, dwa samochody na kartę, 2 karty |

- `no_gunner = true`: model SD2 nie ma miejsca strzelca, więc bez figurki przy rkm-ie, a wieżyczka nie dostaje rąk (`IKIndex`).
- `Ammo_rkm_wz28_vehicule` ma `only_by_replace_ammo`, bo kopiuje ten sam karabin z gry co ckm wz. 30.
- Alias w plikach gry musi być bez polskich liter („Fiat 508 Lazik”); nazwa wyświetlana ma „Ł”.

Do 30 listopada 2026 r. trójkąty modelu były odwrócone, a karta jednostki nie miała tekstur; poprawione razem z PZL.43A.

## Łazik transportowy (30 listopada 2026 r.)

Wpis `LAZIKT_POL`: ten sam samochód bez rkm-u, lekki transport dla dwóch żołnierzy, odpowiednik Willysa. Dane i wygląd z polskiego Jeepa transportowego z gry (`Jeep_POL`), cena 0, układ `truck`.

- Model `LAZIKT` buduje ten sam skrypt z argumentem `transport`: bez węzłów karabinu, z pomocnikami `Transport_01` (obok kierowcy) i `Transport_02` (środek tylnej kanapy), jak w Jeepie z gry. Trójkąty: 7324 / 2914 / 622.
- Jeździ nim obsada kb ppanc wz. 35 (`transporter` w `units.toml`, zob. [PIECHOTA_1939](PIECHOTA_1939.md)). Sam nie jest w żadnej paczce.
- Położenie pasażerów to szacunek z miejsca kierowcy; w grze niesprawdzone.

Generowanie moda przechodzi bez błędów. W grze jednostka nie była jeszcze sprawdzana.
