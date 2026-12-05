"""Everything personal lives here. Edit this file, then run fetch_stats.py + build.py."""

USER = "aniketmondal1210"
NAME = "Aniket Mondal"
HOST = "mondal"
TAGLINE = "Turning data into decisions"
ROLE = "Data Scientist · ML Engineer"
DEGREES = ["B.Tech CSE (AI/ML) · LPU", "B.S. Data Science · IIT Madras"]
STACK_LINE = "Python · scikit-learn · TensorFlow"
NOW_LINE = "DSA · Python · Java"
EMAIL = "aniket21destiny@gmail.com"
SITE = "https://aniketmondal.lovable.app/"

# Repos to show first on the projects panel (exact repo names). Leave empty to auto-pick.
PINNED = []
# Repos never shown (the profile repo itself is always skipped).
EXCLUDE = []

# (file key, label, url, accent)
LINKS = [
    ("portfolio", "Portfolio", SITE, "#22d3ee"),
    ("linkedin", "LinkedIn", "https://linkedin.com/in/aniketmondal1210", "#60a5fa"),
    ("email", "Email", "mailto:" + EMAIL, "#fb7185"),
    ("x", "X", "https://twitter.com/aniketmondal121", "#e6ecff"),
    ("kaggle", "Kaggle", "https://kaggle.com/aniket21destiny", "#38bdf8"),
]
CODING = [
    ("leetcode", "LeetCode", "https://www.leetcode.com/aniket21destiny", "#fbbf24"),
    ("codeforces", "Codeforces", "https://codeforces.com/profile/aniketmondal1210", "#60a5fa"),
    ("codechef", "CodeChef", "https://www.codechef.com/users/aniket21dstny", "#d4a373"),
    ("hackerrank", "HackerRank", "https://www.hackerrank.com/aniket21destiny", "#34d399"),
    ("hackerearth", "HackerEarth", "https://www.hackerearth.com/@aniket21destiny", "#a78bfa"),
    ("gfg", "GeeksforGeeks", "https://auth.geeksforgeeks.org/user/aniketmondal1210", "#4ade80"),
    ("stackoverflow", "Stack Overflow", "https://stackoverflow.com/users/22981426", "#fb923c"),
]

# The skill graph: data -> model -> serve -> interface. (label, in_training)
LAYERS = [
    ("Data", "#22d3ee", [("Python", 0), ("NumPy", 0), ("Pandas", 0), ("SQL", 0), ("DSA", 1)]),
    ("Model", "#a78bfa", [("scikit-learn", 0), ("TensorFlow", 0), ("OpenCV", 0), ("Seaborn", 0), ("Jupyter", 0)]),
    ("Serve", "#f472b6", [("Flask", 0), ("Django", 0), ("Streamlit", 0), ("Java", 1), ("Git", 0)]),
    ("Interface", "#fbbf24", [("HTML/CSS/JS", 0), ("Bootstrap", 0), ("Vue", 0), ("Figma", 0)]),
]

TRAINING = [
    ("DSA", "Sharpening problem-solving with data structures and algorithms.", "#22d3ee"),
    ("Python", "Going deeper to level up everyday coding proficiency.", "#a78bfa"),
    ("Java", "Adding a second language to the toolbox.", "#f472b6"),
]

MARQUEE = ["Python", "NumPy", "Pandas", "scikit-learn", "TensorFlow", "OpenCV", "Matplotlib",
           "Jupyter", "Streamlit", "Flask", "Django", "SQL", "Figma", "Git", "Linux"]

LEETCODE = "aniket21destiny"
CODEFORCES = "aniketmondal1210"
COMPANION = "Tensor"

# Game mode: visitors vote by opening an issue; a workflow counts it. (key, label)
VOTES = [
    ("ml", "Ship an end-to-end ML project"),
    ("dsa", "Grind 100 DSA problems"),
    ("oss", "Make an open-source contribution"),
    ("java", "Build something real in Java"),
]
