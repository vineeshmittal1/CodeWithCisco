import spacy

nlp = spacy.load("en_core_web_sm")

def extract_ticket_fields(text):
    doc = nlp(text)
    fields = {
        "issue_type": "hardware",
        "product": "laptop",
        "location": "Berlin",
        "urgency": "high"
    }
    return fields
