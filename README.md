# 🧾 README.md — Full-Stack Developer Test

## 👋 Hello

Thank you for your interest in working with us.
We are glad you are here.

---

## 🧭 Selection Process

1. **Initial screening** — we review your profile.
2. **Take-home test** — this step.
3. **Interview (aptitude + live coding)** — we meet and code together.

This test checks how you:
* find and fix bugs
* plan a scalable system
* use AI responsibly
* test your work thoroughly

---

## 🧩 About Us

Backbone is an accounting technology firm.
One of our products, Luca, generates financial statements and improves accounting efficiency for accounting firms.

Luca is built as a **multi-tenant system**.
Each accounting firm (*partner*) manages many companies (*entities*).
Accountants use Luca to save time and reduce manual work.

---

## 💡 What We Look For In Developers

### 1. Ownership

Ownership means:

* You take responsibility for the solution
* You finish work without waiting to be told every step
* You think ahead about impact on users, design, data, and scale
* You care about clean structure and clear decisions

### 2. Scalability and flexibility

Luca will grow fast in:

* Features
* Users
* Data volumes

We value:

* Security
* Clean API design
* Smart database scoping
* Tests that actually run
* No over-engineering

---

## 🤝 AI and Efficiency

We love tools that make the world more efficient, including AI. We expect you to use AI in this test.

You may use any:

* Libraries
* Open-source tools
* UI kits
* Templates
* AI coding assistants (Claude, ChatGPT, GitHub Copilot, etc.)

As long as you respect copyright and terms of use.

---

## 📂 Test Repository: **fakeLuca**

### Current features inside this repo

* User sign up and sign in with JWT authentication
* Partner creation flow (users create their partner after first sign in)
* Entity creation and listing (scoped to user's partner)
* Multi-tenant architecture with partner-based data isolation

### Architecture

* **Backend**: FastAPI + SQLAlchemy + SQLite
* **Frontend**: Next.js 14 (App Router) + React + TailwindCSS
* **Authentication**: JWT tokens stored in localStorage

### Data Model

* **Users** belong to one **Partner** (via `partner_id`)
* **Partners** represent accounting firms
* **Entities** represent client companies, owned by a **Partner**

Each user can only see entities that belong to their partner.

---

## ⏱ Expected Timeline

We expect you to complete debugging and main feature within **2 hours**.
We won't time you. But we trust you will be honest about effort and process in your submission report.

---

## 🐞 Task 1 — Debugging & Enhancement

There are an unknown number of bugs in this repo and many areas of improvement. Fix those bugs and improve where you think appropriate.

**What to look for**:
* Security vulnerabilities (authorization, authentication, data leakage)
* Logic errors in business rules
* Missing error handling
* Frontend stability issues
* Database constraint violations
* Architectural issues

**Document your findings** in a file called `BUGS_FOUND.md`:
* For each bug: location, description, impact, and your fix
* Include severity rating (Low/Medium/High/Critical)

If you have improvement ideas that exceed the allocated time, include short notes—tell us what you would improve if you had more time.

---

## 🚀 Task 2 — Feature Build

Create a new feature for **feature suggestions and voting**.

### Requirements for the feature

* Any authenticated user can create a feature suggestion
* All users can see all suggestions (cross-partner visibility)
* Show no full names, only short anonymous labels
* Suggestions can be voted up or down (one vote per user per suggestion)
* Vote counts should be calculated correctly and displayed
* Suggestion titles must be unique across all active (non-deleted) suggestions
* Users should be able to delete their own suggestions
* Build must work end-to-end (frontend → API → database)
* Write at least 2 tests for the feature

### Technical Considerations

* How will you ensure users can't vote multiple times?
* How will you handle vote count updates?
* How will you anonymize the creator while maintaining data integrity?
* Consider soft-delete vs hard-delete for suggestions

### Example User Flow

1. User logs in and creates suggestion: *"Add export to CSV for entity list"*
2. Other users see the suggestion listed as "by lu**"
3. Users can click "Vote Up" or "Vote Down"
4. Vote count updates in real-time
5. Users can delete their own suggestions

---

## 📤 Submission Format

### Repository Setup

* Create your **own private GitHub repository**
* Clone our test code maintaining the folder structure:
  * `frontend/`
  * `backend/`
* Push all work into **one repo only**
* Add `BUGS_FOUND.md` and `SUBMISSION.md` to the root

### Required Files

1. **BUGS_FOUND.md** - Document all bugs found and fixed
2. **SUBMISSION.md** - AI usage report and time breakdown (see below)
3. **All code changes** - With clear commit messages

### Commit Expectations

Commit as you usually would in real projects.
Keep the initial clone or import as the first commit. Don’t mix changes into it.
For any work produced mainly by AI, add [AI] at the end of the commit message.

### Sharing Your Repository

Once complete, invite us to your private repository:
* GitHub username: `xianhuing`
* Email us when ready for review

---

## 🧠 Submission Report

File name: `SUBMISSION.md`

You must include:

### 1. AI Tools Used
* Which AI model(s) or tool(s) did you use? (e.g., Claude, ChatGPT, GitHub Copilot)
* Why did you choose these specific tools?

### 2. How You Used AI
* What prompts or instructions did you give the AI? You can share your AGENTS.md
* What guardrails or rules did you set?
* How did you verify AI-generated code?

### 3. AI Quality Assessment
* Rate the AI's overall quality (1-5 stars)
* What did the AI do well?
* What did you have to fix or improve?

### 4. Time Breakdown
Show us the time breakdown by key steps, which can be different from the following sample:
* Initial code review and setup: ___ minutes
* Finding and fixing bugs: ___ minutes
* Planning feature architecture: ___ minutes
* Implementing new feature: ___ minutes
* Writing tests: ___ minutes
* Documentation: ___ minutes
* **Total time**: ___ hours

### 5. What You Would Improve
If you had 2 more hours, what would you add or improve?

---

## 🏗️ Setup Instructions

**Quick Start**:
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python main.py

# Frontend
cd frontend
npm install
npm run dev
```

---

## Prerequisites
- Python 3.8+
- Node.js 18+
- npm or yarn

---

# Questions?
If you have any questions or need clarification, please reach out to xianhui@backbone.sg.