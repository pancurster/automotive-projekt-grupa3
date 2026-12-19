# automotive-projekt-grupa3

Projekt grupowy z Feature Engineering. Porównujemy modele, które na podstawie pomiarów części przewidują wynik kontroli jakości.

## Cel projektu

Chcemy przewidzieć, czy część zostanie **zaakceptowana (`Accept`) czy odrzucona (`Reject`)**. Przyjmujemy, że model wydaje ocenę **po zebraniu pomiarów z pierwszej kontroli części**.

Model korzysta z kolumn pomiarowych `M…`. Wynik, który przewidujemy, pochodzi z kolumny `Status`, gdzie `0` oznacza `Accept`, a `1` oznacza `Reject`. `Serial Number` identyfikuje część, a `Timestamp` pozwala ustalić kolejność pomiarów. Obie kolumny służą do przygotowania danych.

## Dane i podział

Dane pochodzą z arkusza `CW03carrier.xlsx`. Dla celu związanego z pierwszą kontrolą proponujemy zostawić **najwcześniejszy kompletny pomiar na numer seryjny**, według `Timestamp`.

Do porównania modeli użyjemy **tego samego zbioru testowego i tych samych foldów kroswalidacji**. Sprawdzimy, czy żaden numer seryjny nie występuje jednocześnie w treningu i teście ani po obu stronach któregokolwiek foldu.

## Porównanie modeli

W notebookach porównujemy regresję logistyczną, drzewo decyzyjne, Random Forest, Gradient Boosting i HistGradientBoosting. Sprawdzamy też wpływ PCA, SMOTE i wag klas na wyniki wybranych modeli.

Modele porównujemy na podstawie ROC-AUC, precision i recall dla `Reject` oraz macierzy pomyłek. Z macierzy odczytujemy, **ile odrzutów model wykrył, ile przeoczył i ile zaakceptowanych części błędnie oznaczył jako `Reject`**. Po przeliczeniu modeli na wspólnym podziale tabele porównawcze zapiszemy w `outputs/tables/`.

## Porównanie z regułą tolerancji

Proponowana reguła odniesienia to **„jeśli choć jeden pomiar wykracza poza dopuszczalny zakres, oznacz część jako `Reject`”**. Regułę i modele oceniamy na tym samym zbiorze testowym. Porównujemy liczbę wykrytych odrzutów, przeoczonych odrzutów i fałszywych alarmów. Dzięki temu możemy ocenić, czy model daje korzyść ponad prostą regułę.

## Pliki projektu

- `notebooks/` zawiera analizę danych oraz notebooki z modelami.
- `src/automotive/` zawiera wspólny loader danych i funkcje oceny modeli.
- `outputs/` jest miejscem na tabele, wykresy i zapisane modele.

Aby uruchomić analizę lokalnie, umieść arkusz w `data/raw/Dane automotive/CW03carrier.xlsx`. Wybierz kernel z projektowego `.venv` i uruchom notebook z katalogiem roboczym `notebooks/`.

## Configuration

1) `$ python -m venv .venv`
2) `$ source .venv/bin/activate`
3) `$ pip install -e .`

4) For tests/dev dependencies: `$ pip install -e ".[dev]"`

## Checks

- Run tests: `$ pytest`
- Run Pylint: `$ pylint src/automotive tests`
