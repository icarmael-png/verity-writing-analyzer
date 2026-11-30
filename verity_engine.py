
import re
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were",
    "to", "of", "in", "on", "for", "with", "at", "by", "from", "as",
    "it", "this", "that", "these", "those", "i", "you", "he", "she",
    "we", "they", "my", "your", "our", "their", "his", "her", "be",
    "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "can", "could", "should", "may", "might"
}

TRANSITIONS = [
    "however", "therefore", "moreover", "furthermore",
    "in addition", "for example", "for instance",
    "on the other hand", "as a result", "in conclusion",
    "meanwhile", "consequently", "nevertheless",
    "firstly", "secondly", "finally", "overall"
]


def split_sentences(text):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in parts if s.strip()]


def get_words(text):
    return re.findall(r"\b[a-zA-Z]+(?:'[a-zA-Z]+)?\b", text.lower())


def count_syllables(word):
    word = word.lower()
    word = re.sub(r'[^a-z]', '', word)

    if not word:
        return 0

    vowels = "aeiouy"
    count = 0
    previous_vowel = False

    for char in word:
        is_vowel = char in vowels
        if is_vowel and not previous_vowel:
            count += 1
        previous_vowel = is_vowel

    if word.endswith("e") and count > 1:
        count -= 1

    return max(1, count)


def readability_score(words, sentences):
    if not words or not sentences:
        return None

    word_count = len(words)
    sentence_count = len(sentences)
    syllable_count = sum(count_syllables(w) for w in words)

    return (
        206.835
        - 1.015 * (word_count / sentence_count)
        - 84.6 * (syllable_count / word_count)
    )


def readability_label(score):
    if score is None:
        return "Not enough text"
    if score >= 90:
        return "Very easy"
    if score >= 80:
        return "Easy"
    if score >= 70:
        return "Fairly easy"
    if score >= 60:
        return "Standard"
    if score >= 50:
        return "Fairly difficult"
    if score >= 30:
        return "Difficult"
    return "Very difficult"


def analyze_text(text):
    sentences = split_sentences(text)
    words = get_words(text)

    word_count = len(words)
    sentence_count = len(sentences)
    unique_words = set(words)

    lengths = [
        len(get_words(sentence))
        for sentence in sentences
    ]

    average_length = (
        sum(lengths) / len(lengths) if lengths else 0
    )

    if len(lengths) > 1:
        variation = (
            sum((x - average_length) ** 2 for x in lengths)
            / len(lengths)
        ) ** 0.5
    else:
        variation = 0

    # Repeated words, excluding common words
    meaningful_words = [
        word for word in words
        if word not in STOPWORDS and len(word) > 2
    ]

    word_counts = Counter(meaningful_words)
    repeated_words = {
        word: count
        for word, count in word_counts.most_common(15)
        if count > 1
    }

    # Repeated sentence openings
    openings = [
        get_words(sentence)[0]
        for sentence in sentences
        if get_words(sentence)
    ]

    opening_counts = Counter(openings)
    repeated_openings = {
        word: count
        for word, count in opening_counts.items()
        if count > 1
    }

    # Transition phrase counts
    lower_text = text.lower()
    transition_counts = {}

    for phrase in TRANSITIONS:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        count = len(re.findall(pattern, lower_text))
        if count:
            transition_counts[phrase] = count

    # Approximate passive voice patterns
    passive_pattern = (
        r"\b(?:am|is|are|was|were|be|been|being)"
        r"\s+\w+(?:ed|en)\b"
    )
    passive_matches = re.findall(
        passive_pattern, lower_text
    )

    # Vocabulary and readability
    lexical_diversity = (
        len(unique_words) / word_count if word_count else 0
    )

    score = readability_score(words, sentences)

    sentence_report = []

    for index, sentence in enumerate(sentences, start=1):
        sentence_words = get_words(sentence)

        sentence_report.append({
            "Sentence": index,
            "Word Count": len(sentence_words),
            "Opening Word": (
                sentence_words[0] if sentence_words else ""
            ),
            "Sentence": sentence
        })

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "unique_words": len(unique_words),
        "lexical_diversity": lexical_diversity,
        "average_sentence_length": average_length,
        "sentence_variation": variation,
        "repeated_words": repeated_words,
        "repeated_openings": repeated_openings,
        "transitions": transition_counts,
        "passive_patterns": passive_matches,
        "readability_score": score,
        "readability_label": readability_label(score),
        "sentence_report": sentence_report
    }
