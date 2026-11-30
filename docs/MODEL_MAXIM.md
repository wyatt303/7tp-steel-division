# Ckm Maxim wz. 1910

Rosyjski Maxim na podstawie kołowej Sokołowa. W Wojsku Polskim przerobiony na nabój 7,92 mm (wz. 1910/28), w 1939 r. jeszcze w jednostkach rezerwowych i Obrony Narodowej (z pamięci, do sprawdzenia w źródłach). Podstawowym ckm-em był wz. 30.

Źródłem jest model Eugen z oficjalnej paczki **Steel Division 2 Modding Assets** (`SOV/Canon.zip`, `MG_Maxim_SOV`). Skrypt `scripts/build_maxim.py` buduje model przy każdej instalacji moda; **potrzebna jest ta paczka** (zmienna `SD2_MODDING_ASSETS`). Wynik trafia do `build/generated/MAXIM` i nie wchodzi do repozytorium. Malowanie zostaje radzieckie: ciemna zieleń, bez znaków.

## Układ węzłów z Browninga M1919A3

Karabin korzysta z animacji amerykańskiego Browninga M1919A3 z gry. To niski karabin na ziemi, a jego osie leżą do 3 cm od osi Maxima, więc dopasowanie jest prawie bez strat. Vickers z gry stoi na wysokim trójnogu (lufa 30 cm wyżej) i strzelec trzymałby ręce w powietrzu.

- Węzły, ich kolejność i osie są z M1919A3 (`PIVOTS` w skrypcie): `Chassis`, `Tourelle_01`, `Axe_Canon_01`, `Canon_01`, `Fx_tourelle1_tir_01`, `hand_1`, `hand_2`, `Fx_Stress_01`, `Fx_Stress_02`.
- Koła są częścią `Chassis`, więc się nie kręcą; pomocniki kurzu spod kół usunięte.
- Uchwyty dla rąk strzelca (`hand_1`, `hand_2`) są w miejscach z Maxima.
- Cały karabin jest przesunięty o 2 cm do przodu, żeby oś kołyski trafiła w oś Browninga.
- Obsługa stoi w miejscach z SD2, które są takie same jak w grze.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 2354 | 1024 × 1024 |
| Mid | 839 | 512 × 512 |
| Low | 284 | 128 × 128 |

## Jednostka (30 listopada 2026 r.)

Wpis `MAXIM_POL` w `data/units.toml`.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Vickers (`HMG_Vickers_POL`) |
| Wygląd, obsługa, animacje | Browning M1919A3 (`weapon_base = MMG_M1919_Rangers_US`), polska obsługa |
| Broń i efekty strzału | Vickers z gry (`fire_base = HMG_Vickers_POL`), nazwa i kaliber polskie, 2500 nabojów |
| Wytrzymałość, maskowanie | 4, 4,0 |
| Prędkość, obrót | 15 km/h, ±120° |
| Poprawka z 30 listopada 2026 r. | pierwsza wersja kopiowała wpis `MMG_M1919_FR`, który sam pokazuje karabin i obsługę z wpisu Rangersów; w grze zamiast Maxima stał Browning z amerykańską obsługą |
| Cena i paczka | 20, zakładka piechoty, dwa karabiny na kartę, 2 karty, bez transportu |
