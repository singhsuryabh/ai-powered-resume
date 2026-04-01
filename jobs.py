# Expanded sample job listings — used as fallback when no search is performed
# Covers tech, business, data, design, finance, marketing, and more

SAMPLE_JOBS = [
    # ── Tech ──────────────────────────────────────────────────────────────────
    {
        "title": "Software Engineer Intern",
        "company": "Google",
        "description": (
            "Join our team to build scalable backend systems used by billions. "
            "Requires Python or Java, data structures, algorithms, and REST API experience. "
            "Bonus: GCP, distributed systems, open source contributions."
        ),
    },
    {
        "title": "Machine Learning Engineer",
        "company": "OpenAI",
        "description": (
            "Build and deploy ML models at scale. Requires PyTorch or TensorFlow, "
            "experience with LLMs or transformer architectures, Python, and cloud platforms. "
            "PhD or equivalent industry experience preferred."
        ),
    },
    {
        "title": "Full Stack Engineer",
        "company": "Stripe",
        "description": (
            "Build financial infrastructure for the internet. Requires React, Node.js, "
            "TypeScript, PostgreSQL, and experience with high-availability systems. "
            "Knowledge of payments, APIs, or fintech a strong plus."
        ),
    },
    {
        "title": "iOS Engineer",
        "company": "Apple",
        "description": (
            "Design and build innovative iOS applications. Requires Swift, UIKit or SwiftUI, "
            "Core Data, and experience shipping apps to the App Store. "
            "Strong understanding of Apple HIG and accessibility best practices."
        ),
    },
    {
        "title": "Backend Engineer",
        "company": "Uber",
        "description": (
            "Scale real-time systems handling millions of requests per second. "
            "Requires Go or Java, microservices, Kafka, gRPC, and distributed systems. "
            "Experience with geospatial or logistics systems is a plus."
        ),
    },
    {
        "title": "DevOps Engineer",
        "company": "Netflix",
        "description": (
            "Build and maintain CI/CD pipelines and cloud infrastructure. "
            "Requires AWS or GCP, Terraform, Kubernetes, Docker, and Jenkins. "
            "Experience with large-scale media delivery or chaos engineering preferred."
        ),
    },
    {
        "title": "Security Engineer",
        "company": "Cloudflare",
        "description": (
            "Protect internet infrastructure at global scale. "
            "Requires network security, penetration testing, SIEM tools, Python, "
            "and knowledge of OWASP Top 10 and zero-trust architecture."
        ),
    },
    {
        "title": "Software Engineer — New Grad",
        "company": "Microsoft",
        "description": (
            "Join the Azure team building cloud-native developer tools. "
            "Requires C#, .NET, Python or Java, REST APIs, and basic cloud knowledge. "
            "Strong CS fundamentals required."
        ),
    },

    # ── Data ──────────────────────────────────────────────────────────────────
    {
        "title": "Data Analyst",
        "company": "Meta",
        "description": (
            "Analyze large datasets to surface business insights. "
            "Requires SQL, Python (pandas, numpy), data visualization (Tableau or Power BI), "
            "and strong communication skills. A/B testing experience is a plus."
        ),
    },
    {
        "title": "Data Scientist",
        "company": "Airbnb",
        "description": (
            "Apply statistical modeling and ML to drive product decisions. "
            "Requires Python, R, SQL, causal inference, A/B testing, and "
            "experience communicating insights to non-technical stakeholders."
        ),
    },
    {
        "title": "Data Engineer",
        "company": "Snowflake",
        "description": (
            "Design and build data pipelines for petabyte-scale workloads. "
            "Requires Spark, dbt, Airflow, SQL, Python, and experience with "
            "cloud data warehouses (Snowflake, BigQuery, or Redshift)."
        ),
    },
    {
        "title": "Business Intelligence Analyst",
        "company": "Walmart",
        "description": (
            "Turn data into actionable insights for retail operations. "
            "Requires SQL, Tableau or Looker, Excel, and strong business acumen. "
            "Experience with supply chain or e-commerce analytics is a plus."
        ),
    },
    {
        "title": "Quantitative Analyst",
        "company": "Two Sigma",
        "description": (
            "Research and develop systematic trading strategies. "
            "Requires Python, statistics, linear algebra, time series analysis, "
            "and experience with financial data. PhD in STEM preferred."
        ),
    },

    # ── Product / Business ────────────────────────────────────────────────────
    {
        "title": "Product Manager Intern",
        "company": "Amazon",
        "description": (
            "Drive product strategy for customer-facing features. "
            "Requires analytical thinking, cross-functional collaboration, "
            "and experience with agile development. MBA or technical background preferred."
        ),
    },
    {
        "title": "Product Manager",
        "company": "Figma",
        "description": (
            "Own the roadmap for collaborative design tooling. "
            "Requires 3+ years PM experience, strong design intuition, "
            "data-driven decision making, and ability to work with engineering and design."
        ),
    },
    {
        "title": "Business Analyst",
        "company": "McKinsey & Company",
        "description": (
            "Help clients solve complex business challenges through data-driven insights. "
            "Requires Excel, PowerPoint, structured problem-solving, and strong communication. "
            "Finance, operations, or strategy experience is a plus."
        ),
    },
    {
        "title": "Operations Analyst",
        "company": "DoorDash",
        "description": (
            "Optimize marketplace operations across logistics and supply. "
            "Requires SQL, Excel, Python or R, and experience with operations research. "
            "Strong analytical mindset and bias for action required."
        ),
    },
    {
        "title": "Strategy & Operations",
        "company": "Notion",
        "description": (
            "Shape go-to-market strategy and business operations. "
            "Requires analytical rigor, cross-functional leadership, SQL, "
            "and a track record of driving measurable business results."
        ),
    },

    # ── Finance ───────────────────────────────────────────────────────────────
    {
        "title": "Investment Banking Analyst",
        "company": "Goldman Sachs",
        "description": (
            "Support M&A and capital markets transactions for global clients. "
            "Requires Excel (financial modeling), PowerPoint, accounting fundamentals, "
            "and strong attention to detail. Finance or economics degree preferred."
        ),
    },
    {
        "title": "Financial Analyst",
        "company": "BlackRock",
        "description": (
            "Analyze investment portfolios and market trends. "
            "Requires financial modeling, Bloomberg, Excel, CFA progress preferred, "
            "and understanding of fixed income and equity markets."
        ),
    },
    {
        "title": "Venture Capital Analyst",
        "company": "Andreessen Horowitz (a16z)",
        "description": (
            "Source and evaluate early-stage startup investments. "
            "Requires strong network, market research skills, financial modeling, "
            "and passion for emerging technology. Startup experience is a plus."
        ),
    },

    # ── Marketing / Growth ────────────────────────────────────────────────────
    {
        "title": "Growth Marketing Manager",
        "company": "Spotify",
        "description": (
            "Drive user acquisition and retention across digital channels. "
            "Requires experience with paid social, SEO/SEM, email marketing, "
            "A/B testing, and analytics tools like Mixpanel or Amplitude."
        ),
    },
    {
        "title": "Content Marketing Strategist",
        "company": "HubSpot",
        "description": (
            "Build content strategy that drives inbound leads at scale. "
            "Requires SEO expertise, strong writing skills, content analytics, "
            "and experience with CMS platforms and marketing automation."
        ),
    },
    {
        "title": "Brand Manager",
        "company": "Nike",
        "description": (
            "Lead brand campaigns across digital and physical channels. "
            "Requires creative direction experience, campaign analytics, "
            "cross-functional collaboration, and a strong consumer insights background."
        ),
    },

    # ── Design / UX ───────────────────────────────────────────────────────────
    {
        "title": "Product Designer",
        "company": "Linear",
        "description": (
            "Design intuitive interfaces for developer productivity tools. "
            "Requires Figma, strong visual and interaction design skills, "
            "user research experience, and ability to work closely with engineering."
        ),
    },
    {
        "title": "UX Researcher",
        "company": "Slack",
        "description": (
            "Run qualitative and quantitative research to inform product decisions. "
            "Requires experience with usability testing, survey design, interviews, "
            "and communicating findings to product and design stakeholders."
        ),
    },

    # ── AI / Emerging Tech ────────────────────────────────────────────────────
    {
        "title": "AI Product Manager",
        "company": "Anthropic",
        "description": (
            "Define the roadmap for AI-powered developer and consumer products. "
            "Requires deep understanding of LLMs, strong product instincts, "
            "and ability to translate complex AI capabilities into user value."
        ),
    },
    {
        "title": "Prompt Engineer",
        "company": "Scale AI",
        "description": (
            "Design, test, and optimize prompts for large language models. "
            "Requires strong writing skills, understanding of LLM behavior, "
            "Python, and experience evaluating AI output quality."
        ),
    },
    {
        "title": "AI Research Scientist",
        "company": "DeepMind",
        "description": (
            "Advance the state of the art in machine learning research. "
            "Requires PhD in ML/AI, strong publication record, "
            "PyTorch or JAX, and deep knowledge of optimization and neural architectures."
        ),
    },

    # ── Consulting / Management ───────────────────────────────────────────────
    {
        "title": "Management Consultant",
        "company": "Boston Consulting Group",
        "description": (
            "Solve strategic challenges for Fortune 500 clients. "
            "Requires structured problem-solving, Excel, PowerPoint, "
            "client communication, and experience in at least one industry vertical."
        ),
    },
    {
        "title": "Technology Consultant",
        "company": "Deloitte",
        "description": (
            "Implement digital transformation solutions for enterprise clients. "
            "Requires cloud platforms (AWS/Azure), agile methodology, "
            "stakeholder management, and experience with ERP systems or large-scale IT projects."
        ),
    },
]
