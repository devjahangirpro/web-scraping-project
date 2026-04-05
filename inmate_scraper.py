import time
import csv
import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

driver = uc.Chrome()
driver.maximize_window()
wait = WebDriverWait(driver, 15)
driver.get("https://ssc.sedgwickcounty.org/InmateSearch")

firstname = wait.until(EC.presence_of_element_located(
    (By.ID, "mainContentPlaceHolder_firstNameTextBox_TextBox")
))
firstname.send_keys("%")

print("Solve CAPTCHA manually…")

# Human-like scroll
driver.execute_script("window.scrollBy(0, 400)")
time.sleep(1.5)

# driver.execute_script(
#     "__doPostBack('ctl00$mainContentPlaceHolder$SubmitButton','')"
# )




selectors = [
    "#mainContentPlaceHolder_resultsGrid",
    "table[id*='results']",
    "table[id*='Results']",
    "table[id*='Grid']",
    "table[id*='grid']",
    "table.table"
]

table = None
for sel in selectors:
    try:
        table = WebDriverWait(driver, 3).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, sel))
        )
        print("Found table using selector:", sel)
        break
    except TimeoutException:
        continue

if not table:
    print("\n❌ TABLE NOT FOUND — DUMPING PAGE SOURCE FOR DEBUG ↓↓↓\n")
    print(driver.page_source[:5000])
    driver.quit()
    raise Exception("RESULT TABLE DID NOT LOAD")

# ---- Extract all detail page links ----
rows = table.find_elements(By.TAG_NAME, "tr")
detail_links = []
for row in rows:
    try:
        link = row.find_element(By.TAG_NAME, "a").get_attribute("href")
        detail_links.append(link)
    except:
        pass

print("Detail links found:", len(detail_links))

# ---- Setup CSV folder ----
folder = r"C:\Users\HP\Desktop\inmate_scraper"
os.makedirs(folder, exist_ok=True)
save_path = os.path.join(folder, "inmates.csv")

# ---- Fixed column order ----
header_order = [
    "SO #:", "Last Name:", "First Name:", "Middle Name:", "Suffix:",
    "Race:", "Sex:", "Age:", "Height:", "Weight:", "Currently in Jail:",
    "Facility:", "Booking Date and Time:"
]

# ---- SCRAPE EACH DETAIL PAGE ----
first_scrape = True

for link in detail_links:
    driver.get(link)
    time.sleep(1)

    print("Scraping:", link)

    details_rows = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "table.table tr"))
    )

    record = {}
    for tr in details_rows:
        try:
            key = tr.find_element(By.TAG_NAME, "th").text.strip()
            val = tr.find_element(By.TAG_NAME, "td").text.strip()
            if key:
                record[key] = val
        except:
            pass

    # ---- SAVE TO CSV ----
    if first_scrape:
        # Create CSV with header_order
        try:
            with open(save_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=header_order)
                writer.writeheader()
                writer.writerow(record)
            print(f"✅ CSV created with first record at: {save_path}")
        except Exception as e:
            print("❌ Failed to create CSV:", e)
        first_scrape = False
    else:
        # Append new record
        try:
            with open(save_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=header_order)
                writer.writerow(record)
            print(f"✅ Appended record to CSV: {save_path}")
        except Exception as e:
            print("❌ Failed to append record:", e)

driver.quit()
print("\n🎉 Scraping completed!")
#%%