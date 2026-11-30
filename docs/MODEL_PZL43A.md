# Lekki bombowiec PZL.43A

Model pochodzi ze Steel Division 2 (`BUL/Avion/PZL_43A`, samolot bułgarski), przemalowany na polski. Instalator czyta go z zainstalowanej gry przy każdej instalacji moda, więc **do instalacji potrzebne jest Steel Division 2** (inny folder niż domyślny: zmienna `SD2_DIR`). Wynik trafia do `build/generated/PZL43A` i nie wchodzi do repozytorium.

Model nie pochodzi z oficjalnej paczki do modowania, tylko z archiwów gry. W SD2 używa go tylko Brygada Sofia, najpewniej z płatnego dodatku Men of Steel. Właściciel projektu potwierdził, że ma ten dodatek i że twórcy zgadzają się na takie użycie; warunków licencji nie sprawdzano osobno.

## Historia

PZL.43 to eksportowa odmiana PZL.23 Karaś dla Bułgarii: dłuższy kadłub, silnik Gnome-Rhône 14N, trójłopatowe śmigło, dwa karabiny do przodu. Według Wikipedii we wrześniu 1939 r. pięć samolotów PZL.43A trafiło do 41 Eskadry Rozpoznawczej.

## Jak powstaje

| Skrypt | Co robi |
|---|---|
| `scripts/sd2_mesh.py` | czytnik plików SD2 |
| `scripts/sd2_build.py` | funkcje wspólne z Łazikiem: siatki, materiał, tekstury, redukcja trójkątów |
| `scripts/build_pzl43.py` | składa model, przemalowuje, układa węzły jak w Ju 87D z SD44 |

- **Siatka:** SD2 ma tylko wersję High (15 356 trójkątów). Została zmniejszona, bo największe modele SD44 mają około 12 tys. Mid i Low powstają z tej samej siatki.
- **Węzły** są z oryginalnego szkieletu, z nazwami jak w `Ju87D_Stuka_bomb_x4`: śmigło, lotki i stery, `Tourelle_01` (km w skrzydłach), `Tourelle_02` (strzelec), `AS_1_1…4` (bomby), `Pilot`, `Pilot2`, `Pilot3`. Dwaj ostatni siedzą tyłem do kierunku lotu (`eug_tm`), jak strzelec w Ju 87.
- **Karabin pod kadłubem** jest nieruchomą częścią kadłuba, obróconą do tyłu. W SD44 nie strzela.
- **Oszklenie** jest przezroczyste, zob. [SZYBY](SZYBY.md).
- **Malowanie** jak w [P.11c](MODEL_P11.md): góra khaki, spód jasny niebieskoszary, szachownice na skrzydłach z obu stron i na sterze kierunku. Znika czerwień, żółte pasy i znaki bułgarskie. Położenie i wielkość szachownic to szacunek. Na spodzie skrzydeł z bliska widać słaby ślad cyfr „25”. Spód sterów wysokości jest khaki, bo ma wspólną teksturę z górą.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 11 032 | 2048 × 2048 |
| Mid | 3839 | 1024 × 1024 |
| Low | 1048 | 256 × 256 |

## Jednostka (30 listopada 2026 r.)

Wpis `PZL43A_POL` w `data/units.toml`.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Hurricane z bombami (`Hurricane_110_POL`), bez walki powietrznej (`no_dogfight`) |
| Broń i wygląd w locie | Ju 87D z czterema bombami 50 kg (`Ju_87_D_Stuka`) |
| Broń | 2 × km wz. 36 do przodu (tylko cele naziemne, jak w Ju 87), km wz. 37 strzelca, 4 bomby 50 kg |
| Zapas | 800, 400 i 4, jak Ju 87D |
| Prędkość | 670 w jednostkach gry, 440 w walce (Ju 87D: 700) |
| Wytrzymałość | 6 (jak w SD2; Ju 87D 7) |
| Pancerz | przód `Avion_Lourd`, reszta `Avion` |
| Cena i paczka | 90, zakładka lotnictwa, od fazy A, 2 karty po jednym samolocie |

- Bombarduje w locie poziomym i ostrzeliwuje cele z lotu nurkowego jak Hurricane. Nie nurkuje z bombami jak Stuka.
- `bombs = true` kopiuje z bazy belki, zaczepy i widoczne bomby (`build_bombs` w `create_battlegroup.py`).
- Trzeci członek załogi jest brytyjski, bo gra nie ma polskiego `Pilote3`.

## Poprawki przy okazji

- **Trójkąty modeli z SD2 były odwrócone.** `sd2_mesh.py` odwraca teraz ich kolejność. Dotyczyło to też Łazika, którego gra pokazałaby od wewnątrz.
- **P.11c latał szybciej, niż powinien:** pole `Speed` zostało z Hurricane'a (1000), choć `Maxspeed` miało 720. W samolotach gry oba pola są równe, więc generator ustawia teraz oba.
- **Karta Łazika** miała fioletowy obrazek bez tekstur.
