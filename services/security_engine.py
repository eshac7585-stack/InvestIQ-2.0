import csv
import ipaddress
import os
import socket
from urllib.parse import urlparse, urljoin

import requests


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "official_sources.csv")

MAX_REDIRECTS = 5
TIMEOUT = 6

SUSPICIOUS_WORDS = [
    "login",
    "verify",
    "verification",
    "secure",
    "update",
    "account",
    "banking",
    "wallet",
    "reward",
    "refund",
    "kyc",
    "otp",
    "urgent",
    "claim",
    "prize",
    "offer",
]


def load_official_sources():
    sources = []

    with open(
        DATA_PATH,
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            sources.append(row)

    return sources


OFFICIAL_SOURCES = load_official_sources()


def normalize_host(host):
    if not host:
        return ""

    host = host.lower().strip(".")

    if host.startswith("www."):
        host = host[4:]

    return host


def is_ip_address(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def private_or_reserved(host):
    try:
        ip = ipaddress.ip_address(host)

        site_local = getattr(ip, "is_site_local", False)
        is_global = getattr(ip, "is_global", None)

        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
            or site_local
            or (is_global is not None and not is_global)
        )

    except ValueError:
        return False


def resolve_hostname_ips(hostname):
    if not hostname:
        return []

    try:
        infos = socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return []

    addresses = []
    for info in infos:
        ip_text = info[4][0]
        if ip_text and ip_text not in addresses:
            addresses.append(ip_text)

    return addresses


def validate_destination_hostname(hostname, label, reason_list, checks, score_events):
    if not hostname:
        return False

    addresses = resolve_hostname_ips(hostname)

    if not addresses:
        reason_list.append(f"{label} hostname could not be resolved to a valid public IP address.")
        checks.append((f"{label} Network", "Unresolved", "bad"))
        score_events.append({
            "label": f"{label} network resolution",
            "points": 15,
            "reason": "The hostname did not resolve to a usable public address.",
            "status": "bad",
        })
        return False

    for ip_text in addresses:
        try:
            ip = ipaddress.ip_address(ip_text)
        except ValueError:
            continue

        if private_or_reserved(str(ip)):
            reason = (
                f"{label} resolves to an unsafe internal/private/reserved IP address: {ip_text}."
            )
            reason_list.append(reason)
            checks.append((f"{label} Network", ip_text, "bad"))
            score_events.append({
                "label": f"{label} private/reserved IP",
                "points": 25,
                "reason": reason,
                "status": "bad",
            })
            return False

    checks.append((f"{label} Network", "Public DNS resolution passed", "good"))
    return True


def domain_matches(host, official_domain):
    host = normalize_host(host)
    official_domain = normalize_host(official_domain)

    return (
        host == official_domain
        or host.endswith("." + official_domain)
    )


def official_domain_match_rule(host, official_domain):
    host = normalize_host(host)
    official_domain = normalize_host(official_domain)

    if not host or not official_domain:
        return None

    if host == official_domain:
        return "Exact official-domain match"

    if host.endswith("." + official_domain):
        return "Subdomain match under official domain"

    return None


def find_claimed_source(url):
    url = url.lower()

    for row in OFFICIAL_SOURCES:

        keywords = [
            keyword.strip().lower()
            for keyword in row["keywords"].split(";")
            if keyword.strip()
        ]

        for keyword in keywords:

            if keyword in url:
                return row

    return None


def evaluate_url_security(url, label="Original URL"):
    report = {
        "score": 0,
        "checks": [],
        "reasons": [],
        "valid": False,
        "domain": "",
        "score_events": [],
    }

    if not url:
        return report

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        report["reasons"].append(f"Invalid {label.lower()} format.")
        return report

    report["valid"] = True
    report["domain"] = normalize_host(parsed.hostname)

    if parsed.scheme == "https":
        report["checks"].append((f"{label} HTTPS", "Passed", "good"))
    else:
        report["checks"].append((f"{label} HTTPS", "Not used", "bad"))
        report["reasons"].append("The link does not use HTTPS.")
        report["score"] += 15
        report["score_events"].append({
            "label": "HTTPS used",
            "points": 15,
            "reason": "The link does not use HTTPS.",
            "status": "bad",
        })

    host = normalize_host(parsed.hostname)

    if is_ip_address(host):
        report["checks"].append((f"{label} IP address", "Detected", "bad"))
        report["reasons"].append(
            "The URL uses an IP address instead of a normal domain."
        )
        report["score"] += 20
        report["score_events"].append({
            "label": "IP address used",
            "points": 20,
            "reason": "The URL uses an IP address instead of a normal domain.",
            "status": "bad",
        })
    else:
        report["checks"].append((f"{label} Domain format", "Normal", "good"))

    try:
        port = parsed.port
    except ValueError:
        port = None

    if port and port not in (80, 443):
        report["checks"].append((f"{label} Port", str(port), "bad"))
        report["reasons"].append("An unusual port is present.")
        report["score"] += 10
        report["score_events"].append({
            "label": "Unusual port",
            "points": 10,
            "reason": "An unusual port is present.",
            "status": "bad",
        })
    else:
        report["checks"].append((f"{label} Port", "Standard", "good"))

    lower_url = url.lower()
    suspicious_found = [
        word
        for word in SUSPICIOUS_WORDS
        if word in lower_url
    ]

    if len(suspicious_found) >= 3:
        report["score"] += 12
        report["reasons"].append(
            "Several security-sensitive keywords appear in the URL."
        )
        report["checks"].append((f"{label} URL pattern", "Suspicious", "bad"))
        report["score_events"].append({
            "label": "Suspicious keyword pattern",
            "points": 12,
            "reason": "Several security-sensitive keywords appear in the URL.",
            "status": "bad",
        })
    else:
        report["checks"].append((f"{label} URL pattern", "No major pattern found", "good"))

    return report


def analyze_url(url):

    result = {
        "input_url": url,
        "valid": False,
        "risk_score": 100,
        "level": "HIGH RISK",
        "reasons": [],
        "checks": [],
        "risk_factors": [],
        "redirect_chain": [],
        "final_url": "",
        "final_domain": "",
        "claimed_source": None,
        "official_source": None,
        "official_verified": False,
        "official_match_rule": "No official-domain match found.",
        "comparison_status": "No comparison available.",
        "destination_warning": "No hidden destination warning detected.",
        "official_status_text": "Official verification not run yet.",
        "redirect_blocked_reason": "",
    }

    if not url:
        result["reasons"].append("No URL was entered.")
        return result

    if not url.startswith(("http://", "https://")):
        url = "https://" + url
        result["input_url"] = url

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        result["reasons"].append("Invalid URL format.")
        return result

    result["valid"] = True

    score = 0
    original_security = evaluate_url_security(url, "Original URL")
    score += original_security["score"]
    result["checks"].extend(original_security["checks"])
    result["reasons"].extend(original_security["reasons"])
    result["risk_factors"].extend(original_security["score_events"])

    claimed = find_claimed_source(url)
    result["claimed_source"] = claimed

    if claimed:
        result["checks"].append(
            ("Claimed organization", claimed["organization"], "info")
        )

    current = url
    chain = [current]
    redirect_count = 0
    visited = {current}

    session = requests.Session()
    session.headers.update({
        "User-Agent": "InvestIQ-Demo/1.0"
    })

    try:
        while True:
            parsed_current = urlparse(current)

            if (
                parsed_current.scheme not in ("http", "https")
                or not parsed_current.hostname
            ):
                break

            hostname = parsed_current.hostname
            if not validate_destination_hostname(
                hostname,
                "URL",
                result["reasons"],
                result["checks"],
                result["risk_factors"],
            ):
                result["redirect_blocked_reason"] = (
                    "The URL resolves to an unsafe private, loopback, link-local, or reserved address."
                )
                result["reasons"].append(result["redirect_blocked_reason"])
                score += 25
                break

            response = session.get(
                current,
                allow_redirects=False,
                timeout=TIMEOUT,
                stream=True,
            )
            location = response.headers.get("Location")
            response.close()

            if not location:
                break

            location = str(location).strip()
            if not location:
                result["redirect_blocked_reason"] = "The redirect Location header was empty or malformed."
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", "Blocked", "bad"))
                result["risk_factors"].append({
                    "label": "Malformed redirect",
                    "points": 20,
                    "reason": result["redirect_blocked_reason"],
                    "status": "bad",
                })
                score += 20
                break

            if redirect_count >= MAX_REDIRECTS:
                result["redirect_blocked_reason"] = (
                    f"Redirect limit reached after {MAX_REDIRECTS} redirects. "
                    f"The system stopped before following a {MAX_REDIRECTS + 1}th redirect."
                )
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", f"Limit reached at {MAX_REDIRECTS}", "warn"))
                result["risk_factors"].append({
                    "label": "Redirect limit reached",
                    "points": 0,
                    "reason": result["redirect_blocked_reason"],
                    "status": "warn",
                })
                break

            parsed_location = urlparse(location)
            if parsed_location.scheme and parsed_location.scheme not in ("http", "https"):
                result["redirect_blocked_reason"] = (
                    f"Malformed redirect: unsupported scheme '{parsed_location.scheme}' in Location header."
                )
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", "Blocked", "bad"))
                result["risk_factors"].append({
                    "label": "Malformed redirect",
                    "points": 20,
                    "reason": result["redirect_blocked_reason"],
                    "status": "bad",
                })
                score += 20
                break

            next_url = urljoin(current, location)
            next_parsed = urlparse(next_url)
            if next_parsed.scheme not in ("http", "https") or not next_parsed.hostname:
                result["redirect_blocked_reason"] = (
                    "Malformed redirect destination: the Location header does not resolve to a valid HTTP/HTTPS URL."
                )
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", "Blocked", "bad"))
                result["risk_factors"].append({
                    "label": "Malformed redirect",
                    "points": 20,
                    "reason": result["redirect_blocked_reason"],
                    "status": "bad",
                })
                score += 20
                break

            if next_url in visited:
                result["redirect_blocked_reason"] = "A redirect loop was detected before the destination could be trusted."
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", "Loop detected", "bad"))
                result["risk_factors"].append({
                    "label": "Redirect loop",
                    "points": 20,
                    "reason": result["redirect_blocked_reason"],
                    "status": "bad",
                })
                score += 20
                break

            if not validate_destination_hostname(
                next_parsed.hostname,
                "Redirect destination",
                result["reasons"],
                result["checks"],
                result["risk_factors"],
            ):
                result["redirect_blocked_reason"] = (
                    "The redirect destination resolves to an unsafe private, loopback, link-local, or reserved address."
                )
                result["reasons"].append(result["redirect_blocked_reason"])
                result["checks"].append(("Redirects", "Blocked", "bad"))
                if next_url not in chain:
                    chain.append(next_url)
                current = next_url
                break

            redirect_count += 1
            chain.append(next_url)
            visited.add(next_url)
            current = next_url

        result["redirect_chain"] = chain
        result["final_url"] = current
        result["final_domain"] = normalize_host(urlparse(current).hostname)

        if len(chain) > 1:
            result["checks"].append(
                ("Redirects", f"{len(chain) - 1} redirect(s)", "bad")
            )
            redirect_points = min(20, (len(chain) - 1) * 7)
            score += redirect_points
            result["risk_factors"].append({
                "label": "Redirect detected",
                "points": redirect_points,
                "reason": "The link redirects to another destination.",
                "status": "bad",
            })
            result["reasons"].append("The link redirects to another destination.")
        else:
            result["checks"].append(("Redirects", "None detected", "good"))

    except requests.RequestException:
        result["checks"].append(("Live redirect check", "Could not complete", "warn"))
        result["reasons"].append("The live destination could not be checked from this machine.")
        result["final_url"] = current
        result["final_domain"] = normalize_host(urlparse(current).hostname)

    if result["final_url"] and result["final_url"] != url:
        result["reasons"].append(
            "The original URL redirects to a different destination and the final destination was checked separately."
        )

        final_security = evaluate_url_security(result["final_url"], "Final destination")
        if final_security["valid"]:
            result["checks"].append(("Final destination URL", result["final_url"], "info"))
            result["checks"].extend(final_security["checks"])
            result["reasons"].extend(final_security["reasons"])
            result["risk_factors"].extend(final_security["score_events"])
            score += min(20, final_security["score"] // 2)

    final_domain = result["final_domain"]

    matching_sources = []
    for row in OFFICIAL_SOURCES:
        match_rule = official_domain_match_rule(final_domain, row["official_domain"])
        if match_rule:
            matching_sources.append((row, match_rule))

    if matching_sources:
        chosen_source, chosen_rule = matching_sources[0]
        result["official_verified"] = True
        result["official_match_rule"] = chosen_rule
        result["official_source"] = chosen_source
        result["official_status_text"] = (
            f"Verified official source: {chosen_source['organization']} "
            f"({chosen_source['official_domain']}) via {chosen_rule.lower()}"
        )

        result["checks"].append(
            ("Official domain", chosen_source["organization"], "good")
        )
        score = max(0, score - 35)
        result["risk_factors"].append({
            "label": "Official source verified",
            "points": -35,
            "reason": "The final domain matches a verified official source.",
            "status": "good",
        })
    else:
        result["official_match_rule"] = "No official-domain match found."
        result["official_status_text"] = (
            "Official source not found in the trusted database for the final destination."
        )

        result["checks"].append(
            ("Official domain", "Not in verified database", "bad")
        )
        result["reasons"].append(
            "The final domain is not in the verified official-source database."
        )
        score += 25
        result["risk_factors"].append({
            "label": "Unknown official source",
            "points": 25,
            "reason": "The final domain is not in the verified official-source database.",
            "status": "bad",
        })

    if claimed and not result["official_verified"]:
        result["comparison_status"] = (
            f"Claimed organization: {claimed['organization']}. Final destination does not match "
            f"the verified domain for that organization."
        )
        result["reasons"].append(
            f"The URL appears to mention {claimed['organization']}, but the final domain does not match its verified domain."
        )
        score += 10
        result["risk_factors"].append({
            "label": "Claimed source mismatch",
            "points": 10,
            "reason": result["comparison_status"],
            "status": "bad",
        })
    elif claimed and result["official_verified"]:
        result["comparison_status"] = (
            f"Claimed organization {claimed['organization']} matches the verified official domain."
        )
    else:
        result["comparison_status"] = "No organization claim was detected for this URL."

    if result["final_url"] and result["final_url"] != url:
        destination_domain = normalize_host(urlparse(result["final_url"]).hostname)
        result["destination_warning"] = (
            f"The original URL redirects to a different destination: {destination_domain}. "
            f"This final destination was checked separately for trust and safety."
        )
    else:
        result["destination_warning"] = "No hidden destination warning detected. The link does not redirect elsewhere."

    result["risk_score"] = max(0, min(100, score))

    if result["risk_score"] <= 25:
        result["level"] = "LOW RISK"
    elif result["risk_score"] <= 55:
        result["level"] = "SUSPICIOUS"
    else:
        result["level"] = "HIGH RISK"

    if not result["reasons"] and result["official_verified"]:
        result["reasons"].append("The final domain matches a verified official source.")

    return result