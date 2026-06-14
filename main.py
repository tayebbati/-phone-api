import phonenumbers
from phonenumbers import geocoder, carrier, number_type, PhoneNumberType
from fastapi import FastAPI, Query, Header, HTTPException

app = FastAPI(title="Phone Verification API")

API_KEY = "mon-api-key-secret-2024"


@app.get("/verify")
def verify_phone(
    phone: str = Query(..., example="+213555123456"),
    x_api_key: str = Header(...),
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Clé API invalide")

    try:
        parsed = phonenumbers.parse(phone)
    except phonenumbers.NumberParseException:
        return {"valide": False, "erreur": "Numéro impossible à analyser"}

    valide = phonenumbers.is_valid_number(parsed)

    type_numero = number_type(parsed)
    if type_numero == PhoneNumberType.MOBILE:
        type_str = "mobile"
    elif type_numero in (PhoneNumberType.FIXED_LINE, PhoneNumberType.FIXED_LINE_OR_MOBILE):
        type_str = "fixe"
    else:
        type_str = "autre"

    return {
        "valide": valide,
        "pays": geocoder.description_for_number(parsed, "fr"),
        "code_pays": phonenumbers.region_code_for_number(parsed),
        "operateur": carrier.name_for_number(parsed, "fr") or "inconnu",
        "type": type_str,
        "format_international": phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL
        ),
        "format_e164": phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.E164
        ),
    }
