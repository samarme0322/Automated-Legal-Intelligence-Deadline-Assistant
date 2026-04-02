import fitz # PyMuPDF
import re
import nltk
import ssl
import spacy
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

nlp_spacy = None
def _init_spacy():
    global nlp_spacy
    if nlp_spacy is None:
        try:
            nlp_spacy = spacy.load("en_core_web_sm")
        except:
            pass

def _ensure_nltk_data():
    try:
        _create_unverified_https_context = ssl._create_unverified_context
    except AttributeError:
        pass
    else:
        ssl._create_default_https_context = _create_unverified_https_context

    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab', quiet=True)

_ensure_nltk_data()

def parse_pdf_native(filepath: str) -> str:
    text = ""
    try:
        doc = fitz.open(filepath)
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def extract_key_metrics(text: str) -> dict:
    _init_spacy()
    
    # Base Regex
    date_pattern = r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b'
    currency_pattern = r'\$\s*\d{1,3}(?:[,\s]\d{3})*(?:\.\d{2})?'
    
    dates = list(set(re.findall(date_pattern, text)))
    currencies = list(set(re.findall(currency_pattern, text)))
    dates = [d for d in dates if len(d) >= 6]
    
    # Spacy Deep Extraction (Named Entity Recognition)
    orgs = {}
    persons = {}
    gpes = {}
    
    if nlp_spacy and len(text) > 0:
        # Process first 10,000 chars for charts to avoid massive CPU spikes
        doc = nlp_spacy(text[:10000])
        for ent in doc.ents:
            val = ent.text.strip().title()
            if len(val) < 2: continue
            
            if ent.label_ == 'ORG':
                orgs[val] = orgs.get(val, 0) + 1
            elif ent.label_ == 'PERSON':
                persons[val] = persons.get(val, 0) + 1
            elif ent.label_ == 'GPE': # Geo-Political Entity
                gpes[val] = gpes.get(val, 0) + 1
                
    # Sort elements by frequency for Chart.js rendering
    orgs_sorted = [{"name": k, "value": v} for k,v in sorted(orgs.items(), key=lambda x: x[1], reverse=True)[:10]]
    persons_sorted = [{"name": k, "value": v} for k,v in sorted(persons.items(), key=lambda x: x[1], reverse=True)[:10]]
    locations_sorted = [{"name": k, "value": v} for k,v in sorted(gpes.items(), key=lambda x: x[1], reverse=True)[:10]]

    return {
        "dates_found": dates[:15],
        "currencies_found": currencies[:15],
        "organizations": orgs_sorted,
        "persons": persons_sorted,
        "locations": locations_sorted
    }

def summarize_text(text: str, sentences_count: int = 4) -> str:
    if not text or len(text.strip()) < 50:
        return text
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()
        summary_sentences = summarizer(parser.document, sentences_count)
        return " ".join([str(sentence) for sentence in summary_sentences])
    except Exception as e:
        return f"Summary failed: {str(e)}"
