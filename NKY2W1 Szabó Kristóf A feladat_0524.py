from abc import ABC, abstractmethod
from datetime import date, datetime, timedelta


class Auto(ABC):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int):
        self.rendszam = rendszam
        self.tipus = tipus
        self.berleti_dij = berleti_dij

    @property
    def rendszam(self):
        return self.__rendszam

    @rendszam.setter
    def rendszam(self, ertek):
        if not ertek or len(ertek.strip()) < 5:
            raise ValueError("A rendszám legalább 5 karakter hosszú legyen.")
        self.__rendszam = ertek.strip().upper()

    @property
    def tipus(self):
        return self.__tipus

    @tipus.setter
    def tipus(self, ertek):
        if not ertek or not ertek.strip():
            raise ValueError("A típus nem lehet üres.")
        self.__tipus = ertek.strip()

    @property
    def berleti_dij(self):
        return self.__berleti_dij

    @berleti_dij.setter
    def berleti_dij(self, ertek):
        if not isinstance(ertek, int) or ertek <= 0:
            raise ValueError("A bérleti díj pozitív egész szám legyen.")
        self.__berleti_dij = ertek

    @abstractmethod
    def jarmu_adatok(self):
        pass

    def __str__(self):
        return f"{self.rendszam} - {self.tipus}, napi díj: {self.berleti_dij} Ft"


class Szemelyauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, ferohelyek_szama: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.ferohelyek_szama = ferohelyek_szama

    @property
    def ferohelyek_szama(self):
        return self.__ferohelyek_szama

    @ferohelyek_szama.setter
    def ferohelyek_szama(self, ertek):
        if not isinstance(ertek, int) or ertek < 2:
            raise ValueError("A férőhelyek száma legalább 2 legyen.")
        self.__ferohelyek_szama = ertek

    def jarmu_adatok(self):
        return f"Személyautó | {self} | férőhelyek: {self.ferohelyek_szama}"


class Teherauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, teherbiras_kg: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.teherbiras_kg = teherbiras_kg

    @property
    def teherbiras_kg(self):
        return self.__teherbiras_kg

    @teherbiras_kg.setter
    def teherbiras_kg(self, ertek):
        if not isinstance(ertek, int) or ertek <= 0:
            raise ValueError("A teherbírás pozitív egész szám legyen.")
        self.__teherbiras_kg = ertek

    def jarmu_adatok(self):
        return f"Teherautó | {self} | teherbírás: {self.teherbiras_kg} kg"


class Berles:
    def __init__(self, auto: Auto, berlo_neve: str, kezdo_datum: date, veg_datum: date):
        self.auto = auto
        self.berlo_neve = berlo_neve
        self.kezdo_datum = kezdo_datum
        self.veg_datum = veg_datum

    @property
    def auto(self):
        return self.__auto

    @auto.setter
    def auto(self, ertek):
        if not isinstance(ertek, Auto):
            raise ValueError("A bérléshez érvényes autó szükséges.")
        self.__auto = ertek

    @property
    def berlo_neve(self):
        return self.__berlo_neve

    @berlo_neve.setter
    def berlo_neve(self, ertek):
        if not ertek or not ertek.strip():
            raise ValueError("A bérlő neve nem lehet üres.")
        self.__berlo_neve = ertek.strip()

    @property
    def kezdo_datum(self):
        return self.__kezdo_datum

    @kezdo_datum.setter
    def kezdo_datum(self, ertek):
        if not isinstance(ertek, date):
            raise ValueError("A kezdő dátum érvénytelen.")
        if ertek < date.today():
            raise ValueError("Múltbeli dátumra nem lehet autót bérelni.")
        self.__kezdo_datum = ertek

    @property
    def veg_datum(self):
        return self.__veg_datum

    @veg_datum.setter
    def veg_datum(self, ertek):
        if not isinstance(ertek, date):
            raise ValueError("A befejező dátum érvénytelen.")
        if ertek < self.kezdo_datum:
            raise ValueError("A befejező dátum nem lehet korábbi, mint a kezdő dátum.")
        self.__veg_datum = ertek

    def napok_szama(self):
        napok = (self.veg_datum - self.kezdo_datum).days
        if napok == 0:
            return 1
        return napok

    def teljes_ar(self):
        return self.napok_szama() * self.auto.berleti_dij

    def __str__(self):
        return (
            f"{self.auto.rendszam} | {self.auto.tipus} | "
            f"bérlő: {self.berlo_neve} | "
            f"időszak: {self.kezdo_datum} - {self.veg_datum} | "
            f"napok: {self.napok_szama()} | "
            f"ár: {self.teljes_ar()} Ft"
        )


class Autokolcsonzo:
    def __init__(self, nev: str):
        self.nev = nev
        self.__autok = []
        self.__berlesek = []

    @property
    def nev(self):
        return self.__nev

    @nev.setter
    def nev(self, ertek):
        if not ertek or not ertek.strip():
            raise ValueError("A kölcsönző neve nem lehet üres.")
        self.__nev = ertek.strip()

    @property
    def autok(self):
        return tuple(self.__autok)

    @property
    def berlesek(self):
        return tuple(self.__berlesek)

    def auto_hozzaadasa(self, auto: Auto):
        if not isinstance(auto, Auto):
            raise ValueError("Csak Auto típusú objektum adható hozzá.")
        if self.auto_keresese(auto.rendszam):
            raise ValueError("Ilyen rendszámú autó már létezik.")
        self.__autok.append(auto)

    def auto_keresese(self, rendszam: str):
        rendszam = rendszam.strip().upper()
        for auto in self.__autok:
            if auto.rendszam == rendszam:
                return auto
        return None

    def auto_elerheto(self, rendszam: str, kezdo_datum: date, veg_datum: date):
        rendszam = rendszam.strip().upper()

        for berles in self.__berlesek:
            if berles.auto.rendszam == rendszam:
                # Ha az új időszak átfed egy meglévő bérléssel, akkor nem elérhető.
                if not (veg_datum <= berles.kezdo_datum or kezdo_datum >= berles.veg_datum):
                    return False

        return True

    def auto_berlese(self, rendszam: str, berlo_neve: str, kezdo_datum: date, veg_datum: date):
        auto = self.auto_keresese(rendszam)

        if auto is None:
            raise ValueError("Nincs ilyen rendszámú autó.")

        if veg_datum < kezdo_datum:
            raise ValueError("A befejező dátum nem lehet korábbi, mint a kezdő dátum.")

        if not self.auto_elerheto(rendszam, kezdo_datum, veg_datum):
            raise ValueError("Ez az autó ebben az időszakban már foglalt.")

        uj_berles = Berles(auto, berlo_neve, kezdo_datum, veg_datum)
        self.__berlesek.append(uj_berles)
        return uj_berles.teljes_ar()

    def berles_lemondasa(self, rendszam: str, berlo_neve: str, kezdo_datum: date, veg_datum: date):
        rendszam = rendszam.strip().upper()
        berlo_neve = berlo_neve.strip().lower()

        for berles in self.__berlesek:
            if (
                berles.auto.rendszam == rendszam
                and berles.berlo_neve.lower() == berlo_neve
                and berles.kezdo_datum == kezdo_datum
                and berles.veg_datum == veg_datum
            ):
                self.__berlesek.remove(berles)
                return True

        raise ValueError("Nem található ilyen bérlés, ezért nem lehet lemondani.")

    def autok_listazasa(self):
        if not self.__autok:
            return "Nincsenek autók a rendszerben."
        return "\n".join(auto.jarmu_adatok() for auto in self.__autok)

    def berlesek_listazasa(self):
        if not self.__berlesek:
            return "Nincsenek aktuális bérlések."
        return "\n".join(f"{index + 1}. {berles}" for index, berles in enumerate(self.__berlesek))


def datum_bekerese(szoveg: str):
    datum_szoveg = input(szoveg).strip()
    try:
        return datetime.strptime(datum_szoveg, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Hibás dátumformátum. Használd ezt: ÉÉÉÉ-HH-NN, például 2026-05-24.")


def minta_adatok_betoltese():
    kolcsonzo = Autokolcsonzo("Python Autókölcsönző")

    kolcsonzo.auto_hozzaadasa(Szemelyauto("ABC-123", "Toyota Corolla", 15000, 5))
    kolcsonzo.auto_hozzaadasa(Szemelyauto("DEF-456", "Suzuki Swift", 11000, 5))
    kolcsonzo.auto_hozzaadasa(Szemelyauto("JKL-321", "Opel Astra", 13000, 5))
    kolcsonzo.auto_hozzaadasa(Teherauto("GHI-789", "Ford Transit", 25000, 1400))
    kolcsonzo.auto_hozzaadasa(Teherauto("MNO-654", "Mercedes Sprinter", 28000, 1800))

    ma = date.today()

    # 5 előre felvett minta bérlés
    kolcsonzo.auto_berlese("ABC-123", "Kovács Anna", ma + timedelta(days=1), ma + timedelta(days=3))
    kolcsonzo.auto_berlese("DEF-456", "Nagy Béla", ma + timedelta(days=2), ma + timedelta(days=4))
    kolcsonzo.auto_berlese("GHI-789", "Tóth Csongor", ma + timedelta(days=5), ma + timedelta(days=7))
    kolcsonzo.auto_berlese("JKL-321", "Szabó Dóra", ma + timedelta(days=8), ma + timedelta(days=10))
    kolcsonzo.auto_berlese("MNO-654", "Kiss Péter", ma + timedelta(days=3), ma + timedelta(days=6))

    return kolcsonzo


def menu_megjelenitese():
    print("\n--- Autókölcsönző Rendszer ---")
    print("1. Autók listázása")
    print("2. Autó bérlése")
    print("3. Bérlés lemondása")
    print("4. Bérlések listázása")
    print("0. Kilépés")


def main():
    kolcsonzo = minta_adatok_betoltese()
    print(f"Üdvözöl a(z) {kolcsonzo.nev}!")

    while True:
        menu_megjelenitese()
        valasztas = input("Válassz egy menüpontot: ").strip()

        try:
            if valasztas == "1":
                print("\nElérhető autók:")
                print(kolcsonzo.autok_listazasa())

            elif valasztas == "2":
                print("\nAutó bérlése")
                print(kolcsonzo.autok_listazasa())

                rendszam = input("Rendszám: ")
                berlo_neve = input("Bérlő neve: ")
                kezdo_datum = datum_bekerese("Kezdő dátum (ÉÉÉÉ-HH-NN): ")
                veg_datum = datum_bekerese("Befejező dátum (ÉÉÉÉ-HH-NN): ")

                ar = kolcsonzo.auto_berlese(rendszam, berlo_neve, kezdo_datum, veg_datum)
                print(f"Sikeres bérlés. Fizetendő ár: {ar} Ft")

            elif valasztas == "3":
                print("\nBérlés lemondása")
                print(kolcsonzo.berlesek_listazasa())

                rendszam = input("Rendszám: ")
                berlo_neve = input("Bérlő neve: ")
                kezdo_datum = datum_bekerese("Kezdő dátum (ÉÉÉÉ-HH-NN): ")
                veg_datum = datum_bekerese("Befejező dátum (ÉÉÉÉ-HH-NN): ")

                kolcsonzo.berles_lemondasa(rendszam, berlo_neve, kezdo_datum, veg_datum)
                print("A bérlés sikeresen lemondva.")

            elif valasztas == "4":
                print("\nAktuális bérlések:")
                print(kolcsonzo.berlesek_listazasa())

            elif valasztas == "0":
                print("Kilépés. Viszlát!")
                break

            else:
                print("Érvénytelen menüpont. Próbáld újra.")

        except ValueError as hiba:
            print(f"Hiba: {hiba}")


if __name__ == "__main__":
    main()
