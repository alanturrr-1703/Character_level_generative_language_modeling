import requests
from bs4 import BeautifulSoup
import time
from typing import List, Set
import os

def fetch_one_piece_characters() -> Set[str]:
    """
    Fetches character names from the One Piece Wiki.
    """
    characters = set()
    
    # URL to the One Piece characters category
    base_url = "https://onepiece.fandom.com"
    characters_url = f"{base_url}/wiki/Category:Characters"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        print("Fetching One Piece characters from wiki...")
        response = requests.get(characters_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Get character links from the category page
        category_links = soup.find_all('a', class_='category-page__member-link')
        
        if not category_links:
            # Fallback: try alternative parsing method
            links = soup.find_all('a')
            category_links = [link for link in links if link.get('href', '').startswith('/wiki/') 
                            and 'Category' not in link.get('href', '')]
        
        for link in category_links:
            name = link.get_text(strip=True)
            if name and len(name) > 1:  # Filter out single characters and empty strings
                characters.add(name)
        
        print(f"Found {len(characters)} characters on first pass")
        
        # Try to fetch from alternative sources
        characters.update(fetch_from_alternative_source())
        
        return characters
        
    except Exception as e:
        print(f"Error fetching from wiki: {e}")
        print("Falling back to alternative method...")
        return fetch_from_alternative_source()


def fetch_from_alternative_source() -> Set[str]:
    """
    Fetches from alternative sources like character list pages.
    """
    characters = set()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    # List of relevant One Piece Wiki pages with character information
    urls_to_scrape = [
        "https://onepiece.fandom.com/wiki/Straw_Hat_Pirates",
        "https://onepiece.fandom.com/wiki/Antagonist",
        "https://onepiece.fandom.com/wiki/Marine",
    ]
    
    for url in urls_to_scrape:
        try:
            print(f"Fetching from: {url}")
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract text and look for name patterns
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    for cell in cells:
                        text = cell.get_text(strip=True)
                        if text and len(text) > 2 and not text.isdigit():
                            # Clean up the text
                            name = text.split('[')[0].strip()  # Remove wiki references
                            if name and len(name) > 2:
                                characters.add(name)
            
            time.sleep(0.5)  # Be respectful to the server
            
        except Exception as e:
            print(f"Error fetching {url}: {e}")
    
    return characters


def fetch_using_api() -> Set[str]:
    """
    Attempts to fetch character data using available APIs.
    """
    characters = set()
    
    try:
        # Try Jikan API (MyAnimeList API) to fetch One Piece characters
        anime_id = 21  # One Piece anime ID on MyAnimeList
        url = f"https://api.jikan.moe/rest/v4/anime/{anime_id}/characters"
        
        print("Fetching from Jikan API...")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'data' in data:
            for character_entry in data['data']:
                if 'character' in character_entry:
                    char_info = character_entry['character']
                    if 'name' in char_info:
                        characters.add(char_info['name'])
        
        print(f"Found {len(characters)} characters from API")
        
    except Exception as e:
        print(f"Could not fetch from API: {e}")
    
    return characters


def save_characters(characters: Set[str], filename: str = "one_piece_names.txt"):
    """
    Saves the fetched characters to a file, one per line.
    """
    sorted_characters = sorted(list(characters))
    
    with open(filename, 'w', encoding='utf-8') as f:
        for character in sorted_characters:
            f.write(character + '\n')
    
    print(f"\nSaved {len(sorted_characters)} unique characters to '{filename}'")
    print(f"First 10 characters: {sorted_characters[:10]}")


def get_comprehensive_character_list() -> Set[str]:
    """
    Returns a comprehensive list of One Piece characters.
    """
    characters = {
        # Main Characters (Straw Hat Pirates)
        "Monkey D. Luffy", "Roronoa Zoro", "Nami", "Usopp", "Sanji",
        "Tony Tony Chopper", "Nico Robin", "Franky", "Brook",
        
        # East Blue Arc
        "Shanks", "Buggy", "Nojiko", "Arlong", "Kuro", "Klahadore",
        "Ensign Fullbody", "Captain Morgan", "Coby", "Helmeppo",
        
        # Shichibukai (Seven Warlords)
        "Count Dracule Mihawk", "Bartholomew Kuma", "Donquixote Doflamingo",
        "Boa Hancock", "Gekko Moriah", "Crocodile", "Jimbei",
        
        # Yonko (Four Emperors)
        "Gol D. Roger", "Edward Newgate", "Kaido", "Charlotte Linlin",
        "Marshall D. Teach",
        
        # Marine
        "Garp", "Sengoku", "Kizaru", "Akainu", "Aokiji", "Smoker",
        "Tashigi", "Loguetown", "Hina",
        
        # Grand Line Villains
        "Sir Crocodile", "Mr. 1", "Mr. 2", "Mr. 3", "Vivi",
        "Nefertari Cobra", "Enel", "Boa Sandersonia", "Boa Marigold",
        
        # Thriller Bark Arc
        "Pekin Duck", "Warlord Gecko Moriah", "Absalom", "Perona",
        "Oars", "Lola", "Kumacy",
        
        # Sabaody Archipelago Arc
        "Silvers Rayleigh", "Duval", "Camie", "Pappag", "Hatchan",
        "Disco", "Duvalier", "Sentomaru", "Kizaru",
        
        # War of the Best (Marineford)
        "Ace", "Blackbeard", "Marco", "Vista", "Jozu", "Doflamingo",
        "Boa Hancock", "Mihawk", "Moria",
        
        # Fishman Island Arc
        "Jimbei", "Vander Decken IX", "Hody Jones", "Shirahoshi",
        "Neptune", "Otohime", "Mini-Mew",
        
        # Punk Hazard Arc
        "Caesar Clown", "Smog", "Mocha", "Doflamingo", "Monet",
        "Smiley",
        
        # Dressrosa Arc
        "Donquixote Doflamingo", "Trebol", "Diamante", "Pica",
        "Corazon", "Law", "Scarlett", "Kyros", "Viola", "Rebecca",
        "Cavendish", "Sai", "Ideo", "Leo", "Manshelly", "Flapper",
        
        # Whole Cake Island Arc
        "Charlotte Linlin", "Charlotte Katakuri", "Charlotte Perospero",
        "Charlotte Smoothie", "Charlotte Cracker", "Charlotte Amande",
        "Charlotte Brûlée", "Charlotte Pudding", "Charlotte Flampe",
        "Big Mom", "Capone Bege", "Germa 66",
        
        # Wano Country Arc
        "Kaido", "Orochi", "Yamato", "Momo", "Kinemon", "Raizo",
        "Inuarashi", "Nekomamushi", "Ashura Doji", "Denjiro",
        "Kin'emon", "Momonosuke", "Tama", "Otama",
        
        # Other Important Characters
        "Portgas D. Ace", "Sabo", "Koala", "Dragon", "Ivankov",
        "Kuma", "Boa", "Hancock", "Trafalgar Law", "Eustass Kid",
        "Capone Bege", "X Drake", "Jewelry Bonney", "Scratchmen Apoo",
        "Urouge", "Hawkins", "Killer", "Kidd",
        
        # CP9 & Government
        "Rob Lucci", "Kaku", "Jabra", "Kumadori", "Fukuro",
        "Spandam", "Spandine", "Paulie", "Kuma",
        
        # Filler/Important NPCs
        "Gaimon", "Kip", "Gin", "Don Kreig", "Jango",
        "Alvida", "Nico Olvia", "Kureha", "Dalton",
        "Wapol", "Igram", "Mousse", "Chess", "Kaya",
        "Merry Gold", "Gentlemen", "Krieg",
        
        # Recent Arc Characters & Allies
        "Tsuru", "Smoker", "Tashigi", "X Drake",
        "Aramaki", "Greenbull", "Fujitora", "Akainu", "Kizaru", "Aokiji",
        "Apoo", "Hawkins", "Drake", "Jimbei", "Jinbe"
    }
    return characters


def main():
    """
    Main function to orchestrate the fetching process.
    """
    print("Starting One Piece Name Fetcher...\n")
    
    all_characters = set()
    
    # Try API first
    print("=" * 50)
    print("Method 1: Using Jikan API (MyAnimeList)")
    print("=" * 50)
    api_characters = fetch_using_api()
    all_characters.update(api_characters)
    print(f"Retrieved {len(api_characters)} characters from API\n")
    
    # Try wiki scraping
    print("=" * 50)
    print("Method 2: Scraping One Piece Wiki")
    print("=" * 50)
    wiki_characters = fetch_from_alternative_source()
    all_characters.update(wiki_characters)
    print(f"Retrieved {len(wiki_characters)} characters from wiki\n")
    
    # Use comprehensive offline list as fallback/supplement
    print("=" * 50)
    print("Method 3: Using Comprehensive Offline Character List")
    print("=" * 50)
    offline_characters = get_comprehensive_character_list()
    all_characters.update(offline_characters)
    print(f"Added {len(offline_characters)} characters from offline list\n")
    
    # Save all collected characters
    print("=" * 50)
    print(f"Total unique characters collected: {len(all_characters)}")
    print("=" * 50)
    save_characters(all_characters)


if __name__ == "__main__":
    main()
