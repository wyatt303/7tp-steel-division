# Haubica 100 mm wz. 14/19 (Škoda)

Polska haubica wz. 14/19 to ta sama Škoda, co zdobyczna niemiecka 10 cm leFH 14/19(t), którą ma Steel Division. Model nie jest więc budowany od zera: bierzemy go z paczki do modowania (`GER/Canon.zip`, `Canon/leFH_14_19t`) i przemalowujemy w kamuflaż z 1936 r.

## Jak powstaje

Skrypt `scripts/build_how100.py` uruchamia instalator przy każdej instalacji moda. Wspólny kod z Boforsem 40 mm jest w `scripts/game_gun.py`. Wynik trafia do `build/generated/HOW100`, bo pochodzi z danych gry i nie może trafić do repozytorium.

- Niebieskoszarą farbę zastępuje kamuflaż z 1936 r., liczony z położenia teksela. Cienie i szczegóły zostają, goły jasny metal jest przyciemniony.
- Zostają węzły, ich kolejność, punkty obrotu i **obroty węzłów**. `Tourelle_01`, `Axe_Canon_01`, `Canon_01` i wylot lufy są w modelu pochylone o 3°, a `Remorque_2` o 18,5°. Animacje gry zapisują macierze bezwzględne z tym obrotem, więc wtyczka od wersji 1.4.0 zapisuje obroty z `eug_tm`. Porównanie z plikiem gry: kolejność, pozycje i obroty zgodne we wszystkich trzech wersjach.
- Model nie ma mapy normalnych, jak w grze (`eug_no_normal`).

| Wersja | Trójkąty | Tekstura koloru |
|---|---:|---:|
| High | 5862 | 2048 × 2048 |
| Mid | 1987 | 1024 × 1024 |
| Low | 598 | 256 × 256 |

## Jednostka w grze (30 listopada 2026 r.)

Wpis `HOW100_POL` w `data/units.toml`, układ `gun`.

| Co | Skąd |
|---|---|
| Dane jednostki | polska 25-funtówka z gry (`Canon_25pdr_POL`), z tagiem zasięgu `Arti_Portee_Moyenne` (`tag_replace`) |
| Broń, animacje, efekty | `Howz_leFH_14_19_100mm`; obsługa polska |
| Amunicja | `Ammo_Howz100_wz1419` (pośredni) i `_Direct` (na wprost): kopie leFH 14/19(t), zapas 50 pocisków |
| Zasięg | 1600 m pośrednio, 1000 m na wprost, 320 m najmniej (wartości z gry w przeliczeniu na okno jednostki) |
| Wytrzymałość, pancerz, cena | 8, `Canon_Ultra_Lourd`, 80, jak leFH 14/19(t) |
| Paczka | zakładka artylerii, faza A, dwie haubice z ciągnikami C2P na kartę (do 30 listopada 2026 r. Fiat 621L), 2 karty |

Podgląd w edytorze talii działa (model, Fiat, panel jednostki). Strzelanie, rozkładanie i holowanie w bitwie nie były sprawdzane.

## Do sprawdzenia w źródłach

- Historyczny ciągnik: wz. 14/19 była głównie konna. Ciągnik C2P jest zastępstwem.
- Kąt ostrzału poziomego 15° jest z gry; prawdziwy był węższy.
- Rok produkcji 1928 jest orientacyjny.
