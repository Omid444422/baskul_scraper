from scraper import Scraper
from scraper_api import ScraperApi


def print_header(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def pause():
    input("\nbaraye edame Enter bezan...")


def scraper_menu():
    scraper = None

    while True:
        print_header("Scraper Menu")
        print("1) ejraye browser va sakht object Scraper")
        print("2) login ba phone number")
        print("3) load auth info")
        print("4) check auth")
        print("5) bazgasht be menu asli")

        choice = input("\nentekhab kon: ").strip()

        if choice == "1":
            try:
                scraper = Scraper()
                print("Scraper ba movafaghiat ijad شد va browser baz shod.")
            except Exception as e:
                print(f"khata dar ijad Scraper: {e}")
            pause()

        elif choice == "2":
            if scraper is None:
                print("Aval bayad option 1 ro bezani ta Scraper sakhte beshe.")
            else:
                try:
                    scraper.login_by_phone_number()
                    print("Login process tamam shod.")
                except Exception as e:
                    print(f"khata dar login: {e}")
            pause()

        elif choice == "3":
            if scraper is None:
                print("Aval bayad option 1 ro bezani ta Scraper sakhte beshe.")
            else:
                try:
                    scraper.load_auth_info()
                    print("Auth info load shod.")
                except Exception as e:
                    print(f"khata dar load auth info: {e}")
            pause()

        elif choice == "4":
            if scraper is None:
                print("Aval bayad option 1 ro bezani ta Scraper sakhte beshe.")
            else:
                try:
                    scraper.check_auth()
                    print("Check auth anjam shod.")
                except Exception as e:
                    print(f"khata dar check auth: {e}")
            pause()

        elif choice == "5":
            break

        else:
            print("entekhab namotabar!")
            pause()


def scraper_api_menu():
    api = ScraperApi()

    while True:
        print_header("ScraperApi Menu")
        print("1) get locations info json")
        print("2) get products url json")
        print("3) get products details json")
        print("4) get product phone number")
        print("5) category products to excel")
        print("6) bazgasht be menu asli")

        choice = input("\nentekhab kon: ").strip()

        if choice == "1":
            try:
                api.get_locations_info_json()
                print("locations info ذخیره شد.")
            except Exception as e:
                print(f"khata dar get_locations_info_json: {e}")
            pause()

        elif choice == "2":
            try:
                api.get_products_url_json()
                print("product list ha daryaft va ذخیره shod.")
            except Exception as e:
                print(f"khata dar get_products_url_json: {e}")
            pause()
            
        elif choice == "3":
            try:
                api.get_category_products_details()
                print("process gereftan شماره‌ها tamam shod.")
            except Exception as e:
                print(f"khata dar get_category_products_details: {e}")
            pause()

        elif choice == "4":
            try:
                api.get_product_phone_number()
                print("process gereftan شماره‌ها tamam shod.")
            except Exception as e:
                print(f"khata dar get_product_phone_number: {e}")
            pause()

        elif choice == "5":
            # try:
                api.category_products_to_excel()
            #     print("excel sakhte shod.")
            # except Exception as e:
            #     print(f"khata dar category_products_to_excel: {e}")
            # pause()

        elif choice == "6":
            break

        else:
            print("entekhab namotabar!")
            pause()


def main():
    while True:
        print_header("Buskool Terminal Panel")
        print("1) menu Scraper")
        print("2) menu ScraperApi")
        print("3) khorooj")

        choice = input("\nentekhab kon: ").strip()

        if choice == "1":
            scraper_menu()

        elif choice == "2":
            scraper_api_menu()

        elif choice == "3":
            print("khodafez :)")
            break

        else:
            print("entekhab namotabar!")
            pause()


if __name__ == "__main__":
    main()
