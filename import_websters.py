#!/usr/bin/env python3
"""
Import Webster's English Dictionary from GitHub
and convert to VocabularyMaster CSV format.

Usage:
    pip install requests pandas
    python import_websters.py

Output: websters_vocabulary.csv - ready to import via Admin Panel > Import tab
"""

import requests
import csv
import json
import re
from pathlib import Path
from io import StringIO


def download_websters_dictionary():
    """Download Webster's Dictionary from GitHub."""
    # Raw GitHub URL for the dictionary JSON
    url = "https://raw.githubusercontent.com/matthewreagan/WebstersEnglishDictionary/master/dictionary.json"

    print("Downloading Webster's English Dictionary from GitHub...")
    print(f"URL: {url}")

    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        data = response.json()
        print(f"Downloaded {len(data)} entries")
        return data
    except requests.RequestException as e:
        print(f"Error downloading: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return None


def parse_websters_entries(data):
    """Parse Webster's dictionary entries."""
    entries = []

    # The data is a dict with word -> definition
    for word, definition in data.items():
        try:
            word = word.strip().lower()
            definition = definition.strip()

            if not word or not definition or len(word) < 2:
                continue

            # Clean up definition
            definition = clean_definition(definition)

            # No POS in this format
            pos = ''

            entries.append({
                'word': word,
                'definition': definition,
                'pos': pos
            })
        except Exception as e:
            print(f"Error parsing entry {word}: {e}")
            continue

    return entries


def clean_definition(definition):
    """Clean up definition text."""
    # Remove extra whitespace
    definition = re.sub(r'\s+', ' ', definition)

    # Remove leading numbers/bullets
    definition = re.sub(r'^\d+\.\s*', '', definition)

    # Remove reference markers like [1], [2], etc.
    definition = re.sub(r'\[\d+\]', '', definition)

    # Remove "See also" references
    definition = re.sub(r'See also:.*$', '', definition, flags=re.IGNORECASE)

    # Remove "Syn:" and "Ant:" sections
    definition = re.sub(r'Syn\.:.*?(?=\.|$)', '', definition)
    definition = re.sub(r'Ant\.:.*?(?=\.|$)', '', definition)

    return definition.strip()


def deduplicate_entries(entries):
    """Remove duplicate words, keeping the first definition."""
    seen = {}
    for entry in entries:
        word = entry['word']
        if word not in seen:
            seen[word] = entry
    return list(seen.values())


def assign_level_and_category(word, definition, pos):
    """Assign CEFR level and category based on word characteristics."""
    word_lower = word.lower()
    def_lower = definition.lower()

    # Determine level based on word length and complexity
    # Simple heuristic - can be enhanced
    if len(word) <= 5:
        level = 'beginner'
    elif len(word) <= 8:
        level = 'intermediate'
    else:
        level = 'advanced'

    # Override for very common words
    common_words = {'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me'}
    if word_lower in common_words:
        level = 'beginner'

    # Determine category based on definition keywords
    category_keywords = {
        'technology': ['computer', 'software', 'digital', 'internet', 'network', 'data', 'code', 'program', 'algorithm', 'database', 'server', 'cloud', 'api', 'machine', 'robot', 'automation', 'electronic', 'cyber', 'virtual', 'online', 'website', 'application', 'system', 'technical'],
        'science': ['physics', 'chemistry', 'biology', 'scientific', 'experiment', 'theory', 'hypothesis', 'molecule', 'atom', 'cell', 'organism', 'evolution', 'gene', 'dna', 'chemical', 'reaction', 'laboratory', 'research', 'analysis', 'mathematical', 'formula', 'equation'],
        'business': ['business', 'company', 'market', 'finance', 'economy', 'investment', 'profit', 'revenue', 'customer', 'client', 'management', 'strategy', 'corporate', 'enterprise', 'startup', 'commercial', 'trade', 'industry', 'economic', 'financial', 'banking'],
        'medicine': ['medical', 'health', 'disease', 'treatment', 'patient', 'doctor', 'hospital', 'medicine', 'drug', 'therapy', 'diagnosis', 'symptom', 'clinical', 'pharmaceutical', 'anatomical', 'physiological', 'pathology', 'surgery', 'prescription'],
        'law': ['legal', 'law', 'court', 'judge', 'lawyer', 'contract', 'legislation', 'regulation', 'compliance', 'litigation', 'statute', 'jurisdiction', 'plaintiff', 'defendant', 'attorney', 'judicial', 'legislative', 'constitutional', 'criminal', 'civil'],
        'arts': ['art', 'music', 'painting', 'sculpture', 'literature', 'poetry', 'novel', 'author', 'artist', 'creative', 'design', 'architecture', 'film', 'theater', 'dance', 'musical', 'artistic', 'aesthetic', 'cultural', 'creative'],
        'nature': ['nature', 'environment', 'climate', 'weather', 'plant', 'animal', 'ecosystem', 'forest', 'ocean', 'river', 'mountain', 'wildlife', 'conservation', 'species', 'habitat', 'geological', 'biological', 'ecological', 'natural', 'organic'],
        'education': ['education', 'school', 'university', 'student', 'teacher', 'learning', 'study', 'research', 'academic', 'curriculum', 'degree', 'course', 'lecture', 'exam', 'scholar', 'educational', 'pedagogical', 'instructional', 'academy'],
        'psychology': ['psychology', 'mental', 'behavior', 'cognitive', 'emotion', 'therapy', 'personality', 'disorder', 'anxiety', 'depression', 'mind', 'brain', 'neuroscience', 'psychological', 'behavioral', 'emotional', 'cognitive'],
    }

    category = 'general'
    for cat, keywords in category_keywords.items():
        if any(kw in def_lower for kw in keywords):
            category = cat
            break

    return level, category


def get_part_of_speech(pos, word, definition):
    """Determine part of speech from pos field or guess from definition."""
    if pos:
        pos_map = {
            'n': 'noun', 'noun': 'noun', 'n.': 'noun',
            'v': 'verb', 'verb': 'verb', 'v.': 'verb',
            'adj': 'adjective', 'adjective': 'adjective', 'a.': 'adjective',
            'adv': 'adverb', 'adverb': 'adverb', 'ad.': 'adverb',
            'prep': 'preposition', 'preposition': 'preposition',
            'conj': 'conjunction', 'conjunction': 'conjunction',
            'interj': 'interjection', 'interjection': 'interjection',
            'pron': 'pronoun', 'pronoun': 'pronoun',
            'det': 'determiner', 'determiner': 'determiner',
        }
        pos_lower = pos.lower().strip('.')
        if pos_lower in pos_map:
            return pos_map[pos_lower]

    # Guess from definition
    def_lower = definition.lower()

    if any(def_lower.startswith(p) for p in ['to ', 'the act of ', 'the process of ', 'the action of ']):
        return 'verb'
    elif any(def_lower.startswith(p) for p in ['a ', 'an ', 'the ', 'any ', 'one who ', 'that which ']):
        if 'quality of' in def_lower or 'state of' in def_lower or 'condition of' in def_lower:
            return 'noun'
        return 'noun'
    elif 'relating to' in def_lower or 'characterized by' in def_lower or 'having the quality' in def_lower:
        return 'adjective'
    elif 'in a manner' in def_lower or 'in a way' in def_lower:
        return 'adverb'
    else:
        return 'noun'


def generate_pronunciation(word):
    """Generate a simple pronunciation placeholder."""
    return f"/{word.lower()}/"


def export_to_csv(entries, output_path, max_words=None):
    """Export entries to CSV format compatible with VocabularyMaster admin panel."""

    fieldnames = ['Word', 'Meaning', 'Example', 'Level', 'Category', 'Pronunciation', 'PartOfSpeech', 'Synonyms', 'Antonyms']

    if max_words:
        entries = entries[:max_words]

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        exported = 0
        for entry in entries:
            word = entry['word']
            definition = entry['definition']
            pos = entry.get('pos', '')

            # Skip very short words or very long definitions
            if len(word) < 2 or len(definition) > 500:
                continue

            level, category = assign_level_and_category(word, definition, pos)
            pronunciation = generate_pronunciation(word)
            part_of_speech = get_part_of_speech(pos, word, definition)

            # Create a simple example sentence
            example = f"The word '{word}' means: {definition}."

            writer.writerow({
                'Word': word.capitalize(),
                'Meaning': definition,
                'Example': example,
                'Level': level,
                'Category': category,
                'Pronunciation': pronunciation,
                'PartOfSpeech': part_of_speech,
                'Synonyms': '',
                'Antonyms': ''
            })
            exported += 1

    print(f"Exported {exported} words to {output_path}")
    return exported


def main():
    print("=" * 60)
    print("Webster's English Dictionary Import for VocabularyMaster")
    print("=" * 60)

    # Download dataset
    data = download_websters_dictionary()
    if not data:
        print("Failed to download dictionary. Exiting.")
        return

    # Parse entries
    print("\nParsing dictionary entries...")
    entries = parse_websters_entries(data)
    print(f"Found {len(entries)} raw entries")

    # Deduplicate
    print("\nDeduplicating entries...")
    entries = deduplicate_entries(entries)
    print(f"Unique words: {len(entries)}")

    # Export to CSV
    output_path = Path("websters_vocabulary.csv")
    print(f"\nExporting to {output_path}...")
    exported = export_to_csv(entries, output_path)

    print("\n" + "=" * 60)
    print(f"Done! Exported {exported} words.")
    print(f"Import 'websters_vocabulary.csv' via Admin Panel > Import tab")
    print("=" * 60)


if __name__ == "__main__":
    main()