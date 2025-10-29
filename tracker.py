import json
import datetime

PLIK_PORTFOLIO = 'portfolio.json'

def wczytaj_dane():
    """Wczytuje transakcje z pliku JSON."""
    try:
        with open(PLIK_PORTFOLIO, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def zapisz_dane(dane):
    """Zapisuje transakcje do pliku JSON."""
    with open(PLIK_PORTFOLIO, 'w') as f:
        json.dump(dane, f, indent=4)

def oblicz_zysk_strata(waluta, ilosc_sprzedawana, cena_sprzedazy):
    """Oblicza zysk lub stratę dla transakcji sprzedaży."""
    transakcje = wczytaj_dane()
    transakcje_zakupu = [t for t in transakcje if t['waluta'] == waluta and t['typ'] == 'kupno']

    if not transakcje_zakupu:
        print(f"Nie znaleziono historii zakupów dla {waluta}. Nie można obliczyć zysku/straty.")
        return

    laczna_ilosc_zakupiona = sum(t['ilosc'] for t in transakcje_zakupu)
    laczny_koszt_zakupu = sum(t['ilosc'] * t['cena_za_sztuke'] for t in transakcje_zakupu)

    # Sprawdzenie, czy jest wystarczająca ilość monet do sprzedaży
    ilosc_sprzedana = sum(t['ilosc'] for t in transakcje if t['waluta'] == waluta and t['typ'] == 'sprzedaz')
    dostepna_ilosc = laczna_ilosc_zakupiona - ilosc_sprzedana

    if ilosc_sprzedawana > dostepna_ilosc:
        print(f"Błąd: Próbujesz sprzedać {ilosc_sprzedawana} {waluta}, ale posiadasz tylko {dostepna_ilosc:.8f}.")
        return False # Zwraca False, aby zasygnalizować problem

    srednia_cena_zakupu = laczny_koszt_zakupu / laczna_ilosc_zakupiona

    koszt_sprzedawanych_monet = srednia_cena_zakupu * ilosc_sprzedawana
    przychody_ze_sprzedazy = cena_sprzedazy * ilosc_sprzedawana

    zysk_strata = przychody_ze_sprzedazy - koszt_sprzedawanych_monet

    if zysk_strata >= 0:
        print(f"Zrealizowany zysk: {zysk_strata:.2f} PLN")
    else:
        print(f"Zrealizowana strata: {abs(zysk_strata):.2f} PLN")

    return True # Zwraca True, aby potwierdzić sukces

def dodaj_transakcje(typ, waluta, ilosc, cena):
    """Dodaje nową transakcję (kupno lub sprzedaż) do portfolio."""

    # Jeśli to sprzedaż, najpierw oblicz zysk/stratę
    if typ == 'sprzedaz':
        # Walidacja i obliczenia zysku/straty
        sukces = oblicz_zysk_strata(waluta.upper(), ilosc, cena)
        if not sukces:
            return # Przerwij, jeśli sprzedaż jest niemożliwa

    transakcje = wczytaj_dane()

    nowa_transakcja = {
        "data": datetime.datetime.now().isoformat(),
        "typ": typ,
        "waluta": waluta.upper(),
        "ilosc": ilosc,
        "cena_za_sztuke": cena
    }

    transakcje.append(nowa_transakcja)
    zapisz_dane(transakcje)
    print(f"Dodano transakcję: {typ.capitalize()} {ilosc} {waluta.upper()} po cenie {cena} PLN.")

def wyswietl_portfolio():
    """Oblicza i wyświetla aktualny stan posiadania każdej kryptowaluty."""
    transakcje = wczytaj_dane()
    portfolio = {}

    if not transakcje:
        print("\nPortfolio jest puste. Dodaj swoją pierwszą transakcję.")
        return

    for transakcja in transakcje:
        waluta = transakcja['waluta']
        ilosc = transakcja['ilosc']
        typ = transakcja['typ']

        if typ == 'kupno':
            portfolio[waluta] = portfolio.get(waluta, 0) + ilosc
        elif typ == 'sprzedaz':
            portfolio[waluta] = portfolio.get(waluta, 0) - ilosc

    print("\n--- Twoje Aktualne Portfolio ---")
    for waluta, ilosc in portfolio.items():
        if ilosc > 0:
            # Formatowanie do 8 miejsc po przecinku, typowe dla krypto
            print(f"{waluta}: {ilosc:.8f}")
    print("---------------------------------")


def main():
    """Główna funkcja programu do interakcji z użytkownikiem."""
    while True:
        print("\n--- Śledzenie Portfela Kryptowalut ---")
        print("1. Dodaj transakcję kupna")
        print("2. Dodaj transakcję sprzedaży")
        print("3. Wyświetl portfolio")
        print("4. Wyjdź")

        wybor = input("Wybierz opcję: ")

        if wybor == '1' or wybor == '2':
            typ = 'kupno' if wybor == '1' else 'sprzedaz'
            try:
                waluta = input("Podaj symbol kryptowaluty (np. BTC): ")
                ilosc = float(input("Podaj ilość: "))
                cena = float(input("Podaj cenę za sztukę (w PLN): "))

                if ilosc <= 0 or cena <= 0:
                    print("Ilość i cena muszą być dodatnie.")
                    continue

                dodaj_transakcje(typ, waluta, ilosc, cena)
            except ValueError:
                print("Nieprawidłowe dane. Ilość i cena muszą być liczbami.")

        elif wybor == '3':
            wyswietl_portfolio()

        elif wybor == '4':
            break

        else:
            print("Nieprawidłowa opcja. Spróbuj ponownie.")

if __name__ == "__main__":
    main()
