"""
AI Text Analyzer
A Python tool for comprehensive text analysis including sentiment, readability, and keyword extraction
Author: Arnau Ropero
"""

import re
import math
from collections import Counter
import json

class TextAnalyzer:
    def __init__(self, text):
        self.text = text
        self.words = self._tokenize()
        self.sentences = self._split_sentences()
        
    def _tokenize(self):
        """Split text into words"""
        words = re.findall(r'\b[a-z]+\b', self.text.lower())
        return words
    
    def _split_sentences(self):
        """Split text into sentences"""
        sentences = re.split(r'[.!?]+', self.text)
        return [s.strip() for s in sentences if s.strip()]
    
    def basic_statistics(self):
        """Calculate basic text statistics"""
        stats = {
            'character_count': len(self.text),
            'character_count_no_spaces': len(self.text.replace(' ', '')),
            'word_count': len(self.words),
            'sentence_count': len(self.sentences),
            'average_word_length': round(sum(len(w) for w in self.words) / len(self.words), 2) if self.words else 0,
            'average_sentence_length': round(len(self.words) / len(self.sentences), 2) if self.sentences else 0
        }
        return stats
    
    def sentiment_analysis(self):
        """Simple sentiment analysis based on word lists"""
        positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'happy',
            'love', 'perfect', 'best', 'beautiful', 'awesome', 'nice', 'super', 'fun',
            'brilliant', 'excited', 'joy', 'positive', 'fortunate', 'correct', 'superior'
        }
        
        negative_words = {
            'bad', 'terrible', 'poor', 'awful', 'horrible', 'nasty', 'sad', 'hate',
            'worst', 'ugly', 'stupid', 'fail', 'wrong', 'mistake', 'problem', 'angry',
            'upset', 'sorry', 'negative', 'unfortunate', 'inferior', 'disappointing'
        }
        
        positive_count = sum(1 for word in self.words if word in positive_words)
        negative_count = sum(1 for word in self.words if word in negative_words)
        
        total_sentiment_words = positive_count + negative_count
        
        if total_sentiment_words == 0:
            sentiment = "Neutral"
            confidence = 0
        else:
            sentiment_score = (positive_count - negative_count) / total_sentiment_words
            confidence = round(abs(sentiment_score) * 100, 2)
            
            if sentiment_score > 0.1:
                sentiment = "Positive"
            elif sentiment_score < -0.1:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'positive_words': positive_count,
            'negative_words': negative_count,
            'sentiment_score': round((positive_count - negative_count) / len(self.words) * 100, 2) if self.words else 0
        }
    
    def keyword_extraction(self, top_n=10):
        """Extract top keywords from text"""
        # Common stop words to filter out
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare', 'ought',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'them', 'their', 'this',
            'that', 'these', 'those', 'not', 'no', 'yes'
        }
        
        # Filter out stop words and short words
        meaningful_words = [w for w in self.words if w not in stop_words and len(w) > 3]
        
        # Count word frequencies
        word_freq = Counter(meaningful_words)
        
        # Get top keywords
        keywords = word_freq.most_common(top_n)
        
        return {
            'keywords': [{'word': word, 'frequency': freq, 'percentage': round(freq/len(meaningful_words)*100, 2)} 
                        for word, freq in keywords] if meaningful_words else [],
            'unique_words': len(set(self.words)),
            'vocabulary_richness': round(len(set(self.words)) / len(self.words) * 100, 2) if self.words else 0
        }
    
    def readability_score(self):
        """Calculate Flesch Reading Ease score"""
        if not self.words or not self.sentences:
            return {
                'score': 0,
                'level': 'No text',
                'description': 'No text to analyze'
            }
        
        # Count syllables (simplified: counting vowel groups)
        def count_syllables(word):
            word = word.lower()
            vowels = 'aeiou'
            syllable_count = 0
            previous_was_vowel = False
            
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not previous_was_vowel:
                    syllable_count += 1
                previous_was_vowel = is_vowel
            
            return max(1, syllable_count)
        
        total_syllables = sum(count_syllables(word) for word in self.words)
        
        # Flesch Reading Ease formula
        avg_sentence_length = len(self.words) / len(self.sentences)
        avg_syllables_per_word = total_syllables / len(self.words)
        
        score = 206.835 - 1.015 * avg_sentence_length - 84.6 * avg_syllables_per_word
        score = max(0, min(100, score))  # Bound between 0 and 100
        
        # Interpret the score
        if score >= 90:
            level = "Very Easy"
            description = "5th grade level. Very easy to read."
        elif score >= 80:
            level = "Easy"
            description = "6th grade level. Easy to read."
        elif score >= 70:
            level = "Fairly Easy"
            description = "7th grade level. Fairly easy to read."
        elif score >= 60:
            level = "Standard"
            description = "8th-9th grade level. Plain English."
        elif score >= 50:
            level = "Fairly Difficult"
            description = "10th-12th grade level. Fairly difficult."
        elif score >= 30:
            level = "Difficult"
            description = "College level. Difficult to read."
        else:
            level = "Very Difficult"
            description = "University graduate level. Very difficult."
        
        return {
            'score': round(score, 2),
            'level': level,
            'description': description
        }
    
    def language_detection(self):
        """Simple language detection based on common words"""
        language_indicators = {
            'english': ['the', 'and', 'is', 'in', 'to', 'of', 'a', 'that', 'for', 'with'],
            'spanish': ['el', 'la', 'de', 'que', 'y', 'en', 'un', 'por', 'con', 'para'],
            'catalan': ['el', 'la', 'de', 'que', 'i', 'en', 'un', 'per', 'amb', 'més'],
            'french': ['le', 'de', 'la', 'et', 'un', 'pour', 'dans', 'avec', 'sur', 'que'],
            'german': ['der', 'die', 'und', 'das', 'ist', 'ein', 'mit', 'für', 'auf', 'nicht']
        }
        
        detected_languages = {}
        
        for language, indicators in language_indicators.items():
            count = sum(1 for word in self.words if word in indicators)
            if count > 0:
                detected_languages[language] = count
        
        if detected_languages:
            probable_language = max(detected_languages, key=detected_languages.get)
            confidence = round(detected_languages[probable_language] / len(self.words) * 100, 2)
        else:
            probable_language = "unknown"
            confidence = 0
        
        return {
            'detected_language': probable_language,
            'confidence': confidence,
            'language_scores': detected_languages
        }
    
    def generate_report(self):
        """Generate a comprehensive analysis report"""
        report = {
            'text_preview': self.text[:200] + '...' if len(self.text) > 200 else self.text,
            'basic_statistics': self.basic_statistics(),
            'sentiment_analysis': self.sentiment_analysis(),
            'keyword_extraction': self.keyword_extraction(),
            'readability': self.readability_score(),
            'language_detection': self.language_detection()
        }
        return report


def print_analysis(report):
    """Pretty print the analysis report"""
    print("\n" + "="*60)
    print(" TEXT ANALYSIS REPORT")
    print("="*60)
    
    print("\n📊 BASIC STATISTICS")
    print("-"*40)
    stats = report['basic_statistics']
    print(f"Characters: {stats['character_count']:,}")
    print(f"Words: {stats['word_count']:,}")
    print(f"Sentences: {stats['sentence_count']}")
    print(f"Avg word length: {stats['average_word_length']} chars")
    print(f"Avg sentence length: {stats['average_sentence_length']} words")
    
    print("\n😊 SENTIMENT ANALYSIS")
    print("-"*40)
    sentiment = report['sentiment_analysis']
    print(f"Sentiment: {sentiment['sentiment']}")
    print(f"Confidence: {sentiment['confidence']}%")
    print(f"Positive words: {sentiment['positive_words']}")
    print(f"Negative words: {sentiment['negative_words']}")
    
    print("\n🔑 TOP KEYWORDS")
    print("-"*40)
    keywords = report['keyword_extraction']['keywords']
    for i, kw in enumerate(keywords[:5], 1):
        print(f"{i}. {kw['word']} ({kw['frequency']} times, {kw['percentage']}%)")
    
    print("\n📖 READABILITY")
    print("-"*40)
    readability = report['readability']
    print(f"Score: {readability['score']}/100")
    print(f"Level: {readability['level']}")
    print(f"Description: {readability['description']}")
    
    print("\n🌍 LANGUAGE DETECTION")
    print("-"*40)
    language = report['language_detection']
    print(f"Detected: {language['detected_language'].capitalize()}")
    print(f"Confidence: {language['confidence']}%")
    
    print("\n" + "="*60)


def main():
    """Main function with example texts"""
    
    # Example texts for demonstration
    examples = {
        "tech_article": """
        Artificial Intelligence is revolutionizing the way we interact with technology. 
        Machine learning algorithms are becoming increasingly sophisticated, enabling computers 
        to recognize patterns and make decisions with remarkable accuracy. The future of AI 
        looks incredibly promising, with applications ranging from healthcare to autonomous vehicles. 
        This technological advancement will undoubtedly transform our society in profound ways.
        """,
        
        "customer_review": """
        I recently purchased this product and I'm extremely disappointed. The quality is terrible 
        and it broke after just two days of use. Customer service was unhelpful and rude when I 
        tried to get a refund. I would not recommend this to anyone. Save your money and buy 
        something else. This was a complete waste of time and money.
        """,
        
        "smart_cities": """
        Barcelona is leading the smart cities revolution with innovative urban solutions. 
        The city has implemented intelligent traffic management systems, smart parking sensors, 
        and environmental monitoring networks. These technologies improve citizens' quality of life 
        while reducing carbon emissions and optimizing resource consumption. The integration of IoT 
        devices and big data analytics enables real-time decision making for urban management.
        """
    }
    
    print("\n🤖 AI TEXT ANALYZER")
    print("Choose a text to analyze or enter your own:")
    print("1. Tech Article (Positive)")
    print("2. Customer Review (Negative)")
    print("3. Smart Cities Article")
    print("4. Enter custom text")
    
    choice = input("\nYour choice (1-4): ").strip()
    
    if choice == '1':
        text = examples['tech_article']
    elif choice == '2':
        text = examples['customer_review']
    elif choice == '3':
        text = examples['smart_cities']
    elif choice == '4':
        print("\nEnter your text (press Enter twice when done):")
        lines = []
        while True:
            line = input()
            if line:
                lines.append(line)
            else:
                break
        text = ' '.join(lines)
    else:
        print("Invalid choice. Using Smart Cities example.")
        text = examples['smart_cities']
    
    # Analyze the text
    analyzer = TextAnalyzer(text)
    report = analyzer.generate_report()
    
    # Print the report
    print_analysis(report)
    
    # Save to JSON
    save = input("\nSave report to JSON file? (y/n): ").strip().lower()
    if save == 'y':
        filename = input("Enter filename (without .json): ").strip()
        if not filename:
            filename = "analysis_report"
        
        with open(f"{filename}.json", 'w') as f:
            json.dump(report, f, indent=2)
        print(f"✅ Report saved to {filename}.json")


if __name__ == "__main__":
    main()
