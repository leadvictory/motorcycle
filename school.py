from seleniumbase import SB
import csv
import string

URL = "https://www.cbr.nl/nl/rijschoolzoeker"

def save_data_rids():
    with SB(uc=True, headless=False) as sb:
        sb.maximize_window()

        with open("data_rids.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["input_letter", "suggestion_index", "vehicle_index", "data-rid"])

            for letter in string.ascii_lowercase:
                print(f"\n===== Processing input: {letter.upper()} =====")
                sb.open(URL)
                sb.wait_for_element('input.react-autosuggest__input', timeout=15)
                sb.type('input.react-autosuggest__input', letter)
                sb.sleep(1)
                sb.wait_for_element("ul.react-autosuggest__suggestions-list li", timeout=15)
                suggestions = sb.find_elements("ul.react-autosuggest__suggestions-list li")
                print(f"Letter '{letter}' => {len(suggestions)} suggestions found.")

                for s in range(len(suggestions)):
                    sb.wait_for_element('input.react-autosuggest__input', timeout=15)
                    sb.type('input.react-autosuggest__input', letter)
                    sb.wait_for_element("ul.react-autosuggest__suggestions-list li", timeout=15)
                    suggestions = sb.find_elements("ul.react-autosuggest__suggestions-list li")
                    sb.execute_script("arguments[0].click();", suggestions[s])

                    sb.wait_for_element("ul.vehicles li.vehicle__wrapper a.vehicle", timeout=15)
                    vehicles = sb.find_elements("ul.vehicles li.vehicle__wrapper a.vehicle")
                    print(f"[{letter.upper()}][S{s+1}] => {len(vehicles)} vehicles found.")

                    for v in range(len(vehicles)):
                        if v > 0:
                            sb.wait_for_element('input.react-autosuggest__input', timeout=15)
                            sb.type('input.react-autosuggest__input', letter)
                            sb.wait_for_element("ul.react-autosuggest__suggestions-list li", timeout=15)
                            suggestions = sb.find_elements("ul.react-autosuggest__suggestions-list li")
                            sb.execute_script("arguments[0].click();", suggestions[s])
                            sb.wait_for_element("ul.vehicles li.vehicle__wrapper a.vehicle", timeout=15)

                        vehicles = sb.find_elements("ul.vehicles li.vehicle__wrapper a.vehicle")
                        sb.execute_script("arguments[0].click();", vehicles[v])

                        sb.wait_for_element("ul.sorting li.sorting__option a.sorting__link", timeout=15)
                        first_sort = sb.find_element("ul.sorting li.sorting__option:nth-child(1) a.sorting__link")
                        sb.execute_script("arguments[0].click();", first_sort)

                        try:
                            sb.wait_for_element('div.overview div[data-rid]', timeout=5)
                            data_rids = sb.find_elements("div.overview div[data-rid]")
                        except Exception:
                            data_rids = []

                        if not data_rids:
                            writer.writerow([letter, s, v, "NO_DATA"])
                            print(f"[{letter.upper()} S{s+1} V{v+1}] No data.")
                        else:
                            for el in data_rids:
                                data_rid = el.get_attribute("data-rid")
                                writer.writerow([letter, s, v, data_rid])
                            print(f"[{letter.upper()} S{s+1} V{v+1}] {len(data_rids)} entries saved.")

                        try:
                            reset_button = sb.find_element("button#resetbutton")
                            sb.execute_script("arguments[0].click();", reset_button)
                        except Exception:
                            print(f"[{letter.upper()} S{s+1} V{v+1}] Reset button not found.")

save_data_rids()
