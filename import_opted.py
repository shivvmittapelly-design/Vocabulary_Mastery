#!/usr/bin/env python3
"""
Import OPTED (Online Plain Text English Dictionary) dataset from Kaggle
and convert to VocabularyMaster CSV format.

Usage:
    pip install kagglehub pandas
    python import_opted.py

Output: opted_vocabulary.csv - ready to import via Admin Panel > Import tab
"""

import kagglehub
import os
import re
import csv
from pathlib import Path


def download_opted_dataset():
    """Download the OPTED dataset from Kaggle."""
    print("Downloading OPTED dataset from Kaggle...")
    path = kagglehub.dataset_download("dfydata/the-online-plain-text-english-dictionary-opted")
    print(f"Dataset downloaded to: {path}")
    return Path(path)


def parse_opted_files(dataset_path):
    """
    Parse OPTED dictionary files.
    The dataset contains plain text files with entries like:
    word: definition
    """
    entries = []

    # Find all text files in the dataset
    txt_files = list(dataset_path.rglob("*.txt")) + list(dataset_path.rglob("*.TXT"))

    if not txt_files:
        # Try other common extensions
        txt_files = list(dataset_path.rglob("*"))
        txt_files = [f for f in txt_files if f.is_file() and f.suffix.lower() in ['.txt', '.dict', '.dic', '']]

    print(f"Found {len(txt_files)} files to parse")

    for file_path in txt_files:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # Parse entries - format varies, try common patterns
            entries.extend(parse_dictionary_content(content, file_path.name))

        except Exception as e:
            print(f"Error parsing {file_path}: {e}")

    return entries


def parse_dictionary_content(content, filename):
    """Parse dictionary content into word entries."""
    entries = []

    # Common patterns in OPTED dictionary:
    # word: definition
    # word \t definition
    # word - definition

    lines = content.split('\n')

    for line in lines:
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('//'):
            continue

        # Try different separators
        word = None
        definition = None

        # Pattern 1: word: definition
        if ':' in line:
            parts = line.split(':', 1)
            word = parts[0].strip()
            definition = parts[1].strip()
        # Pattern 2: word \t definition
        elif '\t' in line:
            parts = line.split('\t', 1)
            word = parts[0].strip()
            definition = parts[1].strip()
        # Pattern 3: word - definition (with spaces around dash)
        elif ' - ' in line:
            parts = line.split(' - ', 1)
            word = parts[0].strip()
            definition = parts[1].strip()

        if word and definition and len(word) > 1:
            # Clean up word (remove extra chars like numbers, parentheses)
            word = re.sub(r'^\d+\.\s*', '', word)  # Remove leading numbers
            word = re.sub(r'\s*\([^)]*\)\s*$', '', word)  # Remove trailing (pos)
            word = word.strip()

            if word and definition:
                entries.append({
                    'word': word.lower(),
                    'definition': definition,
                    'source_file': filename
                })

    return entries


def deduplicate_entries(entries):
    """Remove duplicate words, keeping the first definition."""
    seen = {}
    for entry in entries:
        word = entry['word']
        if word not in seen:
            seen[word] = entry
    return list(seen.values())


def assign_level_and_category(word, definition):
    """Assign CEFR level and category based on word characteristics."""
    word_lower = word.lower()
    def_lower = definition.lower()

    # Determine level based on word length and complexity
    if len(word) <= 5 and word_lower in ['the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their']:
        level = 'beginner'
    elif len(word) <= 7:
        level = 'beginner'
    elif len(word) <= 10:
        level = 'intermediate'
    else:
        level = 'advanced'

    # Determine category based on definition keywords
    category_keywords = {
        'technology': ['computer', 'software', 'digital', 'internet', 'network', 'data', 'code', 'program', 'algorithm', 'database', 'server', 'cloud', 'api', 'ai', 'machine', 'robot', 'automation'],
        'science': ['physics', 'chemistry', 'biology', 'scientific', 'experiment', 'theory', 'hypothesis', 'molecule', 'atom', 'cell', 'organism', 'evolution', 'gene', 'dna', 'chemical', 'reaction'],
        'business': ['business', 'company', 'market', 'finance', 'economy', 'investment', 'profit', 'revenue', 'customer', 'client', 'management', 'strategy', 'corporate', 'enterprise', 'startup'],
        'medicine': ['medical', 'health', 'disease', 'treatment', 'patient', 'doctor', 'hospital', 'medicine', 'drug', 'therapy', 'diagnosis', 'symptom', 'clinical', 'pharmaceutical'],
        'law': ['legal', 'law', 'court', 'judge', 'lawyer', 'contract', 'legislation', 'regulation', 'compliance', 'litigation', 'statute', 'jurisdiction', 'plaintiff', 'defendant'],
        'arts': ['art', 'music', 'painting', 'sculpture', 'literature', 'poetry', 'novel', 'author', 'artist', 'creative', 'design', 'architecture', 'film', 'theater', 'dance'],
        'nature': ['nature', 'environment', 'climate', 'weather', 'plant', 'animal', 'ecosystem', 'forest', 'ocean', 'river', 'mountain', 'wildlife', 'conservation', 'species', 'habitat'],
        'education': ['education', 'school', 'university', 'student', 'teacher', 'learning', 'study', 'research', 'academic', 'curriculum', 'degree', 'course', 'lecture', 'exam'],
        'psychology': ['psychology', 'mental', 'behavior', 'cognitive', 'emotion', 'therapy', 'personality', 'disorder', 'anxiety', 'depression', 'mind', 'brain', 'neuroscience'],
        'general': []  # default
    }

    category = 'general'
    for cat, keywords in category_keywords.items():
        if any(kw in def_lower for kw in keywords):
            category = cat
            break

    return level, category


def generate_pronunciation(word):
    """Generate a simple pronunciation guide (placeholder)."""
    # This is a very basic approximation
    # For real pronunciation, you'd need a proper dictionary with IPA
    return f"/{word.lower()}/"


def get_part_of_speech(word, definition):
    """Guess part of speech from definition."""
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
        return 'noun'  # default


def export_to_csv(entries, output_path):
    """Export entries to CSV format compatible with VocabularyMaster admin panel."""

    # CSV columns: Word, Meaning, Example, Level, Category, Pronunciation, PartOfSpeech, Synonyms, Antonyms
    fieldnames = ['Word', 'Meaning', 'Example', 'Level', 'Category', 'Pronunciation', 'PartOfSpeech', 'Synonyms', 'Antonyms']

    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for entry in entries:
            word = entry['word']
            definition = entry['definition']

            # Skip very short words or very long definitions
            if len(word) < 2 or len(definition) > 500:
                continue

            level, category = assign_level_and_category(word, definition)
            pronunciation = generate_pronunciation(word)
            pos = get_part_of_speech(word, definition)

            # Create a simple example sentence
            example = f"The word '{word}' means: {definition}."

            writer.writerow({
                'Word': word.capitalize(),
                'Meaning': definition,
                'Example': example,
                'Level': level,
                'Category': category,
                'Pronunciation': pronunciation,
                'PartOfSpeech': pos,
                'Synonyms': '',  # Would need thesaurus data
                'Antonyms': ''   # Would need thesaurus data
            })

    print(f"Exported {len(entries)} words to {output_path}")


def main():
    print("=" * 60)
    print("OPTED Dictionary Import for VocabularyMaster")
    print("=" * 60)

    # Download dataset
    dataset_path = download_opted_dataset()

    # Parse files
    print("\nParsing dictionary files...")
    entries = parse_opted_files(dataset_path)
    print(f"Found {len(entries)} raw entries")

    # Deduplicate
    print("\nDeduplicating entries...")
    entries = deduplicate_entries(entries)
    print(f"Unique words: {len(entries)}")

    # Export to CSV
    output_path = Path("opted_vocabulary.csv")
    print(f"\nExporting to {output_path}...")
    export_to_csv(entries, output_path)

    print("\n" + "=" * 60)
    print("Done! Import 'opted_vocabulary.csv' via Admin Panel > Import tab")
    print("=" * 60)


if __name__ == "__main__":
    main()