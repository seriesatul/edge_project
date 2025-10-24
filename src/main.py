# src/main.py

import yaml
import requests
from bs4 import BeautifulSoup
import time
import sys
import os

# Add the src directory to the Python path so we can import our modules reliably
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our custom modules
from scrapers.generic_scraper import scrape_website
from analysis.summarizer import summarize_text_with_gemini, generate_executive_summary
from reporting.emailer import generate_html_report, send_email
from database import init_db, add_url_to_db, url_is_processed

def scrape_article_content(url, selector):
    """
    A flexible function to scrape the main text content from an article URL.
    It uses the specific 'selector' defined in competitors.yaml for each site.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Try to find the content using the specific selector from config
        article_body = soup.find(selector['tag'], class_=selector['class'])
        
        # Fallback strategies if the specific selector fails
        if not article_body:
            article_body = soup.find('article')
        if not article_body:
            article_body = soup.find('main')

        if not article_body:
            return None

        # Remove javascript and CSS from the text
        for script_or_style in article_body(["script", "style"]):
            script_or_style.decompose()

        # Get text and clean it up
        text = article_body.get_text(separator=' ', strip=True)
        # Basic cleanup to remove excessive newlines or spaces
        clean_text = ' '.join(text.split())
        return clean_text

    except Exception as e:
        print(f"  -> Error scraping content from {url}: {e}")
        return None

def run_pipeline():
    """The main orchestration function."""
    # 1. Initialize the database
    init_db()
    print("Database initialized.")
    print("Starting Competitive Intelligence Pipeline...")

    # 2. Load the configuration
    try:
        with open('config/competitors.yaml', 'r') as f:
            competitors = yaml.safe_load(f)
    except FileNotFoundError:
        print("Error: config/competitors.yaml not found!")
        return

    all_competitor_data = {}
    all_posts_for_summary = []
    new_articles_found = False

    # 3. Loop through each competitor in the YAML file
    for competitor in competitors:
        comp_name = competitor['name']
        print(f"\n--- Processing: {comp_name} ---")

        # Scrape the list of latest articles
        posts = scrape_website(
            url=competitor['url'],
            **competitor['scraper_config']
        )

        if not posts:
            print(f"  No posts found for {comp_name}.")
            all_competitor_data[comp_name] = {'posts': []}
            continue

        processed_posts = []
        # Process the latest 5 posts (we can increase this number now that we have a DB)
        for post in posts[:5]:
            # KEY FEATURE: Check the database to see if we've already sent this one
            if url_is_processed(post['link']):
                print(f"  [SKIP] Already processed: {post['title'][:30]}...")
                continue

            print(f"  [NEW] Processing: {post['title'][:50]}...")
            
            # Scrape the full content of the new article
            content = scrape_article_content(post['link'], competitor['article_selector'])

            if content and len(content) > 500: # Ensure we have enough substantial text
                print("    -> Generating AI summary...")
                summary = summarize_text_with_gemini(content, competitor['summary_style'])
                
                if "Error" not in summary:
                    post['summary'] = summary
                    processed_posts.append(post)
                    all_posts_for_summary.append(post)
                    # Mark as processed in the DB immediately after successful summary
                    add_url_to_db(post['link'])
                    new_articles_found = True
                else:
                     print(f"    -> AI Summary Failed: {summary}")
            else:
                print("    -> Skipped: Not enough readable content found.")
            
            # Be polite to the servers
            time.sleep(2)

        all_competitor_data[comp_name] = {'posts': processed_posts}

    # 4. Final Reporting
    if not new_articles_found:
        print("\nPipeline complete. No new articles to report today.")
        return

    print("\n--- Generating Executive Summary ---")
    executive_summary = generate_executive_summary(all_posts_for_summary)

    print("--- Sending Email Report ---")
    html_report = generate_html_report(all_competitor_data, executive_summary)
    send_email(html_report)
    print("Pipeline finished successfully!")

if __name__ == "__main__":
    run_pipeline()