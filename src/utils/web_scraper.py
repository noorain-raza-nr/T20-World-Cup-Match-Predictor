"""
Web Scraper Module

This module provides functionality to scrape cricket-related information from various websites.
It uses trafilatura to extract clean text content from web pages.
"""

import trafilatura
import logging

# Configure logger
logger = logging.getLogger(__name__)

def get_website_text_content(url: str) -> str:
    """
    This function takes a url and returns the main text content of the website.
    The text content is extracted using trafilatura and easier to understand.
    
    Args:
        url: The URL of the website to scrape
        
    Returns:
        Extracted text content from the website
        
    Example:
        >>> text = get_website_text_content("https://www.espncricinfo.com/series/icc-men-s-t20-world-cup-2022-23-1320969")
        >>> print(text[:100])  # Print first 100 chars
    """
    try:
        # Send a request to the website
        downloaded = trafilatura.fetch_url(url)
        if downloaded is None:
            logger.error(f"Failed to download content from {url}")
            return "Failed to download content from the website."
            
        # Extract the main content
        text = trafilatura.extract(downloaded)
        if text is None:
            logger.error(f"Failed to extract content from {url}")
            return "Failed to extract content from the website."
            
        return text
    except Exception as e:
        logger.error(f"Error scraping {url}: {str(e)}")
        return f"Error: {str(e)}"

def get_cricket_news(source: str = "espncricinfo") -> str:
    """
    Fetches the latest cricket news from popular cricket websites.
    
    Args:
        source: The source website (espncricinfo, cricbuzz, etc.)
        
    Returns:
        Latest cricket news as text
    """
    news_sources = {
        "espncricinfo": "https://www.espncricinfo.com/",
        "cricbuzz": "https://www.cricbuzz.com/",
        "icc": "https://www.icc-cricket.com/news",
    }
    
    if source.lower() not in news_sources:
        logger.warning(f"Unknown source: {source}. Using espncricinfo as default.")
        source = "espncricinfo"
        
    url = news_sources[source.lower()]
    return get_website_text_content(url)

def get_t20_tournament_info(tournament_id: str = None) -> str:
    """
    Fetches information about a specific T20 tournament.
    
    Args:
        tournament_id: The ESPN Cricinfo tournament ID
                      (e.g., "1320969" for Men's T20 World Cup 2022-23)
                      
    Returns:
        Tournament information as text
    """
    if tournament_id:
        url = f"https://www.espncricinfo.com/series/_/id/{tournament_id}"
    else:
        # Default to latest T20 World Cup
        url = "https://www.espncricinfo.com/series/icc-men-s-t20-world-cup-2022-23-1320969"
        
    return get_website_text_content(url)

def get_player_profile(player_id: str) -> str:
    """
    Fetches a player's profile from ESPN Cricinfo.
    
    Args:
        player_id: The ESPN Cricinfo player ID (e.g., "253802" for Virat Kohli)
        
    Returns:
        Player profile information as text
    """
    url = f"https://www.espncricinfo.com/player/profile/_/id/{player_id}"
    return get_website_text_content(url)

if __name__ == "__main__":
    # Example usage
    sample_url = "https://www.espncricinfo.com/series/icc-men-s-t20-world-cup-2022-23-1320969"
    content = get_website_text_content(sample_url)
    print(f"Sample content (first 500 chars):\n{content[:500]}...")