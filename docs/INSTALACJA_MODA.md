# Instalacja moda Wrzesien1939

Mod `Mod_Wrzesien1939` w całości powstaje z plików tego projektu. Instaluje go jeden skrypt.

## Wymagania

- Steel Division: Normandy 44 w `C:\Program Files (x86)\Steam\steamapps\common\Steel Division`.
- Blender 5.3 w `C:\Program Files\Blender Foundation\Blender 5.3`. Jego Python wystarcza, nic nie trzeba doinstalowywać ani pobierać.
- Gra musi być zamknięta.
- Opcjonalnie `portret_rowecki.png` w głównym folderze projektu (portret dowódcy battlegroupy). Bez niego portretem jest render czołgu.

## Uruchomienie

Dwuklik na `zainstaluj_mod.bat` w głównym folderze projektu albo:

```powershell
powershell -ExecutionPolicy Bypass -File D:\Mod\Wrzesien1939\zainstaluj_mod.ps1
```

Opcje:

| Opcja | Znaczenie |
|---|---|
| `-ModName Nazwa` | inna nazwa moda niż `Mod_Wrzesien1939` |
| `-NoActivate` | nie zmieniaj listy włączonych modów w `Config.ini` |
| `-Yes` | nie pytaj, czy przenieść istniejący mod do kopii |
| `-GameDir`, `-Blender` | inne położenie gry albo Blendera |

`-ExecutionPolicy Bypass` działa tylko dla tego jednego uruchomienia i nie zmienia ustawień systemu.

## Co robi skrypt

1. Sprawdza, czy gra jest zamknięta i czy są gra, Blender i jego Python.
2. Jeśli mod już istnieje, po potwierdzeniu przenosi go w całości do `build\mod_backup\<data>_<nazwa>`.
3. Tworzy nowy mod skryptem gry `CreateNewMod.bat`.
4. Eksportuje modele z `models\` naszą wtyczką (`scripts\export_models.py`), na razie oba 7TP.
5. Dodaje jednostki, broń, paczki i battlegroupę „Wojsko Polskie” (podpis „Wrzesień '39”) (`scripts\create_battlegroup.py`).
6. Robi karty jednostek, portret i emblemat (`scripts\make_unit_cards.py`) oraz ikony i obrazki broni (`scripts\make_unit_icons.py`, `scripts\patch_unit_icons.py`). Potem zastępuje je Twoimi grafikami z folderu [`graphic\`](../graphic/README.md), jeśli tam są (`scripts\apply_graphics.py`).
7. Uruchamia `GenerateMod.bat`. To trwa kilka minut.
8. Włącza mod: w `Saved Games\EugenSystems\SteelDivision\mod\Config.ini` ustawia `ActivatedMods = Mod_Wrzesien1939|`. Kopia poprzedniego pliku trafia do `build\mod_backup`. Inne mody zostają wyłączone, bo naraz powinien działać jeden.

Zmiany napisów i cen zrobione wcześniej w edytorze jednostek nie przetrwają ponownej instalacji. Instalator buduje mod od zera z wartości w [`data\units.toml`](USTAWIENIA_JEDNOSTEK.md). Stary mod zostaje w kopii.

Po udanym generowaniu ModGen pokazuje okienko „Mod Generation Success” i czeka na OK. Instalator sam je zamyka 20 s po zapisaniu wyniku.

Opcja `-OnlyGenerate` wstawia tylko Twoje grafiki z `graphic\` i generuje istniejący mod, bez reinstalacji:

```powershell
powershell -ExecutionPolicy Bypass -File D:\Mod\Wrzesien1939\zainstaluj_mod.ps1 -OnlyGenerate
```

## Szybka instalacja po zmianie statystyk

Po zmianie samych liczb w `data\units.toml` (ceny, pancerz, prędkość, broń, zapasy amunicji) albo kart battlegroupy wystarczy dwuklik na `tylko_statystyki.bat`, czyli:

```powershell
powershell -ExecutionPolicy Bypass -File D:\Mod\Wrzesien1939\zainstaluj_mod.ps1 -OnlyStats
```

Ten tryb działa na istniejącym modzie i pomija budowanie modeli, eksport, karty i ikony, które zajmują większość czasu pełnej instalacji:

1. Przywraca czyste pliki danych gry w folderze moda (te same, które wkłada tam `CreateNewMod.bat`). Wyeksportowane modele i grafiki zostają.
2. Dodaje jednostki i battlegroupę od nowa (`create_battlegroup.py`).
3. Podpina ikony z ostatniej pełnej instalacji (`build\unit_icons`) i własne grafiki z `graphic\`.
4. Generuje mod i włącza go w `Config.ini`.

Pełna instalacja jest potrzebna po dodaniu nowej jednostki albo broni z własnym obrazkiem, po zmianie modelu, karty lub ikony i przy pierwszej instalacji. Stary mod nie jest w tym trybie przenoszony do kopii.

## Czego mod jeszcze nie zawiera

Pozostałe modele z `models\` (bombowiec PZL.23B Karaś) nie są jeszcze jednostkami w battlegroupie. Gdy powstaną dla nich wpisy w `create_battlegroup.py`, trzeba je też dopisać do listy `MODELS` w `scripts\export_models.py`.
