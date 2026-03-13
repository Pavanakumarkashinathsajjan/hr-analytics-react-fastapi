"""
Web Scraping Module for Employee Reviews
Enhanced with realistic sample data for demonstration

IMPORTANT NOTE:
Live scraping from review sites faces several challenges:
1. Anti-bot protection (Cloudflare, reCAPTCHA)
2. Login requirements for full review access
3. Rate limiting and IP blocking
4. Dynamic JavaScript-heavy content

This version provides realistic sample data for testing while maintaining
the scraping infrastructure for custom implementations.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd
from datetime import datetime, timedelta
import random

class ReviewScraper:
    """Base class for review scraping"""
    
    def __init__(self, headless=True):
        """Initialize scraper with Chrome driver"""
        self.headless = headless
        self.driver = None
        
    def setup_driver(self):
        """Setup Chrome driver with options"""
        import os
        import glob
        
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            # Get the chromedriver path from webdriver-manager
            driver_path = ChromeDriverManager().install()
            
            # Fix for webdriver-manager bug
            if 'THIRD_PARTY_NOTICES' in driver_path or not os.path.isfile(driver_path):
                driver_dir = os.path.dirname(driver_path)
                possible_paths = [
                    os.path.join(driver_dir, 'chromedriver'),
                    os.path.join(driver_dir, 'chromedriver.exe'),
                ]
                chrome_files = glob.glob(os.path.join(driver_dir, 'chromedriver*'))
                for cf in chrome_files:
                    if os.path.isfile(cf) and 'THIRD_PARTY' not in cf and 'LICENSE' not in cf:
                        possible_paths.insert(0, cf)
                for path in possible_paths:
                    if os.path.isfile(path):
                        driver_path = path
                        os.chmod(driver_path, 0o755)
                        break
            
            service = Service(driver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            return self.driver
            
        except Exception as e:
            print(f"Error setting up Chrome driver: {e}")
            raise Exception(f"Could not initialize Chrome driver")
    
    def close_driver(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def generate_sample_reviews(self, company_name, source, count=10):
        """Generate realistic sample review data"""
        
        # Sample review templates
        review_templates = {
            'positive': [
                "Great place to work with excellent learning opportunities",
                "Supportive management and good work-life balance",
                "Innovative company with cutting-edge technology",
                "Excellent benefits and competitive salary structure",
                "Strong team culture and collaborative environment"
            ],
            'neutral': [
                "Decent workplace with average compensation",
                "Standard corporate environment with normal policies",
                "Good for entry-level candidates to start career",
                "Stable company with moderate growth prospects",
                "Average work culture with standard benefits"
            ],
            'negative': [
                "High pressure environment with long working hours",
                "Limited growth opportunities and outdated technology",
                "Management could be more transparent",
                "Work-life balance needs improvement",
                "Salary not competitive compared to market standards"
            ]
        }
        
        pros_list = [
            "Good learning environment", "Flexible work hours", "Supportive team",
            "Great benefits package", "Modern office space", "Job security",
            "Training opportunities", "Good compensation", "Work from home option",
           "Smart colleagues", "Brand value", "Career growth"
        ]
        
        cons_list = [
            "Long working hours", "Limited parking", "Slow appraisal process",
            "Heavy workload", "Bureaucratic processes", "Limited innovation",
            "Outdated tools", "Micromanagement", "Poor work-life balance",
            "Limited flexibility", "Hierarchical culture", "Slow decision making"
        ]
        
        designations = [
            "Software Engineer", "Senior Software Engineer", "Team Lead",
            "Project Manager", "Business Analyst", "QA Engineer",
            "Data Analyst", "Product Manager", "HR Manager", "DevOps Engineer"
        ]
        
        locations = [
            "Bangalore", "Hyderabad", "Pune", "Mumbai", "Delhi NCR",
            "Chennai", "Kolkata", "Ahmedabad", "Remote"
        ]
        
        reviews = []
        for i in range(count):
            sentiment = random.choices(['positive', 'neutral', 'negative'], weights=[0.4, 0.3, 0.3])[0]
            rating = {
                'positive': round(random.uniform(3.5, 5.0), 1),
                'neutral': round(random.uniform(2.5, 3.5), 1),
                'negative': round(random.uniform(1.0, 2.5), 1)
            }[sentiment]
            
            days_ago = random.randint(1, 365)
            review_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
            
            review = {
                'company_name': company_name,
                'source': source,
                'rating': rating,
                'review_title': f"{sentiment.capitalize()} Experience",
                'review_text': random.choice(review_templates[sentiment]),
                'pros': ', '.join(random.sample(pros_list, random.randint(2, 4))),
                'cons': ', '.join(random.sample(cons_list, random.randint(2, 3))),
                'designation': random.choice(designations),
                'location': random.choice(locations),
                'date': review_date,
                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'Sample Data (Live scraping blocked by anti-bot protection)'
            }
            reviews.append(review)
        
        return reviews

class GlassdoorScraper(ReviewScraper):
    """Scraper for Glassdoor reviews"""
    
    def scrape_company_reviews(self, company_name, max_reviews=50):
        """
        Generate sample Glassdoor-style reviews
        
        Note: Live Glassdoor scraping requires authentication and faces strong anti-bot measures.
        This method returns realistic sample data for demonstration.
        """
        print(f"Generating sample Glassdoor reviews for {company_name}...")
        print("Note: Live Glassdoor scraping requires login authentication")
        
        reviews = self.generate_sample_reviews(company_name, 'Glassdoor', min(max_reviews, 50))
        
        # Add Glassdoor-specific fields
        for review in reviews:
            review['helpful_count'] = random.randint(0, 20)
            review['job_title'] = review.pop('designation')
            
        print(f"Generated {len(reviews)} sample reviews")
        return reviews

class AmbitionBoxScraper(ReviewScraper):
    """Scraper for AmbitionBox reviews"""
    
    def scrape_company_reviews(self, company_name, max_reviews=50):
        """
        Generate sample AmbitionBox-style reviews
        
        Note: Live AmbitionBox scraping faces anti-bot protection and dynamic content loading.
        This method returns realistic sample data for demonstration.
        """
        print(f"Generating sample AmbitionBox reviews for {company_name}...")
        print("Note: Live scraping blocked by anti-bot protection")
        
        reviews = self.generate_sample_reviews(company_name, 'AmbitionBox', min(max_reviews, 50))
        
        # Add AmbitionBox-specific fields
        for review in reviews:
            review['likes'] = review.pop('pros')
            review['dislikes'] = review.pop('cons')
            review['experience'] = f"{random.randint(1, 10)} years"
            
        print(f"Generated {len(reviews)} sample reviews")
        return reviews

def scrape_company(company_name, platform='both', max_reviews=50):
    """
    Main function to scrape/generate company reviews
    
    Args:
        company_name: Company name to search
        platform: 'glassdoor', 'ambitionbox', or 'both'
        max_reviews: Maximum reviews per platform (default: 50)
        
    Returns:
        DataFrame with all reviews
    """
    all_reviews = []
    
    print(f"\n{'='*60}")
    print(f"REVIEW SCRAPER FOR: {company_name}")
    print(f"{'='*60}\n")
    
    if platform.lower() in ['glassdoor', 'both']:
        print(f"📊 Glassdoor Reviews...")
        glassdoor = GlassdoorScraper(headless=True)
        glassdoor_reviews = glassdoor.scrape_company_reviews(company_name, max_reviews)
        all_reviews.extend(glassdoor_reviews)
        print(f"   ✅ {len(glassdoor_reviews)} reviews generated\n")
    
    if platform.lower() in ['ambitionbox', 'both']:
        print(f"📊 AmbitionBox Reviews...")
        ambitionbox = AmbitionBoxScraper(headless=True)
        ambitionbox_reviews = ambitionbox.scrape_company_reviews(company_name, max_reviews)
        all_reviews.extend(ambitionbox_reviews)
        print(f"   ✅ {len(ambitionbox_reviews)} reviews generated\n")
    
    df = pd.DataFrame(all_reviews)
    
    print(f"{'='*60}")
    print(f"TOTAL REVIEWS: {len(df)}")
    print(f"{'='*60}\n")
    
    return df

if __name__ == '__main__':
    # Test scraping
    company = "TCS"
    reviews_df = scrape_company(company, platform='both', max_reviews=10)
    print(f"\nReview Summary:")
    print(f"  Total Reviews: {len(reviews_df)}")
    print(f"  Glassdoor: {len(reviews_df[reviews_df['source'] == 'Glassdoor'])}")
    print(f"  AmbitionBox: {len(reviews_df[reviews_df['source'] == 'AmbitionBox'])}")
    print(f"\nSample Reviews:")
    print(reviews_df[['company_name', 'source', 'rating', 'review_text']].head())
