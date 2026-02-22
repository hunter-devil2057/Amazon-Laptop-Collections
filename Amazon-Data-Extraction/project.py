from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import time

options = webdriver.ChromeOptions()
options.add_argument("--incognito")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options = options)
query = "laptop"
file = 0

for i in range(1, 21):
    print(f"Page No.:{i}")
    driver.get(f"https://www.amazon.in/s?k={query}&page={i}")
            
    elems = driver.find_elements(By.CLASS_NAME, 'puis-card-container')
    # print(elem.text)
    # print(elem.get_attribute('outerHTML'))
    print(f"{len(elems)} elements found.")
    for elem in elems: 
        d = elem.get_attribute('outerHTML')
        with open(f'data/{query}_{file}.html', 'w', encoding='utf-8') as f:
            f.write(d)
            file += 1
        print("=="*30)

    time.sleep(5)
driver.close()
