# src/scrapers/generic_scraper.py

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import pprint # This is a built-in library to "pretty-print" results, making them easier to read

def scrape_website(url, container_tag, container_class, title_tag, link_tag):
    """
    A generic function to scrape titles and links from a website's main content area.
    This version correctly finds links inside titles and handles relative URLs.
    """
    print(f"Attempting to scrape: {url}")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        print("Successfully fetched the page.")

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # If a class is specified, use it. Otherwise, search just by tag.
        if container_class:
            post_containers = soup.find_all(container_tag, class_=container_class)
        else:
            post_containers = soup.find_all(container_tag)
        
        print(f"Found {len(post_containers)} potential post containers.")
        posts = []
        for container in post_containers:
            title_element = container.find(title_tag)

            # CORRECTED LOGIC: Search for the link INSIDE the title element
            if title_element:
                link_element = title_element.find(link_tag)
            else:
                link_element = None

            if title_element and link_element and link_element.get('href'):
                title = title_element.get_text(strip=True)
                
                # ROBUST URL HANDLING: Join relative URLs with the base URL
                raw_link = link_element['href']
                full_link = urljoin(url, raw_link)

                posts.append({
                    'title': title,
                    'link': full_link
                })
        return posts

    except requests.RequestException as e:
        print(f"Error: Could not retrieve the webpage. {e}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []


# This special block allows us to test this file directly
if __name__ == "__main__":
    # --- These are the variables from our Step 1 investigation ---
    TARGET_URL = "https://techcrunch.com/category/artificial-intelligence/"
    CONTAINER_TAG = "div"
    CONTAINER_CLASS = "loop-card__content"
    TITLE_TAG = "h3"
    LINK_TAG = "a"
    # -----------------------------------------------------------

    scraped_data = scrape_website(
        url=TARGET_URL,
        container_tag=CONTAINER_TAG,
        container_class=CONTAINER_CLASS,
        title_tag=TITLE_TAG,
        link_tag=LINK_TAG
    )

    if scraped_data:
        print("\n--- SCRAPING SUCCESSFUL! ---")
        pprint.pprint(scraped_data)
    else:
        print("\n--- SCRAPING FAILED. ---")