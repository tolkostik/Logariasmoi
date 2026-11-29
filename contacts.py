"""
Επικοινωνία με τις εταιρείες: ιστοσελίδα, τηλέφωνο, καταστήματα στον χάρτη, αίτηση προσφοράς με email/SMS/
Viber/WhatsApp, και το προσωπικό «βιβλίο» με τα στοιχεία των δικών σου συμβάσεων.

Τα τηλέφωνα των εταιρειών αλλάζουν συχνά, γι' αυτό η εφαρμογή δεν τα «μαντεύει»: ανοίγει την επίσημη
σελίδα ή μια αναζήτηση. Οι μόνοι αριθμοί που περιέχει είναι οι γνωστοί και σταθεροί (π.χ. βλάβες ΔΕΔΔΗΕ),
και όσους γράψεις εσύ στο «Οι πάροχοί μου».
"""
import urllib.parse

import engine as E
import seed_data as SD

ENERGY = {"electricity", "gas"}
TELECOM = {"internet", "mobile"}

# γνωστοί, σταθεροί αριθμοί (επιβεβαιωμένοι)
USEFUL = [
    ("Βλάβες ρεύματος – ΔΕΔΔΗΕ", "11500", "Διακοπή ρεύματος, πεσμένα καλώδια, βλάβη μετρητή (όποιος κι αν είναι ο "
                                         "πάροχός σου)", "https://deddie.gr"),
    ("ΔΕΗ – εξυπηρέτηση πελατών", "11770", "Για πελάτες της ΔΕΗ", "https://www.dei.gr"),
    ("Έκτακτη ανάγκη", "112", "Διαρροή αερίου με κίνδυνο, φωτιά – ευρωπαϊκός αριθμός έκτακτης ανάγκης", ""),
]
AUTHORITIES = [
    ("ΡΑΑΕΥ – Ρυθμιστική Αρχή Ενέργειας", "Παράπονα για ρεύμα/αέριο, σύγκριση τιμολογίων (energycost.gr)",
     "https://www.raaey.gr"),
    ("ΕΕΤΤ – Επιτροπή Τηλεπικοινωνιών", "Παράπονα για internet/κινητή, φορητότητα αριθμού, ποιότητα σύνδεσης",
     "https://www.eett.gr"),
    ("Συνήγορος του Καταναλωτή", "Δωρεάν φιλική επίλυση διαφορών με εταιρείες", "https://www.synigoroskatanaloti.gr"),
    ("energycost.gr", "Το επίσημο εργαλείο σύγκρισης τιμών ενέργειας της ΡΑΑΕΥ", "https://www.energycost.gr"),
]


def website(provider, plans=None):
    if SD.WEBSITES.get(provider):
        return SD.WEBSITES[provider]
    for p in plans or []:
        u = p.get("url") or ""
        if p.get("provider") == provider and u and "kilovatora" not in u and "agorasmart" not in u:
            parts = urllib.parse.urlsplit(u)
            return f"{parts.scheme}://{parts.netloc}"
    return ""


def services_of(d, provider):
    """Ποιες υπηρεσίες δίνει η εταιρεία (από τα προγράμματα της εφαρμογής)."""
    return [s for s in E.SERVICES if any(p["provider"] == provider for p in d["services"][s]["plans"])]


def sector(services):
    s = set(services)
    if s & ENERGY and s & TELECOM:
        return "Ενέργεια & τηλεπικοινωνίες"
    return "Ενέργεια (ρεύμα / φυσικό αέριο)" if s & ENERGY else "Τηλεπικοινωνίες (internet / κινητή)"


def phone_search_url(provider):
    q = f"{provider} τηλέφωνο εξυπηρέτησης πελατών"
    return "https://www.google.com/search?q=" + urllib.parse.quote(q)


def stores_url(provider):
    q = f"{provider} κατάστημα"
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def tel_url(number):
    return "tel:" + "".join(c for c in number if c.isdigit() or c == "+")


# ------------------------------------------------------------------ αίτηση προσφοράς
def offer_text(d, provider, services=None, plan_names=None):
    """Έτοιμο μήνυμα προς την εταιρεία με τα στοιχεία κατανάλωσης/αναγκών (χωρίς προσωπικά δεδομένα)."""
    prof = d["profile"]
    services = services or services_of(d, provider)
    lines = [f"Καλησπέρα σας,", "", f"θα ήθελα προσφορά από την {provider} για:"]
    for s in services:
        if s == "electricity":
            lines.append(f"• Ρεύμα: περίπου {prof['kwh_month']:g} kWh τον μήνα")
        elif s == "gas":
            lines.append(f"• Φυσικό αέριο: περίπου {prof['gas_kwh_year']:g} kWh τον χρόνο ({prof['heating']} θέρμανση)")
        elif s == "internet":
            lines.append(f"• Internet σπιτιού: τουλάχιστον {prof['min_mbps']:g} Mbps")
        elif s == "mobile":
            n = int(prof.get("mobile_lines", 1))
            lines.append(f"• Κινητή: {n} {'γραμμή' if n == 1 else 'γραμμές'}, τουλάχιστον {prof['min_gb']:g} GB"
                         + (", απεριόριστη ομιλία" if prof.get("unlimited_voice") else ""))
    if plan_names:
        lines += ["", "Με ενδιαφέρουν τα προγράμματα: " + ", ".join(plan_names) + "."]
    if len([s for s in services if s in ENERGY]) == 2 or len([s for s in services if s in TELECOM]) == 2:
        lines += ["", "Υπάρχει έκπτωση αν πάρω τις υπηρεσίες μαζί (συνδυαστικό πακέτο);"]
    lines += ["Μπορείτε να μου πείτε την τελική μηνιαία τιμή, τη διάρκεια της σύμβασης και τις προϋποθέσεις;", "",
              "Ευχαριστώ."]
    return "\n".join(lines)


def mailto(to, subject, body):
    return "mailto:" + urllib.parse.quote(to or "") + "?subject=" + urllib.parse.quote(subject) + \
        "&body=" + urllib.parse.quote(body)


def sms_url(body, number=""):
    return "sms:" + urllib.parse.quote(number) + "?body=" + urllib.parse.quote(body)


def whatsapp_url(body):
    return "https://wa.me/?text=" + urllib.parse.quote(body)


def viber_url(body):
    return "viber://forward?text=" + urllib.parse.quote(body)


# ------------------------------------------------------------------ κείμενο πακέτου για κοινοποίηση
def package_text(pkg, money):
    lines = [f"Πακέτο λογαριασμών: {money(pkg['total'])}/μήνα ({money(pkg['total'] * 12)}/χρόνο)",
             f"Εταιρείες: {', '.join(pkg['providers'])}"]
    for it in pkg["items"]:
        deal = " (με έκπτωση συνδυασμού)" if it.get("deal") else ""
        lines.append(f"• {E.LABELS[it['service']]}: {it['plan']['provider']} – {it['plan']['name']}: "
                     f"{money(it['cost'])}{deal}")
    lines.append("Από την εφαρμογή «Λογαριασμοί σπιτιού».")
    return "\n".join(lines)
