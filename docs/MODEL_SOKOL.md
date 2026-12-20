# Motocykl Sokół 1000 z wózkiem i rkm wz. 28

## Budowa jak w modelach z gry

Układ węzłów skopiowano z BMW R75 z wózkiem od Eugen (`GER/Vehicule.zip`), jedynego motocykla w Modding Assets.

| Węzeł | Typ | Rola |
|---|---|---|
| `Chassis` | siatka | rama, silnik V2, zbiornik, siodło, błotnik tylny, wózek z ramą i błotnikiem |
| `Axis` | siatka, dziecko `Chassis` | skręcająca część: widelec trapezowy, kierownica, reflektor, błotnik przedni; oś obrotu w główce ramy |
| `Tourelle_01` → `Axe_Canon_01` → `Canon_01` | siatki | sworzeń na wózku, rkm Browning wz. 28 i jego lufa |
| `Roue_Droite_01`, `Roue_03`, `Roue_02` | siatki bez rodzica | koło przednie (skrętne), tylne i koło wózka |
| `Roue_Gauche_01` | pomocnik pod `Canon_01` | skopiowany z R75; jego rola jest nieznana |
| `Tireur`, `Fx_Stress_01/02`, `Fx_tourelle1_tir_01`, `FX_Fumee_Roue_D1/G1` | pomocniki | strzelec w wózku, efekty |

Jak w R75, motocykl jest po lewej, a wózek po prawej. R75 nie ma atrap broni `Tourelle_02`–`04`, więc tu też ich nie ma.

## Wymiary

| Element | Wartość | Pochodzenie |
|---|---:|---|
| Długość | 2,23 m (model 2,35 m z lufą rkm) | Muzeum Inżynierii i Techniki w Krakowie |
| Szerokość | 1,68 m (model 1,69 m) | jw. |
| Wysokość | 1,23 m (model 1,11 m; kierowcy nie ma) | jw. |
| Rozstaw osi | 1,464 m | rysunek w trzech rzutach |
| Koła | Ø 0,69 m (opony 4.40-19), koło wózka Ø 0,68 m | rysunek, opis opon na modelu 3D |
| Długość samego motocykla | 2,22 m | rysunek, zgodna z danymi muzeum |
| Góra zbiornika / siodło / manetki / reflektor | 0,85 / 0,80 / 0,97 / 1,01 m | rysunek |

## Założenia i niepewności

- Motocykl odtworzono według rysunku w trzech rzutach z the-blueprints.com z wymiarem rozstawu osi 1464 mm (2,614 mm na piksel), dostarczonego przez autora. Pomocniczo użyto ilustracji bocznej i modelu 3D, które też dostarczył autor. Zdjęcia z Wikimedia Commons obejrzano w przeglądarce, bez pobierania. Zdjęcie z boku z muzeum (Sokół1000 MSPO14 DSC02336) posłużyło do ustalenia rozstawu osi (około dwóch średnic koła) oraz wysokości zbiornika, siodła, kierownicy i reflektora. Zdjęcia wojskowe („Rkm wz.28 na motocyklu Sokół”, „CWS M111 z ckm wz. 30”) pokazują wysoki sworzeń rkm i koło zapasowe na dziobie wózka.
- Układ wózka pochodzi z instrukcji malowania modelu kartonowego CWS M-111 z wózkiem, którą dostarczył autor. Instrukcja ma widok z przodu, z tyłu, z obu boków i z góry. Na tej podstawie kokpit jest z przodu, koło zapasowe leży płasko na tylnym pokładzie, kanister jest na ramie wózka, a na bagażniku motocykla jest poduszka dla pasażera.
- Wózek ma kształt łódki, jak na rysunku i w egzemplarzu muzealnym. Jedno ze zdjęć wojskowych pokazuje wózek skrzyniowy, więc wersje wojskowe mogły się różnić.
- Kierowcy model nie ma (usunięty 1 grudnia 2026 r.). Funkcja `build_rider` została w `build_sokol.py`, ale nie jest wywoływana.
- Malowanie to jednolity khaki, bo motocykle zwykle nie miały kamuflażu z 1936 r.
- R75 ma osobną teksturę z przezroczystością na szprychy, a tutaj szprychy są geometrią w wersji High.
- Fotel i wnętrze wózka, kanister, sakwy i układ rur ramy wózka są zrobione z ogólnej wiedzy o motocyklach z wózkiem z tego okresu, bez rysunku tego konkretnego wózka.

## Druga wersja modelu (9 grudnia 2026 r.)

Po porównaniu z BMW R75 z gry (te same widoki, skala i światło) model przebudowano:

- **Rury zamiast belek:** rama, widelec, kierownica, bagażnik i rama wózka to okrągłe rury (funkcja `rod` w `build_sokol.py`), wcześniej belki o kwadratowym przekroju.
- **Silnik:** skrzynia korbowa, dwa cylindry z żebrami, prądnica, gaźnik, skrzynia biegów, osłona łańcucha pierwotnego, łańcuch i dwie rury wydechowe do tłumika z końcówką „rybi ogon”.
- **Błotniki** o przekroju w kształcie litery C (pół elipsy, 16 odcinków po łuku w wersji High), z podpórkami. Przez nie wersja High ma 7536 trójkątów, ponad około 7000 z instrukcji; R75 z gry ma 8440 bez kierowcy.
- **Wózek** ma otwarty kokpit z podłogą, siedziskiem, oparciem i wałkiem wokół otworu; rama z rur, resory, błotnik z lampką, kanister przed kołem, koło zapasowe z oponą na tylnym pokładzie, ze szprychami namalowanymi w teksturze. Podnóżki leżą na dwóch rurach poprzecznych pod ramą.
- **Rkm wz. 28:** komora zamkowa, drewniana kolba, łoże i chwyt, magazynek, dwójnóg, rura gazowa, muszka.
- **Drobiazgi:** szkło reflektora, sygnał, prędkościomierz, korki zbiornika, dźwignia biegów, tablice, lampa tylna, klamry sakw.
- **Kolory:** każda ściana dostaje w `build_sokol.py` numer farby (atrybut `paint_id`), a `spec_sokol.PAINT` zamienia go na kolor: khaki, aluminium, żeliwo, wydech, skóra, drewno, stal broni, guma, szkło. Wcześniej kolory wyznaczały prostopadłościany w przestrzeni. Khaki jest jaśniejsze, a cieniowanie zagłębień słabsze (`AO_FLOOR`), bo cienkie rury wychodziły prawie czarne.
- **Opony** mają bieżnik w teksturze (`TYRE_TREAD`).

Wersja z 1 grudnia miała 4042 trójkąty. Renderów porównawczych z R75 nie ma w repozytorium, bo zawierają model z gry.

## Rkm wz. 28 z Fiata 508 (20 grudnia 2026 r.)

Karabin na Sokole pochodzi teraz z Fiata 508 Łazik ze Steel Division 2: to model rkm wz. 28 Eugen, dokładniejszy od naszego z prostopadłościanów. Przenosi go `scripts/build_sokol_rkm.py` przy każdej instalacji moda, po zbudowaniu Łazika (`build/generated/LAZIK`):

- węzły `Axe_Canon_01` i `Canon_01` z Fiata zastępują nasze; sworzeń `Tourelle_01`, osie obrotu i pomocniki zostają z Sokoła,
- uchwyt samochodowy (`Tourelle_01` Fiata) nie jest przenoszony,
- tekstura karabinu to kilka wysp z atlasu całego auta (2048 px), więc skrypt wypala je do własnej małej tekstury `SOKOL1000_rkm` (512 / 256 / 128 px) z nowymi współrzędnymi UV, bez mapy normalnych,
- pomocnik błysku strzału stoi na wylocie nowej lufy.

Wynik trafia do `build/generated/SOKOL1000` i stamtąd bierze go eksport, karty i ikony. **Zawiera dane gry, więc nie wchodzi do repozytorium.** W `models/SOKOL1000` zostaje nasz model z własnym karabinem jako źródło.

| Wersja | Trójkąty razem | W tym karabin |
|---|---:|---:|
| High | 8327 | 1075 |
| Mid | 3497 | 213 |
| Low | 1082 | 38 |

Wersja High przekracza „około 7000” z instrukcji moddingu (R75 z gry: 8440 bez kierowcy). Instalacja wymaga przez to Steel Division 2 także dla Sokoła.

## Budowanie

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:TK_SPEC = 'spec_sokol'
$out = 'build\sokol'
& $blender --background --factory-startup --python scripts\build_sokol.py -- $out
& $blender --background --factory-startup --python scripts\texture_tk.py -- $out
& $blender --background --factory-startup --python scripts\finalize_tk.py -- $out
```

## Źródła

- [Motocykl CWS M111 z wózkiem bocznym, Muzeum Inżynierii i Techniki w Krakowie](https://www.mit.krakow.pl/?p=12979)
- [Sokół 1000, polska Wikipedia](https://pl.wikipedia.org/wiki/Sok%C3%B3%C5%82_1000)
- [Kategoria Sokół 1000 w Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Sok%C3%B3%C5%82_1000)

## Stan

| | Sokół 1000 | BMW R75 (Eugen) |
|---|---:|---:|
| Trójkąty High | 7536 | 10 883 (8440 bez kierowcy) |
| Trójkąty Mid | 3468 | 2728 |
| Trójkąty Low | 1136 | 802 |

Wszystkie trzy pliki przechodzą eksport wtyczką. Wtyczka zgłasza tylko brak gąsienic, co jest oczekiwane.

## Jednostka w modzie (30 listopada 2026 r.)

Wpis `SOKOL_POL` w `data/units.toml`: transport zwiadowców z 1939 r. (`ZWIAD39_POL`, zob. [PIECHOTA_1939](PIECHOTA_1939.md)). Nie ma własnej karty w battlegroupie.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Jeep z karabinem (`Jeep_MMG_POL`); przewozi piechotę zamiast załóg (`"Crew"` → `"Infanterie"`) |
| Wygląd w bitwie i broń | BMW R75 z gry: koła, skręt, dźwięk, obrót karabinu |
| Uzbrojenie | rkm wz. 28, 600 nabojów (R75: MG 34) |
| Prędkość | 25 km/h w terenie, 90 km/h po drodze (R75: 25 / 100) |
| Wytrzymałość, optyka | 3 (R75 i Jeep: 4), 80 (jak Jeep) |
| Cena | 10 (Jeep z karabinem 15, R75 jako rozpoznanie 30) |

- **Strzelec** w wózku nie ma figurki: gra ma dla motocykla tylko niemieckiego strzelca, więc wpis go usuwa. Kierowcy też nie ma, motocykl jedzie pusty.
- **Znikanie:** od 1 grudnia 2026 r. Sokół ma `vanish_when_empty`, czyli te same umiejętności co transporty bez broni w grze (`Capacite_Autodestruction_camion`, `Capacite_Debarque_camion`, `Capacite_Ordre_Unload_NonArmes`): po wysadzeniu zwiadowców znika z bitwy. W grze niesprawdzone; pojazd z bronią i tymi umiejętnościami w grze nie występuje.
- **Miejsca pasażerów** są z Jeepa; model nie ma węzłów `Transport_0x`, jak R75.
