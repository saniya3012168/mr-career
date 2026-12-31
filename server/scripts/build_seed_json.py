"""Generates rich, realistic, self-consistent JSON seed files in server/data/.
Run once or anytime to regenerate deterministic seed data for Mr.Career 2.0.
"""
import json
import os
import random

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
rng = random.Random(2026)

# 1. 100 Skills across 8 categories
SKILLS = [
    # Languages (15)
    ("Python", "Languages"), ("JavaScript", "Languages"), ("TypeScript", "Languages"),
    ("Java", "Languages"), ("C++", "Languages"), ("C", "Languages"), ("Go", "Languages"),
    ("Rust", "Languages"), ("SQL", "Languages"), ("R", "Languages"), ("Kotlin", "Languages"),
    ("Swift", "Languages"), ("PHP", "Languages"), ("Bash", "Languages"), ("Scala", "Languages"),
    # Frontend (14)
    ("React", "Frontend"), ("Next.js", "Frontend"), ("Vue.js", "Frontend"), ("Angular", "Frontend"),
    ("HTML", "Frontend"), ("CSS", "Frontend"), ("Tailwind CSS", "Frontend"), ("Redux", "Frontend"),
    ("Vite", "Frontend"), ("Webpack", "Frontend"), ("Three.js", "Frontend"), ("Figma", "Frontend"),
    ("Accessibility", "Frontend"), ("Responsive Design", "Frontend"),
    # Backend & APIs (15)
    ("Node.js", "Backend"), ("Express.js", "Backend"), ("Flask", "Backend"), ("Django", "Backend"),
    ("FastAPI", "Backend"), ("Spring Boot", "Backend"), ("REST APIs", "Backend"), ("GraphQL", "Backend"),
    ("gRPC", "Backend"), ("Microservices", "Backend"), ("WebSockets", "Backend"), ("Authentication", "Backend"),
    ("JWT", "Backend"), ("System Design", "Backend"), ("Message Queues", "Backend"),
    # Databases (10)
    ("PostgreSQL", "Databases"), ("MySQL", "Databases"), ("MongoDB", "Databases"), ("Redis", "Databases"),
    ("SQLite", "Databases"), ("Supabase", "Databases"), ("Elasticsearch", "Databases"), ("Snowflake", "Databases"),
    ("Database Design", "Databases"), ("Prisma", "Databases"),
    # Data, AI & ML (18)
    ("Machine Learning", "AI / ML"), ("Deep Learning", "AI / ML"), ("NLP", "AI / ML"),
    ("LLMs", "AI / ML"), ("Prompt Engineering", "AI / ML"), ("RAG", "AI / ML"),
    ("scikit-learn", "AI / ML"), ("TensorFlow", "AI / ML"), ("PyTorch", "AI / ML"),
    ("Pandas", "AI / ML"), ("NumPy", "AI / ML"), ("Data Visualization", "AI / ML"),
    ("Power BI", "AI / ML"), ("Tableau", "AI / ML"), ("Excel", "AI / ML"),
    ("Statistics", "AI / ML"), ("Computer Vision", "AI / ML"), ("MLOps", "AI / ML"),
    # Cloud & DevOps (12)
    ("Docker", "Cloud & DevOps"), ("Kubernetes", "Cloud & DevOps"), ("AWS", "Cloud & DevOps"),
    ("Azure", "Cloud & DevOps"), ("GCP", "Cloud & DevOps"), ("CI/CD", "Cloud & DevOps"),
    ("Git", "Cloud & DevOps"), ("GitHub Actions", "Cloud & DevOps"), ("Linux", "Cloud & DevOps"),
    ("Terraform", "Cloud & DevOps"), ("Nginx", "Cloud & DevOps"), ("Monitoring", "Cloud & DevOps"),
    # CS Fundamentals & Security (8)
    ("DSA", "CS Core"), ("OOP", "CS Core"), ("Operating Systems", "CS Core"),
    ("Computer Networks", "CS Core"), ("Unit Testing", "CS Core"), ("Cybersecurity", "CS Core"),
    ("OWASP", "CS Core"), ("Agile", "CS Core"),
    # Soft Skills & Product (8)
    ("Communication", "Soft Skills"), ("Problem Solving", "Soft Skills"), ("Leadership", "Soft Skills"),
    ("Stakeholder Management", "Soft Skills"), ("Product Thinking", "Soft Skills"),
    ("Presentation", "Soft Skills"), ("Time Management", "Soft Skills"), ("Collaboration", "Soft Skills"),
]
skills_json = [{"name": n, "category": c} for n, c in SKILLS]

# 2. 20 Occupations
OCCUPATIONS = [
    ("Full Stack Developer", "Builds responsive web frontends, scalable REST APIs, and production databases.", "6 – 18 LPA", "Software Eng",
     [("JavaScript", 1.0, 4), ("TypeScript", 0.8, 3), ("React", 1.0, 4), ("Node.js", 1.0, 4), ("Express.js", 0.7, 3), ("SQL", 0.9, 3), ("PostgreSQL", 0.9, 3), ("REST APIs", 1.0, 4), ("Git", 0.8, 3), ("Docker", 0.7, 2)]),
    ("Backend Developer", "Designs high-availability services, APIs, caching, and relational data stores.", "6 – 20 LPA", "Software Eng",
     [("Python", 1.0, 4), ("Flask", 0.8, 3), ("FastAPI", 0.8, 3), ("REST APIs", 1.0, 4), ("SQL", 1.0, 4), ("PostgreSQL", 0.9, 4), ("Redis", 0.7, 3), ("Docker", 0.9, 3), ("System Design", 0.9, 3), ("Git", 0.8, 3)]),
    ("Frontend Developer", "Crafts accessible, fast, interactive interfaces with modern web frameworks.", "5 – 16 LPA", "Software Eng",
     [("HTML", 0.9, 4), ("CSS", 0.9, 4), ("JavaScript", 1.0, 4), ("TypeScript", 0.9, 3), ("React", 1.0, 4), ("Next.js", 0.8, 3), ("Tailwind CSS", 0.7, 3), ("REST APIs", 0.8, 3), ("Responsive Design", 0.8, 4), ("Git", 0.7, 3)]),
    ("Data Analyst", "Transforms business data into actionable insights, dashboards, and SQL reports.", "4.5 – 14 LPA", "Data",
     [("SQL", 1.0, 4), ("Python", 0.9, 3), ("Pandas", 0.9, 3), ("Excel", 0.9, 4), ("Power BI", 0.9, 3), ("Tableau", 0.7, 3), ("Statistics", 0.9, 3), ("Data Visualization", 0.9, 4), ("Communication", 0.8, 4)]),
    ("Data Scientist", "Builds predictive models, runs experiments, and uncovers strategic signals.", "8 – 24 LPA", "AI / Data",
     [("Python", 1.0, 4), ("SQL", 0.9, 4), ("Pandas", 0.9, 4), ("NumPy", 0.8, 4), ("Statistics", 1.0, 4), ("Machine Learning", 1.0, 4), ("scikit-learn", 0.9, 4), ("Data Visualization", 0.8, 3), ("Deep Learning", 0.7, 3)]),
    ("ML Engineer", "Productionizes ML models, builds feature pipelines, and optimizes inference.", "10 – 28 LPA", "AI / Data",
     [("Python", 1.0, 4), ("Machine Learning", 1.0, 4), ("Deep Learning", 0.9, 4), ("PyTorch", 0.9, 4), ("scikit-learn", 0.9, 4), ("MLOps", 0.9, 3), ("Docker", 0.9, 3), ("AWS", 0.8, 3), ("SQL", 0.7, 3), ("FastAPI", 0.8, 3)]),
    ("AI / GenAI Engineer", "Architects LLM applications, RAG pipelines, agent workflows, and evaluations.", "12 – 32 LPA", "AI / Data",
     [("Python", 1.0, 4), ("LLMs", 1.0, 4), ("RAG", 1.0, 4), ("Prompt Engineering", 0.9, 4), ("NLP", 0.9, 3), ("FastAPI", 0.9, 3), ("PostgreSQL", 0.8, 3), ("Docker", 0.8, 3), ("REST APIs", 0.8, 3), ("AWS", 0.7, 2)]),
    ("Cloud / DevOps Engineer", "Automates CI/CD, container orchestration, infrastructure-as-code, and SRE.", "7 – 22 LPA", "Cloud",
     [("Linux", 1.0, 4), ("Docker", 1.0, 4), ("Kubernetes", 0.9, 3), ("AWS", 1.0, 4), ("CI/CD", 1.0, 4), ("GitHub Actions", 0.8, 3), ("Terraform", 0.9, 3), ("Bash", 0.8, 3), ("Monitoring", 0.8, 3), ("Git", 0.8, 3)]),
    ("Software Development Engineer (SDE)", "Solves algorithmic problems and engineers scalable distributed systems.", "8 – 26 LPA", "Software Eng",
     [("DSA", 1.0, 4), ("OOP", 0.9, 4), ("Java", 0.9, 4), ("C++", 0.8, 3), ("Python", 0.8, 3), ("System Design", 0.9, 3), ("SQL", 0.8, 3), ("Operating Systems", 0.8, 3), ("Computer Networks", 0.7, 3), ("Git", 0.8, 3)]),
    ("Java Backend Engineer", "Builds enterprise microservices using Java, Spring Boot, and SQL/Kafka.", "7 – 21 LPA", "Software Eng",
     [("Java", 1.0, 4), ("Spring Boot", 1.0, 4), ("Microservices", 0.9, 3), ("REST APIs", 0.9, 4), ("SQL", 0.9, 4), ("PostgreSQL", 0.8, 3), ("Docker", 0.8, 3), ("Message Queues", 0.7, 3), ("Unit Testing", 0.8, 3), ("Git", 0.8, 3)]),
    ("Cybersecurity Analyst", "Protects systems with vulnerability assessments, threat modeling, and SOC ops.", "6 – 18 LPA", "Security",
     [("Cybersecurity", 1.0, 4), ("OWASP", 0.9, 4), ("Computer Networks", 1.0, 4), ("Linux", 0.9, 4), ("Python", 0.8, 3), ("Bash", 0.7, 3), ("Authentication", 0.8, 3), ("AWS", 0.7, 3), ("Monitoring", 0.8, 3)]),
    ("Data Engineer", "Constructs reliable ETL pipelines, data lakes, and warehouse schemas.", "8 – 24 LPA", "Data",
     [("Python", 1.0, 4), ("SQL", 1.0, 4), ("Snowflake", 0.9, 3), ("PostgreSQL", 0.8, 3), ("AWS", 0.9, 3), ("Docker", 0.8, 3), ("Pandas", 0.8, 3), ("Database Design", 0.9, 4), ("Linux", 0.7, 3)]),
    ("Product Analyst", "Connects user telemetry, funnels, and experimentation to product growth.", "6 – 18 LPA", "Product",
     [("SQL", 1.0, 4), ("Excel", 0.9, 4), ("Python", 0.8, 3), ("Power BI", 0.8, 3), ("Statistics", 0.9, 3), ("Product Thinking", 1.0, 4), ("Data Visualization", 0.9, 4), ("Stakeholder Management", 0.9, 3)]),
    ("QA Automation Engineer", "Builds resilient API, UI, and regression test suites inside CI/CD pipelines.", "5 – 15 LPA", "Quality",
     [("Unit Testing", 1.0, 4), ("Python", 0.8, 3), ("JavaScript", 0.8, 3), ("REST APIs", 0.9, 3), ("CI/CD", 0.8, 3), ("SQL", 0.8, 3), ("Git", 0.8, 3), ("Agile", 0.8, 3), ("Problem Solving", 0.9, 4)]),
    ("Mobile App Developer", "Develops polished Android/iOS and cross-platform mobile applications.", "6 – 19 LPA", "Mobile",
     [("Kotlin", 0.9, 4), ("Swift", 0.7, 3), ("JavaScript", 0.9, 3), ("React", 0.9, 3), ("REST APIs", 0.9, 4), ("Git", 0.8, 3), ("Authentication", 0.8, 3), ("Responsive Design", 0.8, 3), ("Unit Testing", 0.7, 3)]),
    ("NLP Engineer", "Specializes in text understanding, transformers, search, and conversational AI.", "10 – 26 LPA", "AI / Data",
     [("Python", 1.0, 4), ("NLP", 1.0, 4), ("LLMs", 0.9, 4), ("PyTorch", 0.9, 3), ("Deep Learning", 0.9, 4), ("Machine Learning", 0.9, 4), ("RAG", 0.8, 3), ("scikit-learn", 0.8, 3), ("Statistics", 0.8, 3)]),
    ("Computer Vision Engineer", "Trains and deploys detection, OCR, and visual inspection pipelines.", "9 – 25 LPA", "AI / Data",
     [("Python", 1.0, 4), ("Computer Vision", 1.0, 4), ("Deep Learning", 1.0, 4), ("PyTorch", 0.9, 4), ("TensorFlow", 0.8, 3), ("NumPy", 0.9, 4), ("Docker", 0.8, 3), ("Linux", 0.7, 3), ("MLOps", 0.7, 3)]),
    ("Database Reliability Engineer", "Tunes schemas, query plans, backups, and high-availability clusters.", "7 – 20 LPA", "Cloud",
     [("SQL", 1.0, 5), ("PostgreSQL", 1.0, 4), ("MySQL", 0.9, 4), ("Database Design", 1.0, 4), ("Linux", 0.9, 4), ("Redis", 0.8, 3), ("Monitoring", 0.8, 3), ("Docker", 0.7, 3), ("Bash", 0.7, 3)]),
    ("Solutions Architect", "Translates business requirements into secure, scalable cloud architectures.", "15 – 38 LPA", "Cloud",
     [("System Design", 1.0, 5), ("AWS", 1.0, 4), ("Azure", 0.8, 3), ("Microservices", 0.9, 4), ("Docker", 0.8, 3), ("Kubernetes", 0.8, 3), ("Cybersecurity", 0.8, 3), ("Communication", 1.0, 4), ("Stakeholder Management", 0.9, 4)]),
    ("Technical Product Manager", "Owns roadmap, PRDs, engineering alignment, and measurable launch outcomes.", "12 – 30 LPA", "Product",
     [("Product Thinking", 1.0, 5), ("Communication", 1.0, 5), ("Stakeholder Management", 1.0, 4), ("Agile", 0.9, 4), ("SQL", 0.7, 3), ("Data Visualization", 0.8, 3), ("REST APIs", 0.6, 2), ("Leadership", 0.9, 4)]),
]
occupations_json = [
    {
        "title": t,
        "description": d,
        "avg_salary_lpa": sal,
        "category": cat,
        "required_skills": [{"skill": s, "weight": w, "required_level": lvl} for s, w, lvl in req],
    }
    for t, d, sal, cat, req in OCCUPATIONS
]

# 3. 50 Sample India-focused Jobs
COMPANIES = [
    "Infosys", "TCS Digital", "Razorpay", "Swiggy", "Zomato", "Flipkart", "PhonePe",
    "CRED", "Freshworks", "Zoho", "Meesho", "Atlassian India", "Microsoft IDC",
    "Google India", "Amazon India", "Paytm", "Groww", "Zerodha", "Postman", "BrowserStack",
]
LOCATIONS = ["Bengaluru", "Pune", "Mumbai", "Hyderabad", "Delhi NCR", "Chennai", "Remote (India)"]
EXP_LEVELS = ["Fresher / 0-2 yrs", "Mid-level / 2-4 yrs", "Senior / 4+ yrs"]

jobs_json = []
for i in range(50):
    occ = occupations_json[i % len(occupations_json)]
    comp = COMPANIES[(i * 3) % len(COMPANIES)]
    loc = LOCATIONS[(i * 5) % len(LOCATIONS)]
    exp = EXP_LEVELS[i % len(EXP_LEVELS)]
    req_names = [s["skill"] for s in occ["required_skills"][:6]]
    salary_map = {"Fresher / 0-2 yrs": "6 – 12 LPA", "Mid-level / 2-4 yrs": "12 – 22 LPA", "Senior / 4+ yrs": "22 – 38 LPA"}
    jobs_json.append({
        "title": occ["title"] if i % 2 == 0 else f"Associate {occ['title']}",
        "company": comp,
        "location": loc,
        "experience_level": exp,
        "salary_range": salary_map[exp],
        "description": f"{comp} is hiring a {occ['title']} in {loc} to work on high-scale products requiring {', '.join(req_names[:4])}.",
        "apply_url": f"https://careers.example.in/{comp.lower().replace(' ', '-')}/{i+101}",
        "required_skills": req_names,
    })

# 4. 100 Learning Resources
PROVIDERS = [
    ("Coursera", "https://www.coursera.org/search?query="),
    ("freeCodeCamp", "https://www.freecodecamp.org/news/search/?query="),
    ("YouTube", "https://www.youtube.com/results?search_query="),
    ("Official Docs", "https://www.google.com/search?q="),
]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
learning_json = []
for i, (skill_name, _) in enumerate(SKILLS):
    prov, base_url = PROVIDERS[i % len(PROVIDERS)]
    q = skill_name.replace(" ", "+")
    learning_json.append({
        "skill": skill_name,
        "title": f"Mastering {skill_name}: Practical Guide & Projects",
        "provider": prov,
        "url": f"{base_url}{q}",
        "duration": f"{(i % 5) + 4} hrs",
        "level": LEVELS[i % len(LEVELS)],
    })

# 5. 150 Interview Questions (HR, Tech, Behavioral)
SKILL_NAMES_CORE = [
    "Python", "JavaScript", "React", "SQL", "PostgreSQL", "Node.js", "Flask",
    "REST APIs", "Docker", "Kubernetes", "AWS", "Machine Learning", "LLMs", "RAG",
    "System Design", "DSA", "Git", "CI/CD", "NLP", "Statistics", "Pandas",
    "Communication", "Leadership", "Problem Solving", "OOP",
]
question_bank = []
templates_tech = [
    "Explain how {s} works under the hood and one real project where you used it effectively.",
    "What is the most common performance bottleneck with {s}, and how would you diagnose and fix it?",
    "Compare two key trade-offs when choosing {s} over alternatives in a production system.",
    "Describe a tough bug or failure related to {s} that you resolved. What did you learn?",
]
templates_hr = [
    "Tell me about a time your {s} skill directly helped resolve a team conflict or tight deadline.",
    "How do you keep improving your {s} skills while juggling coursework or project deadlines?",
]
for sk in SKILL_NAMES_CORE:
    for idx, t in enumerate(templates_tech):
        diff = ["easy", "medium", "medium", "hard"][idx]
        question_bank.append({
            "skill": sk,
            "type": "tech",
            "difficulty": diff,
            "question": t.format(s=sk),
            "ideal_points": [
                f"Clear conceptual definition of {sk}",
                "Concrete project example with metrics/outcome",
                "Trade-offs or edge-case awareness",
            ],
        })
    for idx, t in enumerate(templates_hr):
        question_bank.append({
            "skill": sk,
            "type": "hr",
            "difficulty": "easy" if idx == 0 else "medium",
            "question": t.format(s=sk),
            "ideal_points": [
                "Structured using STAR (Situation, Task, Action, Result)",
                "Clear personal ownership and reflection",
                "Measurable result or team impact",
            ],
        })
# Now question_bank has 25 * 6 = 150 questions!

# 6. 100+ Skill Verification Quiz MCQs across 10 core skills (10-12 each)
QUIZ_DATA = {
    "Python": [
        ("What is the time complexity of looking up a key in a Python dict on average?", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 0, "Python dicts use hash tables giving amortized O(1) lookup."),
        ("Which keyword creates a generator function in Python?", ["return", "yield", "async", "gen"], 1, "`yield` pauses execution and produces a lazy iterator."),
        ("What is the output of `[x*2 for x in range(3)]`?", ["[0, 2, 4]", "[2, 4, 6]", "[0, 1, 2]", "(0, 2, 4)"], 0, "range(3) gives 0, 1, 2 so doubling produces [0, 2, 4]."),
        ("Which data structure is immutable in Python?", ["list", "dict", "set", "tuple"], 3, "Tuples cannot be modified after creation."),
        ("What does the `@staticmethod` decorator do?", ["Binds self automatically", "Passes cls as first arg", "Defines a method with no implicit self/cls", "Caches return value"], 2, "Static methods behave like plain functions namespaced inside a class."),
        ("Which library is standard for unit testing in Python?", ["unittest", "numpy", "flask", "pip"], 0, "`unittest` ships in the Python standard library."),
        ("How do you safely handle a missing dict key with a default?", ["d[key]", "d.get(key, default)", "d.find(key)", "d.pop(key)"], 1, "`dict.get()` returns the default instead of raising KeyError."),
        ("What does Python's GIL affect most?", ["Disk I/O", "CPU-bound multi-threading", "JSON parsing", "Network sockets"], 1, "The Global Interpreter Lock allows only one thread to execute Python bytecode at once."),
        ("What is the purpose of a `with` statement?", ["Looping faster", "Automatic resource cleanup via context managers", "Creating virtual envs", "Defining types"], 1, "Context managers guarantee `__exit__` runs even if exceptions occur."),
        ("Which operator checks object identity (same memory reference)?", ["==", "===", "is", "in"], 2, "`is` compares identity while `==` compares value equality."),
    ],
    "JavaScript": [
        ("Which keyword declares a block-scoped variable that cannot be reassigned?", ["var", "let", "const", "static"], 2, "`const` creates a block-scoped read-only binding."),
        ("What does `Array.prototype.map()` return?", ["Undefined", "Mutated original array", "A new array of transformed elements", "A single accumulated value"], 2, "`map` never mutates the original array and returns a new array of the same length."),
        ("Which event loop queue runs first after the current call stack clears?", ["setTimeout callbacks", "Microtasks (Promises)", "setInterval callbacks", "DOM paint"], 1, "Promise microtasks drain completely before the next macrotask."),
        ("What is the value of `typeof null` in JavaScript?", ["'null'", "'undefined'", "'object'", "'boolean'"], 2, "A historic JavaScript quirk makes `typeof null === 'object'`."),
        ("Which method converts a JSON string into a JS object?", ["JSON.stringify()", "JSON.parse()", "Object.toJSON()", "JSON.decode()"], 1, "`JSON.parse` parses JSON text into values."),
        ("What does `===` compare?", ["Value only", "Type only", "Both value and type without coercion", "Memory address"], 2, "Strict equality avoids implicit type coercion."),
        ("What is a closure?", ["A syntax error", "A function remembering its lexical scope even when invoked outside it", "Closing a WebSocket", "A private class"], 1, "Closures retain access to outer function variables."),
        ("Which Promise combinator rejects as soon as ANY promise rejects?", ["Promise.allSettled", "Promise.any", "Promise.all", "Promise.resolve"], 2, "`Promise.all` fails fast on the first rejection."),
        ("How do you stop event bubbling?", ["e.preventDefault()", "e.stopPropagation()", "return false", "e.cancel()"], 1, "`stopPropagation()` prevents the event from bubbling up ancestor nodes."),
        ("Which syntax cleanly copies properties into a new object?", ["Object.copy(a)", "{ ...a }", "a.clone()", "copy(a)"], 1, "Object spread `{ ...a }` performs a shallow clone."),
    ],
    "SQL": [
        ("Which SQL clause filters rows AFTER `GROUP BY` aggregation?", ["WHERE", "HAVING", "ORDER BY", "DISTINCT"], 1, "`HAVING` filters grouped rows whereas `WHERE` filters raw rows before grouping."),
        ("What does a `LEFT JOIN` return?", ["Only matching rows", "All rows from left table plus matched right rows (NULL if none)", "All rows from both tables", "Only unmatched rows"], 1, "Unmatched left rows are preserved with NULLs for right columns."),
        ("Which constraint guarantees uniqueness and disallows NULL?", ["UNIQUE", "INDEX", "PRIMARY KEY", "CHECK"], 2, "A PRIMARY KEY is both UNIQUE and NOT NULL."),
        ("What index type is default in PostgreSQL?", ["Hash", "GIN", "B-tree", "BRIN"], 2, "B-tree handles equality and range queries efficiently."),
        ("Which function assigns ranks with gaps on ties?", ["ROW_NUMBER()", "RANK()", "DENSE_RANK()", "NTILE()"], 1, "`RANK()` skips numbers after ties (e.g., 1, 1, 3)."),
        ("What does ACID stand for in relational databases?", ["Atomicity, Consistency, Isolation, Durability", "Access, Cache, Index, Data", "Async, Concurrent, Immutable, Distributed", "Atomic, Columnar, Indexed, Durable"], 0, "ACID defines reliable transaction guarantees."),
        ("How do you prevent SQL injection?", ["String concatenation", "Parameterized queries / prepared statements", "Client-side validation only", "Using SELECT *"], 1, "Parameterized queries keep SQL structure separate from user data."),
        ("Which clause removes duplicate rows from a result set?", ["UNIQUE", "FILTER", "DISTINCT", "GROUP"], 2, "`SELECT DISTINCT` deduplicates output rows."),
        ("What does `COALESCE(a, b, 0)` return?", ["Sum of values", "First non-NULL expression", "Maximum value", "Boolean check"], 1, "`COALESCE` picks the first argument that is not NULL."),
        ("What is normalization primarily used for?", ["Duplicating data for backups", "Reducing redundancy and update anomalies", "Speeding up full table scans", "Encrypting passwords"], 1, "Normal forms eliminate duplicate facts and anomalies."),
    ],
    "React": [
        ("Which hook manages local component state in React?", ["useEffect", "useState", "useRef", "useMemo"], 1, "`useState` stores reactive component state."),
        ("When does `useEffect(fn, [])` run?", ["Every render", "Only once after initial mount", "Before render", "Only on unmount"], 1, "An empty dependency array runs the effect once on mount."),
        ("Why must list items have a stable `key` prop?", ["For CSS styling", "So React's reconciliation tracks identity accurately", "For SEO tags", "To enable hooks"], 1, "Stable keys avoid unnecessary DOM re-creation and state bugs."),
        ("Which hook persists a mutable value across renders WITHOUT triggering re-render?", ["useState", "useRef", "useCallback", "useContext"], 1, "`useRef().current` mutates silently without scheduling a render."),
        ("What is prop drilling?", ["Optimizing renders", "Passing props through multiple intermediate components", "Using refs across portals", "Validating prop types"], 1, "Context or state stores avoid excessive prop drilling."),
        ("How do you optimize an expensive derived computation?", ["useMemo", "useEffect", "useLayoutEffect", "React.StrictMode"], 0, "`useMemo` memoizes a value between renders until deps change."),
        ("What is a controlled input?", ["An input managed by DOM refs", "An input whose value is driven by React state + onChange", "A read-only input", "An HTML5 validated input"], 1, "React state becomes the single source of truth for controlled inputs."),
        ("Which router component renders matching child routes in React Router v6?", ["Switch", "Routes", "Redirect", "OutletView"], 1, "React Router v6 replaced `Switch` with `Routes`."),
        ("What does lifting state up achieve?", ["Faster bundle builds", "Sharing state between sibling components via common parent", "Deleting unused hooks", "Server rendering"], 1, "Lifting state keeps siblings synchronized."),
        ("Which hook should you use to share global theme or auth state?", ["useContext", "useId", "useReducer only", "useDebugValue"], 0, "`useContext` consumes values provided higher in the tree."),
    ],
    "Docker": [
        ("What is the difference between a Docker image and a container?", ["Same thing", "Image is an immutable blueprint; container is a running instance", "Container is stored on disk forever", "Image is a VM"], 1, "Multiple containers can run from the same image."),
        ("Which file defines instructions to build a Docker image?", ["docker.yaml", "Dockerfile", "container.json", "compose.ini"], 1, "Docker builds images layer by layer from a Dockerfile."),
        ("What flag maps host port 8000 to container port 8000?", ["-v 8000:8000", "-p 8000:8000", "-e 8000:8000", "-n 8000"], 1, "`-p host:container` publishes a container port."),
        ("Why use multi-stage Docker builds?", ["To run two databases", "To keep the final image small and exclude build tools", "To disable caching", "To auto-scale"], 1, "Multi-stage builds copy only runtime artifacts into a slim final image."),
        ("Which command lists all running containers?", ["docker images", "docker ps", "docker run -l", "docker build"], 1, "`docker ps` shows active containers; add `-a` for all."),
        ("Where should persistent database data live in Docker?", ["Inside the container layer", "Docker Volumes / bind mounts", "Inside ENV vars", "In Dockerfile CMD"], 1, "Volumes survive container deletion and restarts."),
        ("What file orchestrates multiple containers together locally?", ["docker-compose.yml", "package.json", "k8s.txt", "Dockerfile.multi"], 0, "Compose defines multi-service apps, networks, and volumes."),
        ("Which instruction sets the default command executed on container start?", ["RUN", "COPY", "CMD", "FROM"], 2, "`RUN` executes at build time; `CMD` runs at container startup."),
        ("What does `.dockerignore` do?", ["Skips broken tests", "Excludes files from the build context for speed & security", "Hides logs", "Stops containers"], 1, "It prevents sending `node_modules` or `.env` into the Docker daemon."),
        ("Which user should production containers ideally run as?", ["root", "Non-root dedicated user", "admin", "nobody with sudo"], 1, "Running non-root reduces blast radius if compromised."),
    ],
    "DSA": [
        ("What is the worst-case time complexity of binary search?", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 1, "Binary search halves the search space each iteration."),
        ("Which data structure uses LIFO (Last In, First Out)?", ["Queue", "Stack", "Heap", "Graph"], 1, "Stacks push and pop from the top."),
        ("Which traversal of a Binary Search Tree yields sorted order?", ["Preorder", "Postorder", "Inorder", "Level-order"], 2, "Inorder (Left, Root, Right) visits BST nodes in ascending order."),
        ("What is the average time complexity of QuickSort?", ["O(n)", "O(n log n)", "O(n^2)", "O(log n)"], 1, "Balanced partitions give O(n log n) average runtime."),
        ("Which algorithm finds shortest paths in an unweighted graph?", ["DFS", "BFS", "Kruskal", "Topological Sort"], 1, "BFS explores nodes level by level, guaranteeing minimum edge distance."),
        ("What data structure powers a priority queue efficiently?", ["Linked list", "Binary Heap", "HashMap", "Stack"], 1, "Heaps offer O(log n) push/pop and O(1) peek."),
        ("Two-pointer technique is most useful for:", ["Sorted array pair problems", "Encrypting strings", "Building trees", "Hashing"], 0, "Moving pointers inward solves many pair/subarray problems in O(n)."),
        ("What is dynamic programming's core idea?", ["Randomization", "Caching overlapping subproblem solutions", "Always sorting first", "Using recursion only"], 1, "Memoization/tabulation avoids recomputing identical subproblems."),
        ("What is the space complexity of DFS on a balanced tree of n nodes?", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 1, "Call stack depth matches tree height O(log n)."),
        ("Which technique detects a cycle in a linked list in O(1) space?", ["HashSet", "Floyd's slow & fast pointers", "Binary search", "Stack"], 1, "Fast moves 2 steps, slow moves 1; they meet if a cycle exists."),
    ],
    "Machine Learning": [
        ("What is overfitting?", ["Model performs poorly on both train and test", "Model memorizes training noise and generalizes poorly", "Too little training time", "High bias"], 1, "Overfitting yields low train error but high validation error."),
        ("Which metric is best for severely imbalanced binary classification?", ["Accuracy", "F1-score / PR-AUC", "MSE", "R-squared"], 1, "Accuracy can look high when predicting only the majority class."),
        ("What does L2 (Ridge) regularization do?", ["Drops random rows", "Penalizes squared weight magnitudes to reduce variance", "Converts regression to classification", "Removes labels"], 1, "L2 shrinks large coefficients smoothly toward zero."),
        ("Which algorithm is an ensemble of decorrelated decision trees via bagging?", ["Linear Regression", "Random Forest", "K-Means", "KNN"], 1, "Random Forest averages trees trained on bootstrap samples and feature subsets."),
        ("What is k-fold cross-validation used for?", ["Data encryption", "Reliable generalization estimate across splits", "Hyperparameter deletion", "Deploying models"], 1, "Rotating validation folds reduces split luck."),
        ("Which technique prevents data leakage during preprocessing?", ["Scaling entire dataset before split", "Fitting scalers/encoders on train fold only", "Using test labels as features", "Shuffling after prediction"], 1, "Test data must remain unseen during fitting."),
        ("What is PCA used for?", ["Classification", "Unsupervised dimensionality reduction", "Tokenization", "Label smoothing"], 1, "PCA projects features onto orthogonal directions of maximum variance."),
        ("Precision equals:", ["TP / (TP + FP)", "TP / (TP + FN)", "TN / (TN + FP)", "(TP + TN) / Total"], 0, "Precision measures how many predicted positives are actually positive."),
        ("Recall equals:", ["TP / (TP + FP)", "TP / (TP + FN)", "FP / (FP + TN)", "1 - Precision"], 1, "Recall measures how many actual positives were caught."),
        ("Gradient descent updates weights in which direction?", ["Direction of gradient", "Opposite to the gradient of the loss", "Random direction", "Constant zero"], 1, "Stepping along the negative gradient minimizes the loss."),
    ],
    "System Design": [
        ("What does horizontal scaling mean?", ["Adding more CPU/RAM to one server", "Adding more server instances behind a load balancer", "Compressing databases", "Removing indexes"], 1, "Horizontal scale adds machines to handle growth and improve fault tolerance."),
        ("Why put Redis in front of a relational database?", ["Permanent archival storage", "Sub-millisecond caching of hot reads", "Replace TLS", "Run migrations"], 1, "In-memory caching cuts latency and database read load."),
        ("What is a Circuit Breaker pattern?", ["Firewall rule", "Stops calling a failing downstream service to prevent cascading failure", "Load balancer algorithm", "Retry forever"], 1, "Failing fast lets overloaded services recover."),
        ("What does CDN primarily reduce?", ["Database schema size", "Latency for static/edge content geographically", "Password hash time", "CPU temperature"], 1, "CDNs serve assets from PoPs close to users."),
        ("Which consistency trade-off does the CAP theorem state during a network partition?", ["Choose Consistency or Availability", "Choose CPU or Memory", "Choose SQL or REST", "Choose Speed or Encryption"], 0, "When partitioned (P), a distributed system trades off C vs A."),
        ("Why use a message queue (e.g., Kafka/RabbitMQ)?", ["Synchronous blocking calls", "Decouple producers/consumers and handle async bursts", "Store passwords", "Serve CSS"], 1, "Queues absorb spikes and enable resilient background work."),
        ("What is database sharding?", ["Encrypting columns", "Partitioning rows across multiple database nodes", "Adding a foreign key", "Backing up nightly"], 1, "Sharding splits data horizontally for write/storage scale."),
        ("What does idempotency mean for an API endpoint?", ["Fastest response", "Repeating the same request produces the same state/side effect", "Always returns 200", "Requires no auth"], 1, "Idempotent endpoints (like PUT or keyed payments) are safe to retry."),
        ("What is rate limiting protecting against?", ["CSS bugs", "Abuse, DDoS, and runaway client costs", "Slow fonts", "Schema drift"], 1, "Rate limits preserve fairness and protect upstream budgets."),
        ("Consistent hashing helps when:", ["Sorting strings", "Adding/removing cache nodes with minimal key remapping", "Rendering charts", "Sending emails"], 1, "Only ~1/n keys relocate when nodes change."),
    ],
    "REST APIs": [
        ("Which HTTP status code indicates a resource was newly created?", ["200 OK", "201 Created", "204 No Content", "302 Found"], 1, "201 signals successful creation."),
        ("Which status code indicates the user is NOT authenticated?", ["400", "401 Unauthorized", "403 Forbidden", "404"], 1, "401 means missing/invalid credentials; 403 means authenticated but not allowed."),
        ("Which status code means authenticated but lacking permission?", ["401", "403 Forbidden", "409", "422"], 1, "403 enforces role/access boundaries."),
        ("Which HTTP method is used for partial updates?", ["GET", "POST", "PATCH", "DELETE"], 2, "PATCH updates selected fields while PUT replaces the resource."),
        ("What header carries a JWT bearer token?", ["Cookie-Auth", "Authorization: Bearer <token>", "X-Token-Plain", "Content-Type"], 1, "Standard OAuth2/JWT authorization uses the Bearer scheme."),
        ("What does CORS control?", ["SQL permissions", "Cross-origin browser requests allowed by a server", "Compression", "Rate limits"], 1, "Servers specify allowed origins, methods, and headers via CORS headers."),
        ("Which status code is returned when rate limits are exceeded?", ["408", "429 Too Many Requests", "500", "503"], 1, "429 signals clients to slow down."),
        ("REST APIs are expected to be:", ["Stateful with server RAM sessions", "Stateless per request", "XML-only", "TCP raw sockets"], 1, "Each request carries all context needed to process it."),
        ("What is pagination used for?", ["Shuffling items", "Returning large collections in bounded pages", "Encrypting payloads", "Caching images"], 1, "Limit/offset or cursor pagination keeps responses fast."),
        ("Which method should NEVER modify server state?", ["GET", "POST", "PUT", "DELETE"], 0, "GET requests must be safe and cacheable."),
    ],
    "LLMs": [
        ("What is RAG (Retrieval-Augmented Generation)?", ["Random attention grading", "Retrieving relevant external context into the LLM prompt", "Compressing PNGs", "Fine-tuning only"], 1, "RAG grounds answers in fresh, domain-specific documents."),
        ("What does lowering `temperature` to 0.1 achieve?", ["More creative poems", "More deterministic, focused outputs", "Faster GPU clock", "Longer context window"], 1, "Lower temperature concentrates probability mass on top tokens."),
        ("What is a token in an LLM?", ["A JWT", "A sub-word chunk processed by the model", "An API key", "A vector index"], 1, "English words typically average ~1.3 tokens."),
        ("What is a hallucination in LLMs?", ["Slow response", "Confident generation of factually false or fabricated text", "Empty output", "Rate limit"], 1, "Grounding via RAG and rubric checks reduces hallucinations."),
        ("Why enforce structured JSON output?", ["Looks prettier", "Reliable programmatic parsing and validation", "Uses fewer GPUs", "Skips auth"], 1, "JSON schemas prevent broken downstream parsing."),
        ("What are embeddings used for?", ["Password hashing", "Mapping text to semantic vectors for similarity search", "Rendering 3D meshes", "Compiling JS"], 1, "Cosine similarity over embeddings retrieves semantically similar passages."),
        ("What protects against runaway LLM API bills?", ["Never logging", "Per-user daily caps, max_tokens, and caching", "Disabling auth", "Removing prompts"], 1, "Hard token/rate caps guarantee predictable cost."),
        ("Prompt injection tries to:", ["Speed up inference", "Override system instructions using untrusted input", "Compress context", "Improve spelling"], 1, "Treat user/external text as untrusted data."),
        ("What is few-shot prompting?", ["Calling 5 models", "Providing a few input/output examples inside the prompt", "Training from scratch", "Deleting context"], 1, "Examples steer formatting and reasoning quality."),
        ("When should you use plain code instead of an LLM?", ["Open-ended tutoring", "Deterministic scoring, math, and exact rule matching", "Summarizing essays", "Generating follow-ups"], 1, "Deterministic code is reproducible, instant, and free."),
    ],
}
quiz_json = []
for skill_name, items in QUIZ_DATA.items():
    for i, (q, opts, idx, exp) in enumerate(items):
        quiz_json.append({
            "skill": skill_name,
            "question": q,
            "options": opts,
            "correct_index": idx,
            "explanation": exp,
            "difficulty": "easy" if i < 3 else ("medium" if i < 7 else "hard"),
        })

# 7. 15 Coding Problems (5 easy, 5 medium, 5 role-specific) with sample + hidden test cases
CODING_PROBLEMS = [
    {
        "title": "Two Sum",
        "difficulty": "easy",
        "skill": "DSA",
        "function_name": "solve",
        "statement": "Given a list of integers `nums` and an integer `target`, return the sorted indices `[i, j]` of the two numbers that add up to `target`.",
        "constraints": "2 <= len(nums) <= 10^4. Exactly one valid solution exists.",
        "examples": [{"input": "{\"nums\": [2, 7, 11, 15], \"target\": 9}", "output": "[0, 1]"}],
        "starter_code": {
            "python": "def solve(data):\n    nums = data['nums']\n    target = data['target']\n    # Return sorted list of two indices\n    seen = {}\n    for i, n in enumerate(nums):\n        diff = target - n\n        if diff in seen:\n            return sorted([seen[diff], i])\n        seen[n] = i\n    return []\n",
            "javascript": "function solve(data) {\n  const { nums, target } = data;\n  const seen = new Map();\n  for (let i = 0; i < nums.length; i++) {\n    const diff = target - nums[i];\n    if (seen.has(diff)) return [seen.get(diff), i].sort((a, b) => a - b);\n    seen.set(nums[i], i);\n  }\n  return [];\n}\n",
        },
        "test_cases": [
            ({"nums": [2, 7, 11, 15], "target": 9}, [0, 1], False),
            ({"nums": [3, 2, 4], "target": 6}, [1, 2], False),
            ({"nums": [3, 3], "target": 6}, [0, 1], True),
            ({"nums": [-1, -2, -3, -4, -5], "target": -8}, [2, 4], True),
            ({"nums": [10, 20, 30, 40], "target": 50}, [1, 2], True),
            ({"nums": [0, 4, 3, 0], "target": 0}, [0, 3], True),
        ],
    },
    {
        "title": "Valid Palindrome",
        "difficulty": "easy",
        "skill": "Python",
        "function_name": "solve",
        "statement": "Given a string `text`, return `true` if it is a palindrome after converting to lowercase and removing non-alphanumeric characters, else `false`.",
        "constraints": "0 <= len(text) <= 10^5.",
        "examples": [{"input": "{\"text\": \"A man, a plan, a canal: Panama\"}", "output": "true"}],
        "starter_code": {
            "python": "def solve(data):\n    s = ''.join(ch.lower() for ch in data['text'] if ch.isalnum())\n    return s == s[::-1]\n",
            "javascript": "function solve(data) {\n  const s = data.text.toLowerCase().replace(/[^a-z0-9]/g, '');\n  return s === s.split('').reverse().join('');\n}\n",
        },
        "test_cases": [
            ({"text": "A man, a plan, a canal: Panama"}, True, False),
            ({"text": "race a car"}, False, False),
            ({"text": ""}, True, True),
            ({"text": "No 'x' in Nixon"}, True, True),
            ({"text": "12321"}, True, True),
            ({"text": "hello world"}, False, True),
        ],
    },
    {
        "title": "Count Vowels",
        "difficulty": "easy",
        "skill": "JavaScript",
        "function_name": "solve",
        "statement": "Return the total number of vowels (`a, e, i, o, u`, case-insensitive) in the input string `text`.",
        "constraints": "0 <= len(text) <= 10^5.",
        "examples": [{"input": "{\"text\": \"Mr.Career AI\"}", "output": "4"}],
        "starter_code": {
            "python": "def solve(data):\n    return sum(1 for c in data['text'].lower() if c in 'aeiou')\n",
            "javascript": "function solve(data) {\n  return (data.text.match(/[aeiou]/gi) || []).length;\n}\n",
        },
        "test_cases": [
            ({"text": "Mr.Career AI"}, 4, False),
            ({"text": "rhythm"}, 0, False),
            ({"text": "AEIOUaeiou"}, 10, True),
            ({"text": "Bengaluru"}, 4, True),
            ({"text": ""}, 0, True),
            ({"text": "Python Developer"}, 5, True),
        ],
    },
    {
        "title": "FizzBuzz List",
        "difficulty": "easy",
        "skill": "Python",
        "function_name": "solve",
        "statement": "Given integer `n`, return a list from 1 to `n` replacing multiples of 3 with `'Fizz'`, multiples of 5 with `'Buzz'`, and multiples of both with `'FizzBuzz'`. Other numbers should be strings.",
        "constraints": "1 <= n <= 1000.",
        "examples": [{"input": "{\"n\": 5}", "output": "[\"1\",\"2\",\"Fizz\",\"4\",\"Buzz\"]"}],
        "starter_code": {
            "python": "def solve(data):\n    res = []\n    for i in range(1, data['n'] + 1):\n        if i % 15 == 0:\n            res.append('FizzBuzz')\n        elif i % 3 == 0:\n            res.append('Fizz')\n        elif i % 5 == 0:\n            res.append('Buzz')\n        else:\n            res.append(str(i))\n    return res\n",
            "javascript": "function solve(data) {\n  const res = [];\n  for (let i = 1; i <= data.n; i++) {\n    if (i % 15 === 0) res.push('FizzBuzz');\n    else if (i % 3 === 0) res.push('Fizz');\n    else if (i % 5 === 0) res.push('Buzz');\n    else res.push(String(i));\n  }\n  return res;\n}\n",
        },
        "test_cases": [
            ({"n": 5}, ["1", "2", "Fizz", "4", "Buzz"], False),
            ({"n": 3}, ["1", "2", "Fizz"], False),
            ({"n": 1}, ["1"], True),
            ({"n": 15}, ["1","2","Fizz","4","Buzz","Fizz","7","8","Fizz","Buzz","11","Fizz","13","14","FizzBuzz"], True),
            ({"n": 6}, ["1","2","Fizz","4","Buzz","Fizz"], True),
            ({"n": 10}, ["1","2","Fizz","4","Buzz","Fizz","7","8","Fizz","Buzz"], True),
        ],
    },
    {
        "title": "Maximum Element Gap",
        "difficulty": "easy",
        "skill": "DSA",
        "function_name": "solve",
        "statement": "Given a list of integers `nums`, return `max(nums) - min(nums)`. Return `0` if empty or single element.",
        "constraints": "0 <= len(nums) <= 10^5.",
        "examples": [{"input": "{\"nums\": [4, 9, 1, 7]}", "output": "8"}],
        "starter_code": {
            "python": "def solve(data):\n    nums = data['nums']\n    if len(nums) < 2:\n        return 0\n    return max(nums) - min(nums)\n",
            "javascript": "function solve(data) {\n  if (data.nums.length < 2) return 0;\n  return Math.max(...data.nums) - Math.min(...data.nums);\n}\n",
        },
        "test_cases": [
            ({"nums": [4, 9, 1, 7]}, 8, False),
            ({"nums": [5]}, 0, False),
            ({"nums": []}, 0, True),
            ({"nums": [-10, 5, 2]}, 15, True),
            ({"nums": [7, 7, 7]}, 0, True),
            ({"nums": [100, 1, 50]}, 99, True),
        ],
    },
    {
        "title": "Group Anagrams Count",
        "difficulty": "medium",
        "skill": "DSA",
        "function_name": "solve",
        "statement": "Given a list of lowercase words `words`, return the number of distinct anagram groups.",
        "constraints": "0 <= len(words) <= 10^4.",
        "examples": [{"input": "{\"words\": [\"eat\",\"tea\",\"tan\",\"ate\",\"nat\",\"bat\"]}", "output": "3"}],
        "starter_code": {
            "python": "def solve(data):\n    groups = set(''.join(sorted(w)) for w in data['words'])\n    return len(groups)\n",
            "javascript": "function solve(data) {\n  const s = new Set(data.words.map(w => w.split('').sort().join('')));\n  return s.size;\n}\n",
        },
        "test_cases": [
            ({"words": ["eat", "tea", "tan", "ate", "nat", "bat"]}, 3, False),
            ({"words": ["abc", "bca", "cab"]}, 1, False),
            ({"words": []}, 0, True),
            ({"words": ["a", "b", "c"]}, 3, True),
            ({"words": ["listen", "silent", "enlist", "hello"]}, 2, True),
            ({"words": ["x"]}, 1, True),
        ],
    },
    {
        "title": "Valid Parentheses",
        "difficulty": "medium",
        "skill": "DSA",
        "function_name": "solve",
        "statement": "Determine if string `s` containing `'()[]{}'` has validly matched and nested brackets.",
        "constraints": "0 <= len(s) <= 10^4.",
        "examples": [{"input": "{\"s\": \"({[]})\"}", "output": "true"}],
        "starter_code": {
            "python": "def solve(data):\n    pairs = {')': '(', ']': '[', '}': '{'}\n    st = []\n    for ch in data['s']:\n        if ch in pairs:\n            if not st or st.pop() != pairs[ch]:\n                return False\n        else:\n            st.append(ch)\n    return not st\n",
            "javascript": "function solve(data) {\n  const pairs = { ')': '(', ']': '[', '}': '{' };\n  const st = [];\n  for (const ch of data.s) {\n    if (pairs[ch]) {\n      if (st.pop() !== pairs[ch]) return false;\n    } else st.push(ch);\n  }\n  return st.length === 0;\n}\n",
        },
        "test_cases": [
            ({"s": "({[]})"}, True, False),
            ({"s": "([)]"}, False, False),
            ({"s": "()[]{}"}, True, True),
            ({"s": "("}, False, True),
            ({"s": ""}, True, True),
            ({"s": "{[()]}"}, True, True),
        ],
    },
    {
        "title": "Best Time to Buy and Sell Stock",
        "difficulty": "medium",
        "skill": "DSA",
        "function_name": "solve",
        "statement": "Given daily stock `prices`, return the maximum profit achievable from one buy followed by one sell. Return `0` if no profit is possible.",
        "constraints": "0 <= len(prices) <= 10^5.",
        "examples": [{"input": "{\"prices\": [7,1,5,3,6,4]}", "output": "5"}],
        "starter_code": {
            "python": "def solve(data):\n    min_p, best = float('inf'), 0\n    for p in data['prices']:\n        min_p = min(min_p, p)\n        best = max(best, p - min_p)\n    return best\n",
            "javascript": "function solve(data) {\n  let minP = Infinity, best = 0;\n  for (const p of data.prices) {\n    if (p < minP) minP = p;\n    if (p - minP > best) best = p - minP;\n  }\n  return best;\n}\n",
        },
        "test_cases": [
            ({"prices": [7, 1, 5, 3, 6, 4]}, 5, False),
            ({"prices": [7, 6, 4, 3, 1]}, 0, False),
            ({"prices": [1, 2, 3, 4]}, 3, True),
            ({"prices": [2, 4, 1]}, 2, True),
            ({"prices": []}, 0, True),
            ({"prices": [5, 5, 5]}, 0, True),
        ],
    },
    {
        "title": "Longest Unique Substring Length",
        "difficulty": "medium",
        "skill": "JavaScript",
        "function_name": "solve",
        "statement": "Return the length of the longest substring without repeating characters in string `s`.",
        "constraints": "0 <= len(s) <= 10^4.",
        "examples": [{"input": "{\"s\": \"abcabcbb\"}", "output": "3"}],
        "starter_code": {
            "python": "def solve(data):\n    s = data['s']\n    seen, left, best = {}, 0, 0\n    for right, ch in enumerate(s):\n        if ch in seen and seen[ch] >= left:\n            left = seen[ch] + 1\n        seen[ch] = right\n        best = max(best, right - left + 1)\n    return best\n",
            "javascript": "function solve(data) {\n  const seen = new Map();\n  let left = 0, best = 0;\n  for (let r = 0; r < data.s.length; r++) {\n    const ch = data.s[r];\n    if (seen.has(ch) && seen.get(ch) >= left) left = seen.get(ch) + 1;\n    seen.set(ch, r);\n    best = Math.max(best, r - left + 1);\n  }\n  return best;\n}\n",
        },
        "test_cases": [
            ({"s": "abcabcbb"}, 3, False),
            ({"s": "bbbbb"}, 1, False),
            ({"s": "pwwkew"}, 3, True),
            ({"s": ""}, 0, True),
            ({"s": "abcdef"}, 6, True),
            ({"s": "dvdf"}, 3, True),
        ],
    },
    {
        "title": "Merge Overlapping Intervals",
        "difficulty": "medium",
        "skill": "System Design",
        "function_name": "solve",
        "statement": "Given a list of `[start, end]` intervals representing booked consultation slots, merge all overlapping intervals and return them sorted.",
        "constraints": "0 <= len(intervals) <= 10^4.",
        "examples": [{"input": "{\"intervals\": [[1,3],[2,6],[8,10],[15,18]]}", "output": "[[1,6],[8,10],[15,18]]"}],
        "starter_code": {
            "python": "def solve(data):\n    ints = sorted(data['intervals'])\n    merged = []\n    for s, e in ints:\n        if not merged or s > merged[-1][1]:\n            merged.append([s, e])\n        else:\n            merged[-1][1] = max(merged[-1][1], e)\n    return merged\n",
            "javascript": "function solve(data) {\n  const ints = [...data.intervals].sort((a, b) => a[0] - b[0]);\n  const merged = [];\n  for (const [s, e] of ints) {\n    if (!merged.length || s > merged[merged.length - 1][1]) merged.push([s, e]);\n    else merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], e);\n  }\n  return merged;\n}\n",
        },
        "test_cases": [
            ({"intervals": [[1, 3], [2, 6], [8, 10], [15, 18]]}, [[1, 6], [8, 10], [15, 18]], False),
            ({"intervals": [[1, 4], [4, 5]]}, [[1, 5]], False),
            ({"intervals": []}, [], True),
            ({"intervals": [[5, 8], [1, 3]]}, [[1, 3], [5, 8]], True),
            ({"intervals": [[1, 10], [2, 3], [4, 5]]}, [[1, 10]], True),
            ({"intervals": [[1, 2], [2, 3], [3, 4]]}, [[1, 4]], True),
        ],
    },
    # 5 Role-Specific Problems (SQL-style aggregation, API logic, ML metrics, etc.)
    {
        "title": "SQL-Style Top Spender by Dept",
        "difficulty": "medium",
        "skill": "SQL",
        "function_name": "solve",
        "statement": "Given `rows` (list of `{dept, amount}` dicts), compute total spend per department and return a dict sorted alphabetically by dept name.",
        "constraints": "Each row has string `dept` and numeric `amount`.",
        "examples": [{"input": "{\"rows\": [{\"dept\":\"AI\",\"amount\":200},{\"dept\":\"Web\",\"amount\":150},{\"dept\":\"AI\",\"amount\":100}]}", "output": "{\"AI\":300,\"Web\":150}"}],
        "starter_code": {
            "python": "def solve(data):\n    totals = {}\n    for r in data['rows']:\n        totals[r['dept']] = totals.get(r['dept'], 0) + r['amount']\n    return dict(sorted(totals.items()))\n",
            "javascript": "function solve(data) {\n  const totals = {};\n  for (const r of data.rows) totals[r.dept] = (totals[r.dept] || 0) + r.amount;\n  return Object.fromEntries(Object.keys(totals).sort().map(k => [k, totals[k]]));\n}\n",
        },
        "test_cases": [
            ({"rows": [{"dept": "AI", "amount": 200}, {"dept": "Web", "amount": 150}, {"dept": "AI", "amount": 100}]}, {"AI": 300, "Web": 150}, False),
            ({"rows": [{"dept": "Ops", "amount": 50}]}, {"Ops": 50}, False),
            ({"rows": []}, {}, True),
            ({"rows": [{"dept": "B", "amount": 10}, {"dept": "A", "amount": 20}, {"dept": "B", "amount": 5}]}, {"A": 20, "B": 15}, True),
            ({"rows": [{"dept": "Data", "amount": 120}, {"dept": "Data", "amount": 80}]}, {"Data": 200}, True),
            ({"rows": [{"dept": "ML", "amount": 0}, {"dept": "UI", "amount": 40}]}, {"ML": 0, "UI": 40}, True),
        ],
    },
    {
        "title": "API Rate Limiter Window",
        "difficulty": "medium",
        "skill": "REST APIs",
        "function_name": "solve",
        "statement": "Given sorted request `timestamps` (in seconds), window size `window`, and `limit`, return how many requests are **allowed** when enforcing a sliding window cap of `limit` requests inside `(t - window, t]`.",
        "constraints": "Timestamps are non-decreasing integers.",
        "examples": [{"input": "{\"timestamps\": [1,2,3,4,12], \"window\": 10, \"limit\": 3}", "output": "4"}],
        "starter_code": {
            "python": "def solve(data):\n    kept = []\n    for t in data['timestamps']:\n        kept = [x for x in kept if x > t - data['window']]\n        if len(kept) < data['limit']:\n            kept.append(t)\n    # Count total allowed by tracking counter\n    kept, allowed = [], 0\n    for t in data['timestamps']:\n        kept = [x for x in kept if x > t - data['window']]\n        if len(kept) < data['limit']:\n            kept.append(t)\n            allowed += 1\n    return allowed\n",
            "javascript": "function solve(data) {\n  let kept = [], allowed = 0;\n  for (const t of data.timestamps) {\n    kept = kept.filter(x => x > t - data.window);\n    if (kept.length < data.limit) { kept.push(t); allowed++; }\n  }\n  return allowed;\n}\n",
        },
        "test_cases": [
            ({"timestamps": [1, 2, 3, 4, 12], "window": 10, "limit": 3}, 4, False),
            ({"timestamps": [1, 1, 1, 1], "window": 5, "limit": 2}, 2, False),
            ({"timestamps": [], "window": 10, "limit": 5}, 0, True),
            ({"timestamps": [0, 10, 20, 30], "window": 5, "limit": 1}, 4, True),
            ({"timestamps": [1, 2, 3, 10, 11], "window": 10, "limit": 2}, 3, True),
            ({"timestamps": [5, 6, 7], "window": 1, "limit": 1}, 3, True),
        ],
    },
    {
        "title": "Binary Classification F1 Score",
        "difficulty": "hard",
        "skill": "Machine Learning",
        "function_name": "solve",
        "statement": "Given `y_true` and `y_pred` binary lists (0/1), return the **F1 score** rounded to 2 decimal places. Return `0.0` if precision + recall is 0.",
        "constraints": "len(y_true) == len(y_pred).",
        "examples": [{"input": "{\"y_true\": [1,0,1,1], \"y_pred\": [1,0,0,1]}", "output": "0.8"}],
        "starter_code": {
            "python": "def solve(data):\n    tp = sum(1 for a, b in zip(data['y_true'], data['y_pred']) if a == 1 and b == 1)\n    fp = sum(1 for a, b in zip(data['y_true'], data['y_pred']) if a == 0 and b == 1)\n    fn = sum(1 for a, b in zip(data['y_true'], data['y_pred']) if a == 1 and b == 0)\n    if 2 * tp + fp + fn == 0:\n        return 0.0\n    return round((2 * tp) / (2 * tp + fp + fn), 2)\n",
            "javascript": "function solve(data) {\n  let tp = 0, fp = 0, fn = 0;\n  for (let i = 0; i < data.y_true.length; i++) {\n    const a = data.y_true[i], b = data.y_pred[i];\n    if (a === 1 && b === 1) tp++;\n    else if (a === 0 && b === 1) fp++;\n    else if (a === 1 && b === 0) fn++;\n  }\n  const denom = 2 * tp + fp + fn;\n  return denom === 0 ? 0 : Math.round(((2 * tp) / denom) * 100) / 100;\n}\n",
        },
        "test_cases": [
            ({"y_true": [1, 0, 1, 1], "y_pred": [1, 0, 0, 1]}, 0.8, False),
            ({"y_true": [0, 0, 0], "y_pred": [0, 0, 0]}, 0.0, False),
            ({"y_true": [1, 1, 0, 0], "y_pred": [1, 1, 0, 0]}, 1.0, True),
            ({"y_true": [1, 0, 1, 0], "y_pred": [0, 1, 0, 1]}, 0.0, True),
            ({"y_true": [1, 1, 1, 0, 0], "y_pred": [1, 1, 0, 1, 0]}, 0.67, True),
            ({"y_true": [1], "y_pred": [1]}, 1.0, True),
        ],
    },
    {
        "title": "Cosine Similarity Between Skill Vectors",
        "difficulty": "hard",
        "skill": "NLP",
        "function_name": "solve",
        "statement": "Compute cosine similarity between two numeric vectors `a` and `b`, rounded to 2 decimal places. Return `0.0` if either vector has zero norm.",
        "constraints": "len(a) == len(b).",
        "examples": [{"input": "{\"a\": [1,2,3], \"b\": [1,2,3]}", "output": "1.0"}],
        "starter_code": {
            "python": "import math\ndef solve(data):\n    a, b = data['a'], data['b']\n    dot = sum(x * y for x, y in zip(a, b))\n    na = math.sqrt(sum(x * x for x in a))\n    nb = math.sqrt(sum(y * y for y in b))\n    if na == 0 or nb == 0:\n        return 0.0\n    return round(dot / (na * nb), 2)\n",
            "javascript": "function solve(data) {\n  const { a, b } = data;\n  let dot = 0, na = 0, nb = 0;\n  for (let i = 0; i < a.length; i++) { dot += a[i]*b[i]; na += a[i]*a[i]; nb += b[i]*b[i]; }\n  if (na === 0 || nb === 0) return 0;\n  return Math.round((dot / (Math.sqrt(na) * Math.sqrt(nb))) * 100) / 100;\n}\n",
        },
        "test_cases": [
            ({"a": [1, 2, 3], "b": [1, 2, 3]}, 1.0, False),
            ({"a": [1, 0], "b": [0, 1]}, 0.0, False),
            ({"a": [0, 0], "b": [1, 2]}, 0.0, True),
            ({"a": [1, 1], "b": [1, 0]}, 0.71, True),
            ({"a": [3, 4], "b": [6, 8]}, 1.0, True),
            ({"a": [1, -1], "b": [-1, 1]}, -1.0, True),
        ],
    },
    {
        "title": "Flatten Nested JSON Keys",
        "difficulty": "medium",
        "skill": "React",
        "function_name": "solve",
        "statement": "Flatten a nested dictionary `obj` into dot-separated keys sorted alphabetically.",
        "constraints": "Values may be nested dicts or primitives.",
        "examples": [{"input": "{\"obj\": {\"a\": {\"b\": 1}, \"c\": 2}}", "output": "{\"a.b\":1,\"c\":2}"}],
        "starter_code": {
            "python": "def solve(data):\n    out = {}\n    def walk(prefix, node):\n        for k, v in node.items():\n            key = f'{prefix}.{k}' if prefix else k\n            if isinstance(v, dict):\n                walk(key, v)\n            else:\n                out[key] = v\n    walk('', data['obj'])\n    return dict(sorted(out.items()))\n",
            "javascript": "function solve(data) {\n  const out = {};\n  function walk(prefix, node) {\n    for (const [k, v] of Object.entries(node)) {\n      const key = prefix ? `${prefix}.${k}` : k;\n      if (v && typeof v === 'object' && !Array.isArray(v)) walk(key, v);\n      else out[key] = v;\n    }\n  }\n  walk('', data.obj);\n  return Object.fromEntries(Object.keys(out).sort().map(k => [k, out[k]]));\n}\n",
        },
        "test_cases": [
            ({"obj": {"a": {"b": 1}, "c": 2}}, {"a.b": 1, "c": 2}, False),
            ({"obj": {"user": {"name": "Aarav"}}}, {"user.name": "Aarav"}, False),
            ({"obj": {}}, {}, True),
            ({"obj": {"x": {"y": {"z": 3}}}}, {"x.y.z": 3}, True),
            ({"obj": {"b": 2, "a": 1}}, {"a": 1, "b": 2}, True),
            ({"obj": {"k": {"a": True, "b": False}}}, {"k.a": True, "k.b": False}, True),
        ],
    },
]

# 8. 6 Featured Career Consultants (using our 6 photorealistic portraits!)
CONSULTANTS = [
    {
        "name": "Priya Nair",
        "email": "priya@mrcareer.in",
        "title": "Senior Software Architect & Full-Stack Mentor",
        "avatar_url": "/assets/priya.jpg",
        "bio": "11+ years scaling distributed products at Bengaluru SaaS leaders. Specializes in resume positioning, system design interviews, and React/Node architecture reviews.",
        "specializations": ["Full Stack", "System Design", "Resume Review", "Mock Interviews"],
        "languages": ["English", "Hindi", "Malayalam"],
        "modes": ["chat", "audio", "video"],
        "experience_years": 11,
        "rate_per_min": 30,
        "slot_price_15m": 349,
        "slot_price_30m": 599,
        "slot_price_60m": 999,
        "commission_pct": 20,
        "status": "online",
        "rating_avg": 4.9,
        "reviews_count": 148,
        "total_sessions": 412,
    },
    {
        "name": "Arjun Mehta",
        "email": "arjun@mrcareer.in",
        "title": "Principal AI / ML Director & GenAI Coach",
        "avatar_url": "/assets/arjun.jpg",
        "bio": "Ex-Google Research engineer helping students and working devs transition into ML Engineer, NLP, and GenAI/RAG roles with production portfolio projects.",
        "specializations": ["AI / ML", "GenAI & LLMs", "Portfolio Review", "Career Switch"],
        "languages": ["English", "Hindi"],
        "modes": ["chat", "audio", "video"],
        "experience_years": 12,
        "rate_per_min": 45,
        "slot_price_15m": 499,
        "slot_price_30m": 899,
        "slot_price_60m": 1599,
        "commission_pct": 22,
        "status": "online",
        "rating_avg": 4.95,
        "reviews_count": 112,
        "total_sessions": 286,
    },
    {
        "name": "Meera Kulkarni",
        "email": "meera@mrcareer.in",
        "title": "Lead HR Strategist & Executive Interview Coach",
        "avatar_url": "/assets/meera.jpg",
        "bio": "15 years hiring across top Indian tech companies. Expert in behavioral STAR storytelling, salary negotiation, and final-round executive confidence.",
        "specializations": ["HR Prep", "Salary Negotiation", "Behavioral", "Freshers Placement"],
        "languages": ["English", "Hindi", "Marathi"],
        "modes": ["chat", "audio", "video"],
        "experience_years": 15,
        "rate_per_min": 25,
        "slot_price_15m": 299,
        "slot_price_30m": 499,
        "slot_price_60m": 849,
        "commission_pct": 18,
        "status": "online",
        "rating_avg": 4.88,
        "reviews_count": 203,
        "total_sessions": 584,
    },
    {
        "name": "Rohan Deshmukh",
        "email": "rohan@mrcareer.in",
        "title": "Staff Backend Engineer & DSA Specialist",
        "avatar_url": "/assets/rohan.jpg",
        "bio": "Mentored 300+ engineers to crack SDE-1/SDE-2 coding rounds at product startups. Focused on Python, Java, SQL tuning, and clean API design.",
        "specializations": ["DSA", "Backend", "SQL", "Coding Rounds"],
        "languages": ["English", "Hindi", "Marathi"],
        "modes": ["chat", "video"],
        "experience_years": 9,
        "rate_per_min": 28,
        "slot_price_15m": 329,
        "slot_price_30m": 549,
        "slot_price_60m": 949,
        "commission_pct": 20,
        "status": "busy",
        "rating_avg": 4.82,
        "reviews_count": 94,
        "total_sessions": 241,
    },
    {
        "name": "Kavya Iyer",
        "email": "kavya@mrcareer.in",
        "title": "Data Science Lead & Analytics Mentor",
        "avatar_url": "/assets/kavya.jpg",
        "bio": "Specializes in Data Analyst, Product Analyst, and BI roadmaps—case studies, SQL live drills, Power BI storytelling, and internship prep.",
        "specializations": ["Data Science", "Analytics", "SQL", "Case Studies"],
        "languages": ["English", "Tamil", "Hindi"],
        "modes": ["chat", "audio", "video"],
        "experience_years": 8,
        "rate_per_min": 22,
        "slot_price_15m": 249,
        "slot_price_30m": 449,
        "slot_price_60m": 799,
        "commission_pct": 20,
        "status": "online",
        "rating_avg": 4.86,
        "reviews_count": 76,
        "total_sessions": 195,
    },
    {
        "name": "Vikramaditya Rao",
        "email": "vikram@mrcareer.in",
        "title": "Principal Cloud, DevOps & Security Architect",
        "avatar_url": "/assets/vikram.jpg",
        "bio": "AWS & Kubernetes certified architect guiding freshers and sysadmins into Cloud/SRE and Cybersecurity engineering with real lab reviews.",
        "specializations": ["Cloud & DevOps", "AWS", "Kubernetes", "Cybersecurity"],
        "languages": ["English", "Telugu", "Hindi"],
        "modes": ["chat", "audio", "video"],
        "experience_years": 13,
        "rate_per_min": 35,
        "slot_price_15m": 399,
        "slot_price_30m": 699,
        "slot_price_60m": 1249,
        "commission_pct": 20,
        "status": "offline",
        "rating_avg": 4.9,
        "reviews_count": 88,
        "total_sessions": 220,
    },
]

# 9. Day-in-the-Life Task Simulations (F15)
SIMULATIONS = [
    {
        "id": "sim-backend",
        "role": "Backend Developer",
        "title": "Friday 4 PM Production Latency Spike",
        "summary": "Your checkout API P95 latency suddenly spiked from 120ms to 3.4s after a deploy. Work through 3 high-stakes decisions.",
        "duration_min": 10,
        "scenarios": [
            {
                "step": 1,
                "context": "Slack alert: Checkout endpoint is timing out for 18% of requests right after PR #482 merged.",
                "prompt": "What is your very first action?",
                "options": [
                    {"text": "Check metrics/logs (DB slow queries, CPU, error rate) and prepare rollback if needed.", "score": 35, "feedback": "Strong SRE instinct: observe before guessing and protect users with a rollback plan."},
                    {"text": "Immediately restart all servers without checking logs.", "score": 10, "feedback": "Restarting wipes ephemeral clues and may not solve an inefficient query or bad code."},
                    {"text": "Ask frontend team to increase HTTP timeout to 30 seconds.", "score": 5, "feedback": "Masking timeouts makes user experience worse and piles up open connections."},
                ],
            },
            {
                "step": 2,
                "context": "Logs reveal a new query joining `orders` and `payments` without an index on `payment_ref` doing full table scans.",
                "prompt": "How do you mitigate safely in production?",
                "options": [
                    {"text": "Rollback PR #482 or ship `CREATE INDEX CONCURRENTLY` after confirming lock safety.", "score": 35, "feedback": "Excellent! `CONCURRENTLY` avoids blocking production writes while fixing the root cause."},
                    {"text": "Drop old historical rows from `orders` to shrink the table.", "score": 0, "feedback": "Never delete production financial data to speed up a query."},
                    {"text": "Add a blocking `CREATE INDEX` directly inside the peak traffic window.", "score": 15, "feedback": "A standard index build can lock writes in Postgres during peak hours."},
                ],
            },
            {
                "step": 3,
                "context": "Latency returns to 95ms. Your manager asks for a post-mortem update.",
                "prompt": "What do you include in the post-mortem?",
                "options": [
                    {"text": "Blameless timeline, root cause, user impact, and preventive action items (EXPLAIN check in CI).", "score": 30, "feedback": "Textbook engineering leadership: blameless, measurable, and systemic prevention."},
                    {"text": "Name the developer who merged PR #482 and ask them to be careful.", "score": 5, "feedback": "Blame culture hides future risks instead of fixing process gaps."},
                    {"text": "Just post 'Fixed!' and close the ticket.", "score": 10, "feedback": "Without action items, the same regression will happen again."},
                ],
            },
        ],
    },
    {
        "id": "sim-ml",
        "role": "ML Engineer",
        "title": "Model Accuracy Dropped After Launch",
        "summary": "Your resume-screening ML model scored 94% offline, but recruiters report poor rankings in week 1.",
        "duration_min": 8,
        "scenarios": [
            {
                "step": 1,
                "context": "Offline AUC was 0.94, yet real-world precision plunged to 0.58.",
                "prompt": "What is the most likely culprit to inspect first?",
                "options": [
                    {"text": "Train-serve skew, data leakage in offline split, or feature distribution drift.", "score": 35, "feedback": "Spot on! Most sudden offline-vs-online drops come from leakage or skew."},
                    {"text": "Immediately train a 10x bigger neural network.", "score": 10, "feedback": "Scaling model size amplifies leakage/skew instead of diagnosing it."},
                    {"text": "Tell recruiters to lower their expectations.", "score": 0, "feedback": "Ignoring user feedback erodes trust in ML products."},
                ],
            },
            {
                "step": 2,
                "context": "You discover `hire_date` leaked indirectly via an encoded feature during preprocessing.",
                "prompt": "How do you fix your evaluation pipeline?",
                "options": [
                    {"text": "Remove leaky feature, fit preprocessing strictly on time-split train fold, and re-benchmark.", "score": 35, "feedback": "Clean ML engineering! Time-based splits mimic production reality."},
                    {"text": "Add more regularization while keeping the leaky feature.", "score": 10, "feedback": "Regularization does not eliminate target leakage."},
                    {"text": "Randomly drop 20% of validation rows.", "score": 5, "feedback": "This corrupts metrics without solving leakage."},
                ],
            },
            {
                "step": 3,
                "context": "Clean model is redeployed with 0.86 real AUC.",
                "prompt": "How do you prevent this permanently?",
                "options": [
                    {"text": "Add automated drift checks, feature schema tests, and shadow-mode rollout before full traffic.", "score": 30, "feedback": "Mature MLOps discipline keeps production models trustworthy."},
                    {"text": "Check accuracy manually once a quarter.", "score": 10, "feedback": "Quarterly checks catch silent failures far too late."},
                    {"text": "Disable retraining forever.", "score": 5, "feedback": "Models decay over time as hiring language and skills evolve."},
                ],
            },
        ],
    },
    {
        "id": "sim-data",
        "role": "Data Analyst",
        "title": "Executive Dashboard Contradicts Finance",
        "summary": "The VP notices your conversion & revenue numbers differ by 12% from Finance's sheet before a board review.",
        "duration_min": 8,
        "scenarios": [
            {
                "step": 1,
                "context": "Your Power BI report shows ₹42L monthly revenue; Finance reports ₹37.5L.",
                "prompt": "How do you investigate the ₹4.5L discrepancy?",
                "options": [
                    {"text": "Reconcile filters: refunds, cancelled orders, timezone cutoffs, and duplicate JOIN rows.", "score": 35, "feedback": "Systematic reconciliation finds metric definition and SQL join bugs quickly."},
                    {"text": "Multiply your numbers by 0.89 so they match Finance.", "score": 0, "feedback": "Hardcoding arbitrary scaling destroys data integrity."},
                    {"text": "Delete the Finance spreadsheet.", "score": 0, "feedback": "Always reconcile objectively across stakeholders."},
                ],
            },
            {
                "step": 2,
                "context": "You find a LEFT JOIN against `coupons` duplicated multi-coupon orders and omitted refunds.",
                "prompt": "How do you correct the SQL query?",
                "options": [
                    {"text": "Pre-aggregate coupons by `order_id`, subtract refunds, and validate totals against Finance ledger.", "score": 35, "feedback": "Perfect! Pre-aggregating avoids fan-out double counting."},
                    {"text": "Use `SELECT DISTINCT *` and hope duplicates disappear.", "score": 10, "feedback": "DISTINCT hides join flaws and can drop valid rows."},
                    {"text": "Remove the coupons table completely without checking.", "score": 15, "feedback": "Always verify whether discount logic still impacts net revenue."},
                ],
            },
            {
                "step": 3,
                "context": "Both reports now match to the rupee.",
                "prompt": "What final deliverable builds executive trust?",
                "options": [
                    {"text": "Document one metric dictionary (Net Revenue formula) + add automated row-count/delta checks.", "score": 30, "feedback": "A shared semantic layer ensures single-source-of-truth reporting."},
                    {"text": "Send a screenshot with no explanation.", "score": 10, "feedback": "Stakeholders need confidence in why the fix holds going forward."},
                    {"text": "Hide the change log.", "score": 0, "feedback": "Transparency builds long-term analytics credibility."},
                ],
            },
        ],
    },
]

files = {
    "skills.json": skills_json,
    "occupations.json": occupations_json,
    "sample_jobs.json": jobs_json,
    "learning_resources.json": learning_json,
    "question_bank.json": question_bank,
    "quiz_questions.json": quiz_json,
    "coding_problems.json": CODING_PROBLEMS,
    "consultants.json": CONSULTANTS,
    "simulations.json": SIMULATIONS,
}

for fname, data in files.items():
    with open(os.path.join(DATA_DIR, fname), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Wrote {fname}: {len(data)} records")
