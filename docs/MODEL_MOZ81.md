# Moździerz 81 mm wz. 31 (Stokes-Brandt)

Model pochodzi ze Steel Division 2 (`GER/Canon/Brandt_81mm_Mortar`, zdobyczny moździerz francuski; Polska produkowała ten sam moździerz na licencji jako wz. 31). Instalator czyta go z zainstalowanej gry przy każdej instalacji moda, więc **do instalacji potrzebne jest Steel Division 2**. Wynik trafia do `build/generated/MOZ81` i nie wchodzi do repozytorium. Malowanie zostaje z SD2: oliwkowe.

## Układ węzłów z moździerza M1 81 mm

Jednostka kopiuje polski moździerz 3-calowy z gry. Ten pokazuje amerykański moździerz 81 mm M1 (też Brandta) i odtwarza jego animacje. Animują one tylko dwa węzły: `Chassis` (cały moździerz, gdy obsługa go niesie) i `Pied` (składanie dwójnogu). Model ma więc węzły M1, w tej samej kolejności, z tymi samymi osiami i obrotami (`NODES` w `scripts/build_moz81.py`).

| Węzeł | Typ | Co zawiera |
|---|---|---|
| `Chassis` | siatka | płyta oporowa |
| `Tube` | siatka | lufa |
| `Pied` | siatka | dwójnóg z mechanizmami i celownikiem |
| `Tourelle_01` → `Axe_Canon_01` → `Canon_01` → `Fx_tourelle1_tir_01` | pomocniki | celowanie i wylot lufy |

- Lufa nie podąża za celowaniem, tak jak w moździerzach z gry: węzły celowania to pomocniki bez siatek.
- Dwójnóg składa się wokół punktu z M1, niżej niż jego własna obejma, więc przez chwilę składania może wyglądać nienaturalnie.
- Lufa stoi pod kątem 41°, w M1 pod 55°. Wylot lufy (`Fx_tourelle1_tir_01`) jest w miejscu z naszego modelu.
- Model stoi 25 cm dalej do tyłu i 8 cm wyżej niż w SD2, żeby leżał na ziemi i obejma wypadła blisko obejmy M1.
- Obsługa stoi w miejscach z M1 (`Boites_MOZ81`).
- `Canon_01` jest tu pomocnikiem; eksporter wtyczki dopuszcza to teraz dla węzłów z własnością `eug_helper_class` (paczka zip wtyczki w `dist` nie była przebudowana).

SD2 ma tylko jedną wersję modelu; Mid i Low powstają z niej przez redukcję trójkątów. Materiał jest jak w M1: kolor, połysk, odbicia i mapa przezroczystości, bez mapy normalnych.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 2637 | 512 × 512 |
| Mid | 1183 | 256 × 256 |
| Low | 316 | 128 × 128 |

## Jednostka (30 listopada 2026 r.)

Wpis `MOZ81_POL` w `data/units.toml`: dane, broń, wygląd i polska obsługa z `Mortier_3inch_POL`.

| Co | Wartość |
|---|---|
| Broń | granaty odłamkowe (25) i dymne (12), wartości jak w moździerzu 3-calowym z gry |
| Wytrzymałość, maskowanie | 5, 2,5 |
| Prędkość | 12,5 km/h (obsługa niesie moździerz) |
| Cena i paczka | 70, zakładka artylerii, dwa moździerze na kartę, 2 karty, bez ciągnika |
