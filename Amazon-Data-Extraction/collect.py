from bs4 import BeautifulSoup
import os
import pandas as pd
import re

data_folder = "data"
all_products = []

def clean_price(price):
    """
    Cleans price string and converts to float.
    Handles:
    ₹69,990
    ₹135,620.06
    69990
    """
    if not price or price == "N/A":
        return None

    try:
        number = re.sub(r"[^\d.]", "", price)
        return float(number)
    except:
        return None


# ===============================
# PROCESS ALL FILES
# ===============================

for file in os.listdir(data_folder):

    if not file.endswith(".html"):
        continue

    file_path = os.path.join(data_folder, file)

    print(f"Processing: {file}")

    with open(file_path, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    products = soup.find_all("div", {"data-cy": "asin-faceout-container"})

    for product in products:

        # ---------------- TITLE ----------------
        title_tag = product.find("h2")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # ---------------- PRODUCT LINK ----------------
        link_tag = product.find("a", class_="a-link-normal", href=True)
        link = "https://www.amazon.in" + link_tag["href"] if link_tag else "N/A"

        # ---------------- DISCOUNTED PRICE ----------------
        discounted_price = "N/A"
        price_block = product.find("span", class_="a-price")
        if price_block:
            disc = price_block.find("span", class_="a-offscreen")
            if disc:
                discounted_price = disc.get_text(strip=True)

        # ---------------- MRP (STRIKE PRICE) ----------------
        real_price = "N/A"
        strike_price = product.find("span", class_="a-text-price")
        if strike_price:
            real = strike_price.find("span", class_="a-offscreen")
            if real:
                real_price = real.get_text(strip=True)

        # ---------------- DISCOUNT % ----------------
        discount = "N/A"
        for span in product.find_all("span"):
            text = span.get_text(strip=True)
            if "% off" in text:
                discount = text.strip("()")
                break

        # ---------------- RATING ----------------
        rating = "N/A"
        rating_tag = product.find("span", class_="a-icon-alt")
        if rating_tag:
            rating = rating_tag.get_text(strip=True)

        # ---------------- REVIEW COUNT ----------------
        reviews = "N/A"
        review_tag = product.find("span", class_="a-size-base")
        if review_tag:
            reviews = review_tag.get_text(strip=True)

        # ---------------- CLEAN PRICES ----------------
        discounted_price_clean = clean_price(discounted_price)
        real_price_clean = clean_price(real_price)

        # ---------------- CALCULATED DISCOUNT (OPTIONAL) ----------------
        calculated_discount = None
        if discounted_price_clean and real_price_clean:
            try:
                calculated_discount = round(
                    ((real_price_clean - discounted_price_clean) / real_price_clean) * 100, 2
                )
            except:
                calculated_discount = None

        # ---------------- STORE DATA ----------------
        all_products.append({
            "Source File": file,
            "Title": title,
            "Discounted Price": discounted_price_clean,
            "MRP": real_price_clean,
            "HTML Discount %": discount,
            "Calculated Discount %": calculated_discount,
            "Rating": rating,
            "Reviews": reviews,
            "Link": link
        })


# ===============================
# CREATE DATAFRAME
# ===============================

df = pd.DataFrame(all_products)

# Remove duplicate products (optional but recommended)
df.drop_duplicates(subset=["Link"], inplace=True)

# Save final CSV
df.to_csv("amazon_all_products.csv", index=False, encoding="utf-8-sig")

print("\nAll files processed successfully.")
print("Total products scraped:", len(df))
print("Output saved as: amazon_all_products.csv")