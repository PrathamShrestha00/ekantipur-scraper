from playwright.sync_api import sync_playwright
import json
import re
from urllib.parse import urljoin
import sys


def main():

    # Initialize output structure
    data = {
        "entertainment_news": [],
        "cartoon_of_the_day": {"title": "", "image_url": "", "author": ""}
    }

    with sync_playwright() as p:

        # Launch browser in non-headless mode 
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # TASK 1: Entertainment News
        
        # Navigate to the entertainment section
        page.goto("https://ekantipur.com/entertainment", wait_until="domcontentloaded")
        page.wait_for_load_state("domcontentloaded")

        # Get all articles in the entertainment section
        articles = page.locator("article.normal")

        # Get the main category
        main_category_el = page.locator(".catName").first
        main_category = main_category_el.inner_text().strip() if main_category_el.count() > 0 else None

        # Iterate through the articles
        for article in articles.all()[:5]:
            item = {}

            # Get the article title
            title_el = article.locator("h2").first
            item["title"] = title_el.inner_text().strip() if title_el.count() else None

            # Extract article image 
            img = article.locator("img").first
            if img.count() > 0:
                # Scroll image into view to trigger lazy loading
                img.scroll_into_view_if_needed()
                page.wait_for_timeout(200)  # Wait for lazy loading to complete
                
                # Try data-src first (for lazy-loaded images), then fall back to src
                src = img.get_attribute("data-src")
                if not src:
                    src = img.get_attribute("src")
                
                item["image_url"] = urljoin("https://ekantipur.com/", src) if src else None
            else:
                item["image_url"] = None

            # Category is in a div.catName that comes before the article
            # Try to find the preceding sibling div with catName class
            
            item["category"] = main_category if main_category else None

            author = article.locator(".author").first
            item["author"] = author.inner_text().strip() if author.count() else None

            data["entertainment_news"].append(item)


        page.goto("https://ekantipur.com", wait_until="domcontentloaded")
        page.wait_for_load_state("domcontentloaded")

        cartoon_section = page.locator(".cartoon-section")

        if cartoon_section.count():
            # Get the full caption text which contains both title and author
            caption_el = cartoon_section.locator(".cartoon-caption").first
            if caption_el.count() > 0:
                full_caption = caption_el.inner_text().strip()
                
                # Try to separate title and author from the caption
                # Common patterns: "Title - Author", "Title by Author", "Title | Author", etc.
                
                # Try different separators to split title and author
                author = None
                title = full_caption
                
                # Pattern 1: "Title - Author" or "Title – Author" (en dash or em dash)
                match = re.search(r'^(.+?)\s*[-–—]\s*(.+)$', full_caption)
                if match:
                    title = match.group(1).strip()
                    author = match.group(2).strip()
                else:
                    # Pattern 2: "Title by Author"
                    match = re.search(r'^(.+?)\s+by\s+(.+)$', full_caption, re.IGNORECASE)
                    if match:
                        title = match.group(1).strip()
                        author = match.group(2).strip()
                    else:
                        # Pattern 3: "Title | Author"
                        match = re.search(r'^(.+?)\s*\|\s*(.+)$', full_caption)
                        if match:
                            title = match.group(1).strip()
                            author = match.group(2).strip()
                        else:
                            # Pattern 4: "Title : Author" or "Title: Author"
                            match = re.search(r'^(.+?)\s*:\s*(.+)$', full_caption)
                            if match:
                                title = match.group(1).strip()
                                author = match.group(2).strip()
                
                data["cartoon_of_the_day"]["title"] = title if title else ""
                data["cartoon_of_the_day"]["author"] = author if author else ""

            img = cartoon_section.locator("img").first
            if img.count() > 0:
                # Scroll image into view to trigger lazy loading
                img.scroll_into_view_if_needed()
                page.wait_for_timeout(200)  # Wait for lazy loading to complete
                
                # Try data-src first (for lazy-loaded images), then fall back to src
                src = img.get_attribute("data-src")
                if not src:
                    src = img.get_attribute("src")
                
                data["cartoon_of_the_day"]["image_url"] = urljoin("https://ekantipur.com/", src) if src else None
            else:
                data["cartoon_of_the_day"]["image_url"] = None
        

            
        browser.close()
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("Done. Check output.json")

if __name__ == "__main__":
    main()
