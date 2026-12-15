# """Convert the PromptCloud Naukri sample (2019 job postings) into the 9-column schema.
# Usage: git clone https://github.com/mrmaheshrajput/edanaukri && python build_real_dataset.py edanaukri/data.csv
# Adds min_experience_years so you can filter. Degree, course and match_weight are NOT in the source, so they stay blank."""
# import re, sys, pandas as pd

# COLS = "record_id,degree_level,graduation_course,core_skills,soft_skills,tools_certifications,career_path,industry_domain,match_weight".split(",")

# MAX_MIN_EXP = 3  # filter on min_experience_years afterwards for stricter entry-level

# def vocab(spec):  # "Canonical=alias,alias; ..." -> {alias: Canonical}
#     out = {}
#     for item in filter(None, (x.strip() for x in spec.split(";"))):
#         name, _, al = item.partition("=")
#         for a in [name] + al.split(","):
#             if a.strip(): out[a.strip().lower()] = name.strip()
#     return out

# CORE = vocab("""
# Sales=selling,sales executive activities,sales process,sales strategy,sales management; B2B Sales=b2b,corporate sales; Direct Sales=field sales; Inside Sales=telesales,tele sales,telecalling,telemarketing,tele caller,telecaller;
# Outbound Calling=outbound,outbound sales,cold calling,calling,outbound process; Inbound Support=inbound,inbound calls,inbound process,inbound voice process;
# Customer Service=customer support,customer care,customer relationship,customer experience,customer satisfaction; Technical Support=tech support,help desk,helpdesk,desktop support,application support;
# Lead Generation; Business Development; Channel Sales; Cross Selling; Retail Sales; Insurance Sales=life insurance,insurance,health insurance; Account Management=client servicing,client relationship,relationship management;
# Marketing; Digital Marketing=online marketing,internet marketing; SEO=search engine optimization; SEM=ppc; Social Media Marketing=social media; Email Marketing; Market Research; Content Writing=content writer,writing; Branding;
# Recruitment=hiring,sourcing,screening,bulk hiring,staffing; Talent Acquisition; IT Recruitment=technical recruitment; HR Operations=hr,human resources,human resource management,hr policies; Payroll; Interviewing;
# Accounting=accounts; Taxation=tds; GST; Auditing; Reconciliation; Accounts Payable; Accounts Receivable; Billing; Finance=financial services; Banking; Risk Management; Compliance; Budgeting; Forecasting; Mutual Funds;
# Data Analysis=analytics; Business Analysis=business analyst; Business Intelligence; MIS Reporting=mis; Data Entry=typing; Data Management; Machine Learning;
# SQL; Python; Java=core java; JavaScript=java script; HTML=html5,xhtml; CSS=css3; PHP; C; C++; C#; .NET=asp.net,asp.net mvc; ASP.NET MVC=mvc; J2EE; JSP; XML; JSON; AJAX;
# REST APIs=rest,web services,api; Web Development=web technologies; Web Design=web designing; Android Development=android,android sdk; iOS Development=ios,iphone;
# Object-Oriented Programming=oops; Data Structures; Algorithms; Software Development=application development,coding,programming; Debugging; Software Testing=testing; Manual Testing; Automation Testing; Unit Testing;
# Database Management=database,rdbms; NoSQL; Networking; System Administration; Cloud Computing=cloud; Agile; SDLC; Project Management; Product Management;
# Graphic Design=graphic designing,graphics; UI/UX Design=ux,ui; Animation;
# Teaching; Counselling=counseling; Medical Coding; Nursing; Pharmacy; Microbiology; Biochemistry; Biotechnology;
# Quality Control=quality,quality check,quality assurance,qa; Mechanical Engineering=mechanical; Electrical Engineering=electricals; Electronics; Hardware; Maintenance; Production; Research; Training=trainer; Hospitality=hotel management; Consulting;
# Operations; Vendor Management; Procurement; Supply Chain; Logistics; Administration; Documentation
# """)
# SOFT = vocab("""
# Communication=communication skills,good communication,verbal communication,written communication,english communication; Analytical Thinking=analytical,analytical skills;
# Problem Solving; Interpersonal Skills; Time Management; Teamwork=team player; Leadership=team management,team leading; Presentation=presentation skills; Negotiation=negotiation skills
# """)
# TOOLS = vocab("""
# MS Excel=excel,advanced excel; MS Office; PowerPoint=ms powerpoint; Tally=tally erp; SAP; ERP; CRM; Salesforce; MySQL; Oracle; SQL Server=ms sql; MongoDB; SQLite;
# jQuery; Bootstrap; AngularJS; React=react.js,reactjs; Node.js=nodejs; Spring; Hibernate; Struts; Laravel; CodeIgniter; WordPress; Magento; Drupal; Joomla; WCF;
# Git; JIRA; Selenium; AWS; Linux; Unix; Windows; Active Directory; AutoCAD; Photoshop=adobe photoshop; Illustrator; CorelDRAW=corel draw; Google Analytics; Google Ads=google adwords;
# Six Sigma; PMP
# """)

# # Ordered: the first match wins.
# TITLES = [(p, n) for n, p in [
#  ("Data Scientist", r"data scien|machine learning"), ("Product Analyst", r"product analyst"),
#  ("Business Analyst", r"business analyst"), ("Financial Analyst", r"financ\w* analyst|equity|credit analyst"),
#  ("Market Research Analyst", r"research analyst|market research"), ("Data Analyst", r"data analy|analytics"),
#  ("MIS Executive", r"\bmis\b"), ("Mobile App Developer", r"android|\bios\b|mobile app"),
#  ("Full Stack Developer", r"full.?stack"), ("Frontend Developer", r"front.?end|ui developer|react|angular"),
#  ("Java Developer", r"\bjava\b|j2ee"), ("Python Developer", r"python"), (".NET Developer", r"\.net\b|dot ?net|\bc#"),
#  ("Web Developer", r"\bphp\b|wordpress|magento|drupal|web develop"), ("DevOps Engineer", r"devops|cloud engineer"),
#  ("QA Engineer", r"test engineer|tester|testing|qa engineer|software test"),
#  ("Technical Support Engineer", r"technical support|tech support|desktop support|help ?desk|it support"),
#  ("System Administrator", r"(system|network|linux|server) (admin|engineer)"),
#  ("UI/UX Designer", r"\bux\b|ui ?/ ?ux|ui design"), ("Web Designer", r"web design"), ("Graphic Designer", r"graphic|visuali[sz]er"),
#  ("Digital Marketing Executive", r"\bseo\b|digital market|social media|\bppc\b|online market"),
#  ("Content Writer", r"content (writer|developer)|copy ?writer"), ("Medical Coder", r"medical cod"),
#  ("Business Development Executive", r"business develop|\bbd[em]\b"), ("Telesales Executive", r"tele ?(call|sale|market)"),
#  ("Customer Support Executive", r"customer (care|support|service)|\bcsr\b|\bcce\b|voice|bpo|chat (process|support)|call cent"),
#  ("Sales Executive", r"\bsales\b"), ("Marketing Executive", r"marketing"),
#  ("HR Recruiter", r"recruit|talent acqui"), ("HR Executive", r"\bhr\b|human resource"),
#  ("Accountant", r"accountant|accounting|accounts"), ("Data Entry Operator", r"data entry"),
#  ("Teacher", r"teacher|faculty|tutor|lecturer|professor"), ("Counselor", r"counsel+or"),
#  ("Design Engineer", r"design engineer|\bcad\b"), ("Service Engineer", r"service engineer|maintenance engineer"),
#  ("Front Office Executive", r"reception|front (office|desk)"), ("Operations Executive", r"operations (executive|associate)|back office"),
#  ("Supply Chain Executive", r"purchase|procurement|supply chain|logistic"),
#  ("Finance Executive", r"finance executive"), ("Quality Control Executive", r"quality (control|assurance|executive)"),
#  ("Medical Representative", r"medical representative"), ("Nurse", r"\bnurs"),
#  ("Software Developer", r"software (developer|engineer)|programmer|\bdeveloper\b")]]
# SENIOR = r"\b(senior|sr|lead|head|director|principal|architect|manager|vp|president|chief)\b"
# DOMAINS = [("IT & Software", r"it-software|it-hardware"), ("BPO & ITeS", r"bpo|kpo"), ("BFSI", r"bank|insurance|accounting"),
#  ("Healthcare", r"medical|pharma|wellness"), ("E-Commerce", r"ecommerce"), ("Consulting", r"consulting"),
#  ("Recruitment & Staffing", r"recruitment"), ("Education", r"education"), ("Marketing & Advertising", r"advertising"),
#  ("Media & Entertainment", r"media|publishing|animation"), ("Travel & Hospitality", r"travel|aviation"),
#  ("Manufacturing", r"auto|industrial|chemical|textile|electr|semiconductor|fmcg|packaging|ceramic")]

# def match(rules, text, default=None):
#     return next((n for p, n in rules if re.search(p, text)), default)

# d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "edanaukri/data.csv")
# d["min_exp"] = d["Job Experience Required"].astype(str).str.extract(r"^\s*(\d+)")[0].astype(float)
# d = d[(d.min_exp <= MAX_MIN_EXP)].dropna(subset=["Job Title", "Key Skills"]).drop_duplicates(["Job Title", "Key Skills", "Industry"])
# dom = [(p, n) for n, p in DOMAINS]
# rows = []
# for _, r in d.iterrows():
#     title = r["Job Title"].lower()
#     if re.search(SENIOR, title): continue
#     career = match(TITLES, title) or match(TITLES, str(r["Role"]).lower())  # recruiter-chosen role as fallback
#     if not career: continue
#     tags = [t.strip().lower() for t in r["Key Skills"].split("|")]
#     pick = lambda v: ";".join(sorted({v[t] for t in tags if t in v and v[t].lower() != career.lower()}))
#     core, soft, tools = pick(CORE), pick(SOFT), pick(TOOLS)
#     if not (core or tools): continue
#     rows.append(["", "", "", core, soft, tools, career, match(dom, str(r["Industry"]).lower(), "Other"), "", int(r.min_exp)])
# out = pd.DataFrame(rows, columns=COLS + ["min_experience_years"])
# out["record_id"] = [f"REAL_{i:05d}" for i in range(1, len(out) + 1)]
# out.to_csv("naukri_early_career_real.csv", index=False)
# print("rows", len(out), "unique feature+label", len(out.drop_duplicates(COLS[3:8])), "classes", out.career_path.nunique())
# print(out.min_experience_years.value_counts().sort_index().to_string())
# print(out.industry_domain.value_counts().to_string())
# print("blank core", (out.core_skills=="").sum(), "blank soft", (out.soft_skills=="").sum(), "blank tools", (out.tools_certifications=="").sum())
"""Convert the PromptCloud Naukri sample (2019 job postings) into the 9-column schema using Polars.
Usage: git clone https://github.com/mrmaheshrajput/edanaukri && python build_real_dataset.py edanaukri/data.csv
Adds min_experience_years so you can filter. Degree, course and match_weight are NOT in the source, so they stay blank."""
import sys
from pathlib import Path
import polars as pl

COLS = "record_id,degree_level,graduation_course,core_skills,soft_skills,tools_certifications,career_path,industry_domain,match_weight".split(",")

MAX_MIN_EXP = 3  # filter on min_experience_years afterwards for stricter entry-level

def vocab(spec):  # "Canonical=alias,alias; ..." -> {alias: Canonical}
    out = {}
    for item in filter(None, (x.strip() for x in spec.split(";"))):
        name, _, al = item.partition("=")
        for a in [name] + al.split(","):
            if a.strip():
                out[a.strip().lower()] = name.strip()
    return out

CORE = vocab("""
Sales=selling,sales executive activities,sales process,sales strategy,sales management; B2B Sales=b2b,corporate sales; Direct Sales=field sales; Inside Sales=telesales,tele sales,telecalling,telemarketing,tele caller,telecaller;
Outbound Calling=outbound,outbound sales,cold calling,calling,outbound process; Inbound Support=inbound,inbound calls,inbound process,inbound voice process;
Customer Service=customer support,customer care,customer relationship,customer experience,customer satisfaction; Technical Support=tech support,help desk,helpdesk,desktop support,application support;
Lead Generation; Business Development; Channel Sales; Cross Selling; Retail Sales; Insurance Sales=life insurance,insurance,health insurance; Account Management=client servicing,client relationship,relationship management;
Marketing; Digital Marketing=online marketing,internet marketing; SEO=search engine optimization; SEM=ppc; Social Media Marketing=social media; Email Marketing; Market Research; Content Writing=content writer,writing; Branding;
Recruitment=hiring,sourcing,screening,bulk hiring,staffing; Talent Acquisition; IT Recruitment=technical recruitment; HR Operations=hr,human resources,human resource management,hr policies; Payroll; Interviewing;
Accounting=accounts; Taxation=tds; GST; Auditing; Reconciliation; Accounts Payable; Accounts Receivable; Billing; Finance=financial services; Banking; Risk Management; Compliance; Budgeting; Forecasting; Mutual Funds;
Data Analysis=analytics; Business Analysis=business analyst; Business Intelligence; MIS Reporting=mis; Data Entry=typing; Data Management; Machine Learning;
SQL; Python; Java=core java; JavaScript=java script; HTML=html5,xhtml; CSS=css3; PHP; C; C++; C#; .NET=asp.net,asp.net mvc; ASP.NET MVC=mvc; J2EE; JSP; XML; JSON; AJAX;
REST APIs=rest,web services,api; Web Development=web technologies; Web Design=web designing; Android Development=android,android sdk; iOS Development=ios,iphone;
Object-Oriented Programming=oops; Data Structures; Algorithms; Software Development=application development,coding,programming; Debugging; Software Testing=testing; Manual Testing; Automation Testing; Unit Testing;
Database Management=database,rdbms; NoSQL; Networking; System Administration; Cloud Computing=cloud; Agile; SDLC; Project Management; Product Management;
Graphic Design=graphic designing,graphics; UI/UX Design=ux,ui; Animation;
Teaching; Counselling=counseling; Medical Coding; Nursing; Pharmacy; Microbiology; Biochemistry; Biotechnology;
Quality Control=quality,quality check,quality assurance,qa; Mechanical Engineering=mechanical; Electrical Engineering=electricals; Electronics; Hardware; Maintenance; Production; Research; Training=trainer; Hospitality=hotel management; Consulting;
Operations; Vendor Management; Procurement; Supply Chain; Logistics; Administration; Documentation
""")

SOFT = vocab("""
Communication=communication skills,good communication,verbal communication,written communication,english communication; Analytical Thinking=analytical,analytical skills;
Problem Solving; Interpersonal Skills; Time Management; Teamwork=team player; Leadership=team management,team leading; Presentation=presentation skills; Negotiation=negotiation skills
""")

TOOLS = vocab("""
MS Excel=excel,advanced excel; MS Office; PowerPoint=ms powerpoint; Tally=tally erp; SAP; ERP; CRM; Salesforce; MySQL; Oracle; SQL Server=ms sql; MongoDB; SQLite;
jQuery; Bootstrap; AngularJS; React=react.js,reactjs; Node.js=nodejs; Spring; Hibernate; Struts; Laravel; CodeIgniter; WordPress; Magento; Drupal; Joomla; WCF;
Git; JIRA; Selenium; AWS; Linux; Unix; Windows; Active Directory; AutoCAD; Photoshop=adobe photoshop; Illustrator; CorelDRAW=corel draw; Google Analytics; Google Ads=google adwords;
Six Sigma; PMP
""")

# Ordered: the first match wins.
TITLES = [(p, n) for n, p in [
 ("Data Scientist", r"data scien|machine learning"), ("Product Analyst", r"product analyst"),
 ("Business Analyst", r"business analyst"), ("Financial Analyst", r"financ\w* analyst|equity|credit analyst"),
 ("Market Research Analyst", r"research analyst|market research"), ("Data Analyst", r"data analy|analytics"),
 ("MIS Executive", r"\bmis\b"), ("Mobile App Developer", r"android|\bios\b|mobile app"),
 ("Full Stack Developer", r"full.?stack"), ("Frontend Developer", r"front.?end|ui developer|react|angular"),
 ("Java Developer", r"\bjava\b|j2ee"), ("Python Developer", r"python"), (".NET Developer", r"\.net\b|dot ?net|\bc#"),
 ("Web Developer", r"\bphp\b|wordpress|magento|drupal|web develop"), ("DevOps Engineer", r"devops|cloud engineer"),
 ("QA Engineer", r"test engineer|tester|testing|qa engineer|software test"),
 ("Technical Support Engineer", r"technical support|tech support|desktop support|help ?desk|it support"),
 ("System Administrator", r"(system|network|linux|server) (admin|engineer)"),
 ("UI/UX Designer", r"\bux\b|ui ?/ ?ux|ui design"), ("Web Designer", r"web design"), ("Graphic Designer", r"graphic|visuali[sz]er"),
 ("Digital Marketing Executive", r"\bseo\b|digital market|social media|\bppc\b|online market"),
 ("Content Writer", r"content (writer|developer)|copy ?writer"), ("Medical Coder", r"medical cod"),
 ("Business Development Executive", r"business develop|\bbd[em]\b"), ("Telesales Executive", r"tele ?(call|sale|market)"),
 ("Customer Support Executive", r"customer (care|support|service)|\bcsr\b|\bcce\b|voice|bpo|chat (process|support)|call cent"),
 ("Sales Executive", r"\bsales\b"), ("Marketing Executive", r"marketing"),
 ("HR Recruiter", r"recruit|talent acqui"), ("HR Executive", r"\bhr\b|human resource"),
 ("Accountant", r"accountant|accounting|accounts"), ("Data Entry Operator", r"data entry"),
 ("Teacher", r"teacher|faculty|tutor|lecturer|professor"), ("Counselor", r"counsel+or"),
 ("Design Engineer", r"design engineer|\bcad\b"), ("Service Engineer", r"service engineer|maintenance engineer"),
 ("Front Office Executive", r"reception|front (office|desk)"), ("Operations Executive", r"operations (executive|associate)|back office"),
 ("Supply Chain Executive", r"purchase|procurement|supply chain|logistic"),
 ("Finance Executive", r"finance executive"), ("Quality Control Executive", r"quality (control|assurance|executive)"),
 ("Medical Representative", r"medical representative"), ("Nurse", r"\bnurs"),
 ("Software Developer", r"software (developer|engineer)|programmer|\bdeveloper\b")]]

SENIOR = r"\b(senior|sr|lead|head|director|principal|architect|manager|vp|president|chief)\b"

DOMAINS = [("IT & Software", r"it-software|it-hardware"), ("BPO & ITeS", r"bpo|kpo"), ("BFSI", r"bank|insurance|accounting"),
 ("Healthcare", r"medical|pharma|wellness"), ("E-Commerce", r"ecommerce"), ("Consulting", r"consulting"),
 ("Recruitment & Staffing", r"recruitment"), ("Education", r"education"), ("Marketing & Advertising", r"advertising"),
 ("Media & Entertainment", r"media|publishing|animation"), ("Travel & Hospitality", r"travel|aviation"),
 ("Manufacturing", r"auto|industrial|chemical|textile|electr|semiconductor|fmcg|packaging|ceramic")]


def match_expr(rules: list[tuple[str, str]], col_expr: pl.Expr, default=None) -> pl.Expr:
    """Build a chained Polars when/then regex expression where the first match wins."""
    expr = pl.lit(default)
    for pattern, label in reversed(rules):
        expr = pl.when(col_expr.str.contains(pattern)).then(pl.lit(label)).otherwise(expr)
    return expr


def map_skills(vocab_dict: dict[str, str], tags: list[str] | None, career: str | None) -> str:
    """Map pipe-split tags through vocab_dict and exclude tags matching career_path."""
    if not tags:
        return ""
    career_lower = (career or "").lower()
    mapped = {
        vocab_dict[tag]
        for tag in tags
        if tag in vocab_dict and vocab_dict[tag].lower() != career_lower
    }
    return ";".join(sorted(mapped))


script_dir = Path(__file__).resolve().parent
csv_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else script_dir / "data.csv"
d = pl.read_csv(csv_path, infer_schema_length=10000)

dom_rules = [(p, n) for n, p in DOMAINS]
title_lower = pl.col("Job Title").str.to_lowercase()
role_lower = pl.col("Role").cast(pl.String).fill_null("None").str.to_lowercase()
industry_lower = pl.col("Industry").cast(pl.String).fill_null("None").str.to_lowercase()

# 1. Extract min_exp, filter non-nulls, deduplicate, and exclude senior roles
filtered = (
    d.with_columns(
        pl.col("Job Experience Required")
        .cast(pl.String)
        .str.extract(r"^\s*(\d+)", 1)
        .cast(pl.Int64, strict=False)
        .alias("min_experience_years")
    )
    .filter(
        (pl.col("min_experience_years") <= MAX_MIN_EXP)
        & pl.col("Job Title").is_not_null()
        & pl.col("Key Skills").is_not_null()
    )
    .unique(subset=["Job Title", "Key Skills", "Industry"], keep="first", maintain_order=True)
    .filter(~title_lower.str.contains(SENIOR))
)

# 2. Match career_path (Job Title first, Role as fallback) & tokenize Key Skills
with_career = (
    filtered.with_columns(
        pl.coalesce([
            match_expr(TITLES, title_lower),
            match_expr(TITLES, role_lower),
        ]).alias("career_path"),
        pl.col("Key Skills")
        .str.split("|")
        .list.eval(pl.element().str.strip_chars().str.to_lowercase())
        .alias("_tags"),
    )
    .filter(pl.col("career_path").is_not_null())
)

# 3. Map skills, filter out rows with no core/tools skills, and build final schema
out = (
    with_career.with_columns(
        pl.struct(["_tags", "career_path"])
        .map_elements(
            lambda row: map_skills(CORE, row["_tags"], row["career_path"]),
            return_dtype=pl.String,
        )
        .alias("core_skills"),
        pl.struct(["_tags", "career_path"])
        .map_elements(
            lambda row: map_skills(SOFT, row["_tags"], row["career_path"]),
            return_dtype=pl.String,
        )
        .alias("soft_skills"),
        pl.struct(["_tags", "career_path"])
        .map_elements(
            lambda row: map_skills(TOOLS, row["_tags"], row["career_path"]),
            return_dtype=pl.String,
        )
        .alias("tools_certifications"),
        match_expr(dom_rules, industry_lower, default="Other").alias("industry_domain"),
    )
    .filter((pl.col("core_skills") != "") | (pl.col("tools_certifications") != ""))
    .with_row_index("record_id", offset=1)
    .select([
        pl.format("REAL_{}", pl.col("record_id").cast(pl.String).str.pad_start(5, "0")).alias("record_id"),
        pl.lit("").alias("degree_level"),
        pl.lit("").alias("graduation_course"),
        pl.col("core_skills"),
        pl.col("soft_skills"),
        pl.col("tools_certifications"),
        pl.col("career_path"),
        pl.col("industry_domain"),
        pl.lit("").alias("match_weight"),
        pl.col("min_experience_years"),
    ])
)

out.write_csv(script_dir / "naukri_early_career_real.csv")

# Summary metrics
print(
    "rows", out.height,
    "unique feature+label", out.unique(subset=COLS[3:8]).height,
    "classes", out["career_path"].n_unique(),
)

for row in out["min_experience_years"].value_counts().sort("min_experience_years").iter_rows():
    print(f"{row[0]}    {row[1]}")

for row in out["industry_domain"].value_counts(sort=True).iter_rows():
    print(f"{row[0]:<25} {row[1]}")

print(
    "blank core", (out["core_skills"] == "").sum(),
    "blank soft", (out["soft_skills"] == "").sum(),
    "blank tools", (out["tools_certifications"] == "").sum(),
)