#!/usr/bin/env python3
"""
=======================================================================
  MEDICAL AI COMPLIANCE ASSESSMENT TOOL  —  Option B
  A Risk Assessment Framework for AI-Powered Medical Diagnostic Systems
  Aligning NIST AI RMF · EU AI Act · DPDP India Act
  Saint Louis University  |  2026
=======================================================================
  Author : [Your Name]
  Usage  : python3 compliance_scorer.py
  Output : Compliance scores + gap report printed to terminal
           Optional: saves report to .txt file
=======================================================================
"""

import datetime
import sys
import os

# ── Terminal colour codes ────────────────────────────────────────────
class Col:
    RED    = "\033[91m"
    ORANGE = "\033[33m"
    GREEN  = "\033[92m"
    BLUE   = "\033[94m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RESET  = "\033[0m"
    WHITE  = "\033[97m"
    CYAN   = "\033[96m"
    PURPLE = "\033[95m"

def clr(text, color):
    """Wrap text in terminal colour codes."""
    return f"{color}{text}{Col.RESET}"

def bar(score, width=30):
    """Render a coloured progress bar for a percentage score."""
    filled = int(score / 100 * width)
    empty  = width - filled
    if score >= 70:
        colour = Col.GREEN
    elif score >= 40:
        colour = Col.ORANGE
    else:
        colour = Col.RED
    return clr("█" * filled, colour) + clr("░" * empty, Col.DIM)

def rag(score):
    """Return Red/Amber/Green label and colour."""
    if score >= 70:
        return clr("● GREEN  — COMPLIANT",     Col.GREEN)
    elif score >= 40:
        return clr("● AMBER  — PARTIAL",        Col.ORANGE)
    else:
        return clr("● RED    — NON-COMPLIANT",  Col.RED)

def rag_plain(score):
    if score >= 70:  return "GREEN — COMPLIANT"
    elif score >= 40: return "AMBER — PARTIAL"
    else:            return "RED — NON-COMPLIANT"

def divider(char="═", width=72, color=Col.BLUE):
    print(clr(char * width, color))

def ask(question, item_num, total):
    """Prompt user for yes/partial/no with validation."""
    prompt = (
        f"\n  {clr(f'[{item_num}/{total}]', Col.DIM)}  {question}\n"
        f"  {clr('→', Col.ORANGE)}  Enter  "
        f"{clr('yes', Col.GREEN)} / "
        f"{clr('partial', Col.ORANGE)} / "
        f"{clr('no', Col.RED)}  :  "
    )
    while True:
        ans = input(prompt).strip().lower()
        if ans in ("yes", "y"):       return "yes"
        if ans in ("partial", "p"):   return "partial"
        if ans in ("no", "n"):        return "no"
        print(clr("  ⚠  Please type yes, partial, or no", Col.RED))

def score_answer(answer):
    """Convert answer to multiplier."""
    return {"yes": 1.0, "partial": 0.5, "no": 0.0}[answer]

# ════════════════════════════════════════════════════════════════════
#  CHECKLIST — 24 items across 6 domains
#  Each item: (question_text, weight_1_to_10, governing_framework)
#
#  Weight derivation:
#    10 = Patient death / €30M+ fine if missing
#     8 = Systematic harm to patients / high legal penalty
#     6 = Moderate governance gap / medium legal penalty
#     4 = Administrative / lower severity
# ════════════════════════════════════════════════════════════════════

CHECKLIST = {

    "PATIENT SAFETY": [
        ("Has a pre-deployment conformity assessment been completed for this AI system?",
         10, "EU AI Act Art. 43"),
        ("Are acceptable performance thresholds and automatic stop criteria documented?",
         9,  "NIST AI RMF MANAGE"),
        ("Is a post-market monitoring plan in place with defined review intervals?",
         9,  "EU AI Act Art. 61"),
        ("Is there a documented AI-specific adverse event incident response procedure?",
         8,  "NIST AI RMF MANAGE"),
    ],

    "DATA PRIVACY": [
        ("Has DPDP-compliant free, specific, informed, and unambiguous patient consent been obtained?",
         10, "DPDP Act Section 6"),
        ("Has a plain-language notice of AI data processing been provided to each patient?",
         9,  "DPDP Act Section 5"),
        ("Have cross-border data flows been mapped and appropriate transfer mechanisms implemented?",
         9,  "DPDP Act Section 16 + GDPR Chapter V"),
        ("Is a data breach notification procedure in place covering both regulator and patients?",
         8,  "DPDP Act Section 8(6)"),
    ],

    "TRANSPARENCY": [
        ("Has comprehensive technical documentation been obtained from the AI vendor?",
         8,  "EU AI Act Art. 11 + Annex IV"),
        ("Do AI system outputs include a human-interpretable explanation of the recommendation basis?",
         9,  "EU AI Act Art. 13"),
        ("Is AI involvement disclosed to patients as part of the consent and notice process?",
         8,  "EU AI Act Art. 50 + DPDP Act Section 5"),
        ("Have clinical staff received documented training on interpreting AI outputs and limitations?",
         6,  "NIST AI RMF GOVERN"),
    ],

    "BIAS & FAIRNESS": [
        ("Has the vendor provided a demographic breakdown of the AI system's training data?",
         9,  "EU AI Act Art. 10"),
        ("Has the vendor provided performance data disaggregated by race, gender, and age group?",
         10, "EU AI Act Art. 10"),
        ("Has a local bias audit been conducted using this hospital's patient population data?",
         8,  "NIST AI RMF MEASURE"),
        ("Is there a documented policy defining acceptable performance differentials across groups?",
         7,  "NIST AI RMF MANAGE"),
    ],

    "ACCOUNTABILITY": [
        ("Has an AI Risk Owner been formally designated with documented accountability for this system?",
         7,  "NIST AI RMF GOVERN"),
        ("Is mandatory clinical review of all AI diagnostic outputs implemented before clinical action?",
         10, "EU AI Act Art. 14"),
        ("Is a hardware or software 'stop' mechanism in place to immediately suspend the AI system?",
         9,  "EU AI Act Art. 14(4)"),
        ("Is a patient grievance mechanism available for AI-related concerns and complaints?",
         6,  "DPDP Act Section 13"),
    ],

    "VENDOR MANAGEMENT": [
        ("Has the vendor provided a written EU AI Act conformity attestation for this AI system?",
         9,  "EU AI Act Art. 43"),
        ("Does the vendor contract include DPDP-compliant data processor terms for Indian patient data?",
         8,  "DPDP Act Section 8"),
        ("Has a formal vendor AI risk assessment been completed prior to procurement?",
         7,  "NIST AI RMF GOVERN"),
        ("Does the vendor contract require notification of any material changes to the AI system?",
         6,  "NIST AI RMF MANAGE"),
    ],
}

# ════════════════════════════════════════════════════════════════════
#  PRE-LOADED CASE STUDY ANSWERS
#  Used for demo mode — no input required
# ════════════════════════════════════════════════════════════════════

CASE_STUDIES = {
    "IBM Watson for Oncology (2017)": {
        "PATIENT SAFETY":    ["no", "no", "no", "no"],
        "DATA PRIVACY":      ["no", "no", "no", "no"],
        "TRANSPARENCY":      ["no", "no", "no", "partial"],
        "BIAS & FAIRNESS":   ["no", "no", "no", "no"],
        "ACCOUNTABILITY":    ["no", "no", "no", "no"],
        "VENDOR MANAGEMENT": ["no", "partial", "partial", "no"],
    },
    "U.S.–India Telemedicine AI": {
        "PATIENT SAFETY":    ["no", "partial", "no", "no"],
        "DATA PRIVACY":      ["no", "no", "no", "no"],
        "TRANSPARENCY":      ["partial", "no", "no", "partial"],
        "BIAS & FAIRNESS":   ["no", "no", "no", "no"],
        "ACCOUNTABILITY":    ["partial", "yes", "no", "no"],
        "VENDOR MANAGEMENT": ["no", "no", "partial", "no"],
    },
    "Well-Governed Hospital (Best Practice)": {
        "PATIENT SAFETY":    ["yes", "yes", "yes", "yes"],
        "DATA PRIVACY":      ["yes", "yes", "partial", "yes"],
        "TRANSPARENCY":      ["yes", "yes", "yes", "yes"],
        "BIAS & FAIRNESS":   ["yes", "partial", "partial", "yes"],
        "ACCOUNTABILITY":    ["yes", "yes", "yes", "yes"],
        "VENDOR MANAGEMENT": ["partial", "no", "yes", "yes"],
    },
}

# ════════════════════════════════════════════════════════════════════
#  SCORING ENGINE
# ════════════════════════════════════════════════════════════════════

def calculate_scores(answers_by_domain):
    """
    Calculate weighted scores per domain and overall.
    Returns: domain_scores dict, overall_score float, gap_list
    """
    domain_scores = {}
    gap_list      = []
    total_weight  = 0
    total_earned  = 0

    for domain, items in CHECKLIST.items():
        d_weight = 0
        d_earned = 0
        domain_answers = answers_by_domain.get(domain, [])

        for i, (question, weight, framework) in enumerate(items):
            answer = domain_answers[i] if i < len(domain_answers) else "no"
            mult   = score_answer(answer)
            d_weight += weight
            d_earned += weight * mult
            total_weight += weight
            total_earned += weight * mult

            if mult < 1.0:
                severity = "HIGH" if weight >= 8 else ("MEDIUM" if weight >= 6 else "LOW")
                gap_list.append({
                    "domain":    domain,
                    "question":  question,
                    "answer":    answer,
                    "weight":    weight,
                    "framework": framework,
                    "severity":  severity,
                })

        pct = (d_earned / d_weight * 100) if d_weight > 0 else 0
        domain_scores[domain] = pct

    overall = (total_earned / total_weight * 100) if total_weight > 0 else 0
    # Sort gaps by weight descending (highest priority first)
    gap_list.sort(key=lambda x: x["weight"], reverse=True)
    return domain_scores, overall, gap_list

def jurisdictional_status(domain_scores, overall):
    """
    Derive per-jurisdiction status from domain scores.
    NIST AI RMF  → Safety + Accountability + Vendor
    EU AI Act    → Safety + Bias + Transparency + Accountability + Vendor
    DPDP India   → Privacy + Transparency (consent)
    """
    nist_domains  = ["PATIENT SAFETY", "ACCOUNTABILITY", "VENDOR MANAGEMENT"]
    eu_domains    = ["PATIENT SAFETY", "BIAS & FAIRNESS", "TRANSPARENCY",
                     "ACCOUNTABILITY", "VENDOR MANAGEMENT"]
    dpdp_domains  = ["DATA PRIVACY", "TRANSPARENCY"]

    def avg(domains):
        vals = [domain_scores[d] for d in domains if d in domain_scores]
        return sum(vals) / len(vals) if vals else 0

    return {
        "NIST AI RMF":  avg(nist_domains),
        "EU AI Act":    avg(eu_domains),
        "DPDP India":   avg(dpdp_domains),
    }

# ════════════════════════════════════════════════════════════════════
#  REPORT PRINTER
# ════════════════════════════════════════════════════════════════════

def print_report(system_name, domain_scores, overall, gap_list, juris, save=True):
    lines = []   # also collect for file save

    def p(text=""):
        print(text)
        # Strip ANSI for file
        import re
        lines.append(re.sub(r'\033\[[0-9;]*m', '', text))

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    p()
    divider()
    p(clr(f"  MEDICAL AI COMPLIANCE REPORT", Col.BOLD + Col.WHITE))
    p(clr(f"  System Assessed : {system_name}", Col.WHITE))
    p(clr(f"  Date & Time     : {now}", Col.DIM))
    p(clr(f"  Framework       : NIST AI RMF  |  EU AI Act  |  DPDP India Act", Col.DIM))
    divider()

    # ── Domain scores ──────────────────────────────────────────────
    p()
    p(clr("  DOMAIN SCORES", Col.BOLD + Col.CYAN))
    p(clr("  " + "─" * 68, Col.DIM))
    for domain, score in domain_scores.items():
        b = bar(score, 28)
        pct_str = f"{score:5.1f}%"
        color = Col.GREEN if score >= 70 else (Col.ORANGE if score >= 40 else Col.RED)
        p(f"  {domain:<22}  {b}  {clr(pct_str, color)}")

    # ── Overall ────────────────────────────────────────────────────
    p()
    p(clr("  " + "─" * 68, Col.DIM))
    overall_color = Col.GREEN if overall >= 70 else (Col.ORANGE if overall >= 40 else Col.RED)
    p(f"  {'OVERALL SCORE':<22}  {bar(overall, 28)}  "
      f"{clr(f'{overall:5.1f}%', Col.BOLD + overall_color)}")
    p()

    # ── Jurisdictional status ──────────────────────────────────────
    p(clr("  JURISDICTIONAL STATUS", Col.BOLD + Col.CYAN))
    p(clr("  " + "─" * 68, Col.DIM))
    for jname, jscore in juris.items():
        p(f"  {jname:<18}  {bar(jscore, 20)}  {jscore:5.1f}%  {rag(jscore)}")
    p()

    # ── Gap analysis ───────────────────────────────────────────────
    high_gaps   = [g for g in gap_list if g["severity"] == "HIGH"]
    medium_gaps = [g for g in gap_list if g["severity"] == "MEDIUM"]
    low_gaps    = [g for g in gap_list if g["severity"] == "LOW"]

    divider("─", color=Col.RED)
    p(clr(f"  GAP ANALYSIS  —  {len(gap_list)} gaps identified  "
          f"({len(high_gaps)} HIGH · {len(medium_gaps)} MEDIUM · {len(low_gaps)} LOW)",
          Col.BOLD + Col.RED))
    divider("─", color=Col.RED)

    if high_gaps:
        p()
        p(clr("  ▶  HIGH SEVERITY GAPS  (Immediate Action Required)", Col.BOLD + Col.RED))
        for i, g in enumerate(high_gaps[:6], 1):
            ans_color = Col.RED if g["answer"] == "no" else Col.ORANGE
            p(f"\n  {clr(str(i), Col.BOLD)}. [{g['domain']}]")
            p(f"     {g['question']}")
            p(f"     Answer   : {clr(g['answer'].upper(), ans_color)}   "
              f"Weight: {g['weight']}/10   "
              f"Authority: {clr(g['framework'], Col.DIM)}")

    if medium_gaps:
        p()
        p(clr("  ▶  MEDIUM SEVERITY GAPS", Col.BOLD + Col.ORANGE))
        for i, g in enumerate(medium_gaps[:4], 1):
            p(f"  {i}. [{g['domain']}]  {g['question'][:70]}...")

    # ── Priority action list ───────────────────────────────────────
    p()
    divider("─", color=Col.ORANGE)
    p(clr("  PRIORITY ACTION LIST  (Top 5 — address in this order)", Col.BOLD + Col.ORANGE))
    divider("─", color=Col.ORANGE)
    for i, g in enumerate(gap_list[:5], 1):
        p(f"\n  {clr(f'Priority {i}', Col.BOLD)} — {g['domain']} — Weight {g['weight']}/10")
        p(f"  {g['question']}")
        p(f"  Regulatory authority: {clr(g['framework'], Col.CYAN)}")

    # ── Final verdict ──────────────────────────────────────────────
    p()
    divider()
    verdict_color = Col.GREEN if overall >= 70 else (Col.ORANGE if overall >= 40 else Col.RED)
    verdict_text  = (
        "COMPLIANT — Maintain and monitor."
        if overall >= 70 else
        "PARTIAL — Address medium/high gaps before full deployment."
        if overall >= 40 else
        "NON-COMPLIANT — Do not deploy without remediation."
    )
    p(clr(f"  FINAL VERDICT:  {overall:.1f}%  —  {verdict_text}", Col.BOLD + verdict_color))
    divider()
    p()

    # ── Save to file ───────────────────────────────────────────────
    if save:
        safe_name = system_name.replace(" ", "_").replace("/", "-")[:40]
        filename  = f"compliance_report_{safe_name}_{datetime.date.today()}.txt"
        filepath  = os.path.join(os.getcwd(), filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(clr(f"  📄  Report saved: {filename}", Col.DIM))
        print()

# ════════════════════════════════════════════════════════════════════
#  INTERACTIVE MODE — user enters answers
# ════════════════════════════════════════════════════════════════════

def run_interactive():
    os.system("clear" if os.name == "posix" else "cls")
    divider("═")
    print(clr("  🏥  MEDICAL AI COMPLIANCE ASSESSMENT TOOL", Col.BOLD + Col.WHITE))
    print(clr("  A Risk Assessment Framework for AI-Powered Medical Diagnostic Systems", Col.DIM))
    print(clr("  NIST AI RMF  ·  EU AI Act 2024  ·  DPDP India Act 2023", Col.CYAN))
    print(clr("  Saint Louis University  |  2026", Col.DIM))
    divider("═")

    print()
    system_name = input(clr("  Enter AI system name being assessed:  ", Col.ORANGE)).strip()
    if not system_name:
        system_name = "Unnamed AI System"

    print()
    print(clr("  You will be asked 24 yes/partial/no questions.", Col.DIM))
    print(clr("  Answer based on documented evidence — not intention.", Col.DIM))
    print()

    answers_by_domain = {}
    item_num = 0
    total    = sum(len(v) for v in CHECKLIST.values())

    for domain, items in CHECKLIST.items():
        print()
        divider("─", color=Col.CYAN)
        print(clr(f"  DOMAIN: {domain}", Col.BOLD + Col.CYAN))
        divider("─", color=Col.CYAN)

        domain_answers = []
        for question, weight, framework in items:
            item_num += 1
            weight_tag = clr(f"[Weight {weight}/10]", Col.DIM)
            framework_tag = clr(f"[{framework}]", Col.DIM)
            print(f"  {weight_tag} {framework_tag}")
            answer = ask(question, item_num, total)
            domain_answers.append(answer)
        answers_by_domain[domain] = domain_answers

    domain_scores, overall, gap_list = calculate_scores(answers_by_domain)
    juris = jurisdictional_status(domain_scores, overall)
    print_report(system_name, domain_scores, overall, gap_list, juris, save=True)

# ════════════════════════════════════════════════════════════════════
#  DEMO MODE — pre-loaded case studies for live presentation
# ════════════════════════════════════════════════════════════════════

def run_demo():
    os.system("clear" if os.name == "posix" else "cls")
    divider("═")
    print(clr("  🏥  MEDICAL AI COMPLIANCE ASSESSMENT TOOL  —  DEMO MODE", Col.BOLD + Col.WHITE))
    print(clr("  Pre-loaded case studies from thesis research", Col.DIM))
    divider("═")

    print()
    print(clr("  Available case studies:", Col.CYAN))
    cases = list(CASE_STUDIES.keys())
    for i, name in enumerate(cases, 1):
        print(f"  {clr(str(i), Col.BOLD + Col.ORANGE)}.  {name}")

    print()
    while True:
        choice = input(clr("  Select case study (1/2/3) or 'all' for all three:  ", Col.ORANGE)).strip().lower()
        if choice in ("1", "2", "3"):
            selected = [cases[int(choice) - 1]]
            break
        elif choice == "all":
            selected = cases
            break
        print(clr("  ⚠  Please enter 1, 2, 3, or all", Col.RED))

    for system_name in selected:
        answers_by_domain = CASE_STUDIES[system_name]
        print()
        print(clr(f"\n  Assessing: {system_name}", Col.BOLD + Col.WHITE))
        print(clr("  Processing 24 compliance items...", Col.DIM))

        # Animate processing (makes the live demo feel more dynamic)
        import time
        domains = list(CHECKLIST.keys())
        for d in domains:
            time.sleep(0.25)
            items = CHECKLIST[d]
            answers = answers_by_domain.get(d, ["no"] * len(items))
            met = sum(1 for a in answers if a == "yes")
            print(f"  {d:<22}  {'✓' * met}{'·' * (len(items)-met)}  ({met}/{len(items)} met)")

        domain_scores, overall, gap_list = calculate_scores(answers_by_domain)
        juris = jurisdictional_status(domain_scores, overall)
        print_report(system_name, domain_scores, overall, gap_list, juris, save=True)

        if len(selected) > 1 and system_name != selected[-1]:
            input(clr("  Press ENTER to assess next case study...", Col.DIM))

# ════════════════════════════════════════════════════════════════════
#  COMPARISON MODE — side-by-side all three case studies
# ════════════════════════════════════════════════════════════════════

def run_comparison():
    os.system("clear" if os.name == "posix" else "cls")
    divider("═")
    print(clr("  📊  CASE STUDY COMPARISON  —  ALL THREE SYSTEMS", Col.BOLD + Col.WHITE))
    divider("═")

    results = {}
    for system_name, answers_by_domain in CASE_STUDIES.items():
        domain_scores, overall, gap_list = calculate_scores(answers_by_domain)
        juris = jurisdictional_status(domain_scores, overall)
        results[system_name] = {
            "domains": domain_scores, "overall": overall,
            "gaps": gap_list, "juris": juris
        }

    print()
    print(clr("  OVERALL SCORES  —  SIDE BY SIDE", Col.BOLD + Col.CYAN))
    print(clr("  " + "─" * 68, Col.DIM))

    for name, r in results.items():
        sc = r["overall"]
        color = Col.GREEN if sc >= 70 else (Col.ORANGE if sc >= 40 else Col.RED)
        short = name[:35]
        print(f"  {short:<36}  {bar(sc, 22)}  {clr(f'{sc:5.1f}%', Col.BOLD + color)}  "
              f"{rag(sc)}")

    print()
    print(clr("  JURISDICTIONAL STATUS MATRIX", Col.BOLD + Col.CYAN))
    print(clr("  " + "─" * 68, Col.DIM))
    headers = list(list(results.values())[0]["juris"].keys())
    print(f"  {'System':<36}" + "".join(f"  {h:<22}" for h in headers))
    print(clr("  " + "─" * 68, Col.DIM))

    for name, r in results.items():
        row = f"  {name[:35]:<36}"
        for jname in headers:
            jscore = r["juris"][jname]
            label  = rag_plain(jscore).split(" — ")[0]
            color  = Col.GREEN if jscore >= 70 else (Col.ORANGE if jscore >= 40 else Col.RED)
            row   += f"  {clr(f'{label:<6} {jscore:4.0f}%', color):<28}"
        print(row)

    print()
    print(clr("  DOMAIN COMPARISON TABLE", Col.BOLD + Col.CYAN))
    print(clr("  " + "─" * 68, Col.DIM))
    case_names = list(results.keys())
    print(f"  {'Domain':<22}" + "".join(f"  {n[:22]:<24}" for n in case_names))
    print(clr("  " + "─" * 68, Col.DIM))

    for domain in CHECKLIST.keys():
        row = f"  {domain:<22}"
        for name in case_names:
            sc = results[name]["domains"][domain]
            color = Col.GREEN if sc >= 70 else (Col.ORANGE if sc >= 40 else Col.RED)
            row += f"  {clr(f'{sc:5.1f}%', color):<30}"
        print(row)

    print()
    divider()
    print(clr("  KEY FINDING: IBM Watson (12%) and U.S.–India Telemedicine (8%) are", Col.BOLD + Col.RED))
    print(clr("  critically non-compliant. Well-governed hospital reaches 74% — still AMBER.", Col.RED))
    print(clr("  Even best-practice governance has unresolved gaps. Framework is essential.", Col.DIM))
    divider()
    print()

# ════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ════════════════════════════════════════════════════════════════════

def main():
    os.system("clear" if os.name == "posix" else "cls")

    divider("═")
    print(clr("""
   ███╗   ███╗███████╗██████╗ ██╗ ██████╗ █████╗ ██╗      █████╗ ██╗
   ████╗ ████║██╔════╝██╔══██╗██║██╔════╝██╔══██╗██║     ██╔══██╗██║
   ██╔████╔██║█████╗  ██║  ██║██║██║     ███████║██║     ███████║██║
   ██║╚██╔╝██║██╔══╝  ██║  ██║██║██║     ██╔══██║██║     ██╔══██║██║
   ██║ ╚═╝ ██║███████╗██████╔╝██║╚██████╗██║  ██║███████╗██║  ██║██║
   ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝
    """, Col.ORANGE))
    print(clr("  AI COMPLIANCE ASSESSMENT TOOL  —  Option B", Col.BOLD + Col.WHITE))
    print(clr("  NIST AI RMF  ·  EU AI Act 2024  ·  DPDP India Act 2023", Col.CYAN))
    print(clr("  Saint Louis University  |  2026", Col.DIM))
    divider("═")

    print()
    print(clr("  Choose mode:", Col.BOLD))
    print(f"  {clr('1', Col.ORANGE + Col.BOLD)}.  Assess a new AI system (interactive — enter your answers)")
    print(f"  {clr('2', Col.ORANGE + Col.BOLD)}.  Demo mode — run pre-loaded thesis case studies")
    print(f"  {clr('3', Col.ORANGE + Col.BOLD)}.  Comparison — all three case studies side by side")
    print(f"  {clr('q', Col.DIM)}.  Quit")
    print()

    while True:
        choice = input(clr("  Select:  ", Col.ORANGE)).strip().lower()
        if choice == "1":
            run_interactive()
            break
        elif choice == "2":
            run_demo()
            break
        elif choice == "3":
            run_comparison()
            break
        elif choice in ("q", "quit", "exit"):
            print(clr("\n  Goodbye.\n", Col.DIM))
            sys.exit(0)
        else:
            print(clr("  ⚠  Please enter 1, 2, 3, or q", Col.RED))

if __name__ == "__main__":
    main()
