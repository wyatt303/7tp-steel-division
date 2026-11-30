# Czołg lekki Renault FT

Model pochodzi ze Steel Division 2 (`GER/Char/FT17`, czołg zdobyczny). Instalator czyta go z zainstalowanej gry przy każdej instalacji moda, więc **do instalacji potrzebne jest Steel Division 2**. Wynik trafia do `build/generated/FT17` i nie wchodzi do repozytorium.

We wrześniu 1939 r. Wojsko Polskie miało jeszcze ponad sto czołgów FT, w kompaniach czołgów wolnobieżnych i w pociągach pancernych (liczba z pamięci, do sprawdzenia w źródłach).

## Model

`scripts/build_ft17.py`:

- **Wersje:** High i Mid z SD2. Low powstaje z Mid przez redukcję trójkątów, bo własny Low z SD2 używa wspólnej tekstury dla wielu modeli.
- **Węzły** są z SD2 i mają ten sam układ co czołgi w SD44: `Chassis`, `Tourelle_01` → `Axe_Canon_01` → `Canon_01`, koła `Roue_D1…D11` / `Roue_G1…G11` pod pomocnikami `Roue_Elev_*`, gąsienice `Chenille_Droite_01` / `Chenille_Gauche_01`. Gąsienice z kołami wiąże eksporter wtyczki.
- **Rozpoznawanie części:** skompilowana siatka numeruje kości po swojemu, z pominięciem pomocników, więc numery nie pasują do szkieletu. Skrypt rozpoznaje części po położeniu: koła po najbliższym węźle koła, gąsienice po szerokości, a trzy pozostałe to kolejno wieża, kołyska i lufa. Gdy liczba części się nie zgadza, skrypt przerywa budowanie.
- **Gąsienice w Mid i Low** są w SD2 wstęgą jednostronną. Skrypt dodaje drugą stronę, bo pod wąskim kadłubem FT widać wewnętrzną stronę dalszej gąsienicy. Rama zawieszenia jest tam nadal jednostronna.
- **Malowanie** zostaje z SD2: jednolite oliwkowe. Zamalowane są tylko niemieckie krzyże na wieży.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 9915 | 2048 × 2048, gąsienice 256 × 256 |
| Mid | 2225 | 1024 × 1024 |
| Low | 1054 | 256 × 256 |

## Jednostka (30 listopada 2026 r.)

Wpis `FT17_POL` w `data/units.toml`, układ `vehicle`.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Cromwell (`Cromwell_V_POL`), jak 7TP i R35 |
| Broń i wygląd w bitwie | R35 z gry (`R35_GER`): armata 37 mm SA 18, 51 + 51 nabojów; bez karabinu maszynowego (`keep_turrets`, `remove_operators`) |
| Prędkość | 8 km/h, 16 km/h po drodze |
| Pancerz | przód i boki 2, tył 1 |
| Wytrzymałość, maskowanie, optyka | 6, 1,5, 60 |
| Cena i paczka | 20, zakładka czołgów, trzy czołgi na kartę, 1 karta |

Wersji z karabinem maszynowym (FT „km”) nie ma; model z SD2 ma armatę.
