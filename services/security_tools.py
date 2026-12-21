"""Heuristic text and QR helpers for the Financial Security Centre."""
from __future__ import annotations
import re
from urllib.parse import urlparse

SMS_RULES={
 "Urgency or threat": ["immediately","urgent","within 24 hours","blocked","suspended","last warning","account will be closed"],
 "Credential / OTP request": ["otp","one time password","pin","password","cvv","share the code","verify your account"],
 "Payment pressure": ["pay now","processing fee","transfer now","refund fee","release fee"],
 "Reward / prize bait": ["claim prize","won a prize","cashback","free gift","reward","lottery"],
 "Suspicious link wording": ["bit.ly","tinyurl","click here","shorturl","http://"],
 "Remote-access / app installation": ["install apk","download app","screen sharing","anydesk","teamviewer"],
}
EMAIL_RULES={**SMS_RULES,"Impersonation cues":["rbi support","sebi officer","bank security team","income tax department","official notice"],"Unusual payment instructions":["gift card","crypto wallet","personal account","urgent wire transfer"]}

def analyze_message(text: str, kind="sms") -> dict:
    value=(text or "").strip(); rules=EMAIL_RULES if kind.casefold()=="email" else SMS_RULES
    if not value:return {"risk_score":0,"level":"NOT ANALYZED","indicators":[],"summary":"Enter message text to analyze."}
    lowered=value.casefold(); hits=[]
    for label,terms in rules.items():
        found=[term for term in terms if term in lowered]
        if found:hits.append({"label":label,"matched_terms":found})
    score=min(100,len(hits)*18+sum(min(2,len(x["matched_terms"]))*4 for x in hits))
    level="HIGH RISK" if score>=55 else "SUSPICIOUS" if score>=25 else "LOW INDICATORS"
    return {"risk_score":score,"level":level,"indicators":hits,"summary":f"Detected {len(hits)} category-level warning indicator(s)."}

def decode_qr_image(uploaded_file):
    """Decode a QR image via optional pyzbar; never opens the decoded destination."""
    try:
        from PIL import Image
        from pyzbar.pyzbar import decode
        image=Image.open(uploaded_file)
        found=decode(image)
        return [item.data.decode("utf-8",errors="replace") for item in found]
    except ImportError as exc: raise RuntimeError("QR decoding dependency is unavailable. Install the optional pyzbar and Pillow packages; on Windows pyzbar may also require the ZBar runtime.") from exc
    except Exception as exc: raise RuntimeError(f"Could not decode this QR image ({type(exc).__name__}).") from exc

def inspect_domain(url: str) -> dict:
    parsed=urlparse(url if "://" in url else "https://"+url)
    host=parsed.hostname
    if not host:raise ValueError("Enter a valid domain or URL")
    import socket
    try: ips=sorted({x[4][0] for x in socket.getaddrinfo(host,None)})
    except OSError: ips=[]
    return {"domain":host,"ip_addresses":ips,"dns_status":"Resolved" if ips else "No DNS answer from this machine","rdap_url":f"https://rdap.org/domain/{host}","note":"Domain registration data is available through RDAP when the registry supports it. Open the RDAP link to inspect the registrar response."}
