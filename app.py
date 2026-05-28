import os
import re
import streamlit as st
import json
import random
from collections import Counter

st.set_page_config(page_title="CorePrep AI", layout="wide")

# Safe JSON Loader with fallback warnings
def load_subject_pool(subject_file):
    app_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(app_dir, "questions", subject_file)
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
            if isinstance(data, list) and len(data) > 0:
                return data
            return []
    except Exception as e:
        st.sidebar.error(f"Error reading {subject_file}: {str(e)}")
        return []

# ---------------- INITIALIZE STATES ---------------- #
if "master_pool" not in st.session_state:
    st.session_state.master_pool = []
if "current_active_question" not in st.session_state:
    st.session_state.current_active_question = None
if "selected_subject_title" not in st.session_state:
    st.session_state.selected_subject_title = None
if "selected_file_source" not in st.session_state:
    st.session_state.selected_file_source = None
if "state_sync_key" not in st.session_state:
    st.session_state.state_sync_key = random.randint(10000, 99999)
if "last_evaluation" not in st.session_state:
    st.session_state.last_evaluation = None
if "answer_text" not in st.session_state:
    st.session_state.answer_text = ""
if "answer_question_id" not in st.session_state:
    st.session_state.answer_question_id = None

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "for", "of", "to", "in", "on", "is", "are", "was", "were",
    "be", "been", "being", "with", "this", "that", "these", "those", "it", "its", "as", "by", "from",
    "at", "we", "you", "your", "their", "them", "they", "have", "has", "had", "do", "does", "did",
    "not", "no", "yes", "than", "then", "into", "about", "how", "what", "when", "where", "why", "which",
    "while", "also", "can", "could", "should", "would", "may", "might", "must", "any", "each", "both",
    "some", "other", "more", "most", "very", "just", "our", "their", "there", "here", "through", "during"
}

TECHNICAL_HINTS = {
    "process", "thread", "memory", "deadlock", "semaphore", "mutex", "scheduler", "page", "virtual",
    "kernel", "cache", "database", "sql", "join", "index", "normalization", "inheritance", "polymorphism",
    "class", "object", "encapsulation", "abstraction", "routing", "protocol", "network", "dns", "tcp",
    "udp", "http", "https", "authentication", "encryption", "transaction", "concurrency", "deadlocks",
    "fragmentation", "interrupt", "dma", "inode", "filesystem", "query", "schema", "table", "record"
}

SAMPLE_TEMPLATES = {
    "process": "A process is an independent execution unit with its own memory space, resources, and execution context. It can run separately and has its own process control block.",
    "thread": "A thread is the smallest unit of execution within a process. Threads share the same memory space and resources of the parent process, which makes communication faster but requires synchronization.",
    "deadlock": "A deadlock happens when two or more processes are waiting for resources that are held by each other. This creates a circular wait where none can proceed.",
    "virtual memory": "Virtual memory uses disk space as an extension of RAM, allowing the system to run programs larger than physical memory by paging data in and out.",
    "semaphore": "A semaphore is a synchronization primitive that maintains a count and controls access to shared resources so competing threads or processes coordinate safely.",
    "mutex": "A mutex is a locking mechanism that allows only one thread to enter a critical section at a time, preventing simultaneous access.",
    "page fault": "A page fault occurs when the CPU accesses a page not currently in memory, and the operating system fetches that page from disk into RAM.",
    "normalization": "Normalization organizes database tables to reduce redundancy and avoid update, insertion, and deletion anomalies.",
    "inheritance": "Inheritance allows a derived class to reuse fields and methods from a base class, reducing code duplication and promoting reuse.",
    "polymorphism": "Polymorphism allows the same operation or method to behave differently based on the actual object type at runtime or compile time.",
    "routing": "Routing is the process of choosing the best path for packets through a network so data can reach its destination efficiently.",
    "dns": "DNS converts human-readable domain names into IP addresses so browsers and applications can communicate over the network.",
    "tcp": "TCP is a connection-oriented transport protocol that provides reliable, ordered delivery of data with error checking and retransmission.",
    "database": "A database is an organized collection of structured data that can be stored, queried, and managed efficiently.",
    "sql": "SQL is a declarative language used to define, query, update, and manage data stored in relational databases.",
}


def tokenize(text):
    return re.findall(r"[A-Za-z0-9']+", text.lower())


def clean_question_prompt(question):
    cleaned = re.sub(r"^(what is|explain|describe|differentiate between|compare|define)\b\s*", "", question, flags=re.I).strip()
    cleaned = re.sub(r"\?+$", "", cleaned).strip()
    return cleaned


def generate_sample_answer(question):
    q = question.lower()

    if "difference between" in q and "process" in q and "thread" in q:
        return (
            "A strong sample answer would be: A process is an independent execution unit with its own memory space, resources, and execution context. "
            "A thread is a lighter execution unit inside a process that shares the process memory and resources with other threads. "
            "Because threads share memory, they are faster to create and switch, but they need synchronization to avoid race conditions."
        )

    for key, template in SAMPLE_TEMPLATES.items():
        if key in q:
            return f"A strong sample answer would be: {template}"

    cleaned_question = clean_question_prompt(question)
    if cleaned_question:
        cleaned_question = cleaned_question.rstrip(".")
        cleaned_question = cleaned_question[0].upper() + cleaned_question[1:]
        return (
            f"A strong sample answer would be: {cleaned_question}. "
            "In the answer, define the main idea clearly, explain the mechanism or workflow, and include a practical example or real-world impact."
        )

    question_words = [word for word in tokenize(question) if word not in STOPWORDS and len(word) > 2 and word.lower() not in {"explain", "describe", "define", "what", "why", "how", "which", "when", "where"}]
    core_term = question_words[0] if question_words else "the topic"
    return (
        f"A strong sample answer would be: {core_term.capitalize()} is an important technical concept. "
        "It should be defined clearly, explained in practical terms, and linked to how it works in real systems or applications."
    )


def evaluate_answer(question, answer):
    question_tokens = [word for word in tokenize(question) if word not in STOPWORDS and len(word) > 2]
    question_tokens = [word for word in question_tokens if word not in {"difference", "between"}]
    answer_tokens = [word for word in tokenize(answer) if word not in STOPWORDS and len(word) > 2]

    question_counts = Counter(question_tokens)
    answer_counts = Counter(answer_tokens)

    overlap = sum(min(answer_counts[word], question_counts[word]) for word in question_counts)
    coverage_ratio = overlap / max(len(question_tokens), 1)

    detail_ratio = min(len(answer_tokens) / 80, 1.0)
    technical_hits = sum(1 for word in answer_counts if word in TECHNICAL_HINTS)
    technical_ratio = min(technical_hits / 6, 1.0)

    sentence_count = max(1, len([segment for segment in re.split(r"[.!?]+", answer.strip()) if segment.strip()]))
    connectors = sum(1 for phrase in ["because", "therefore", "for example", "such as", "this means", "helps"] if phrase in answer.lower())
    structure_ratio = min((min(sentence_count, 4) / 4) * 0.6 + min(connectors, 2) * 0.2 + (0.2 if len(answer_tokens) >= 25 else 0), 1.0)

    overall_score = round((coverage_ratio * 0.6 + detail_ratio * 0.2 + technical_ratio * 0.15 + structure_ratio * 0.05) * 10, 1)
    overall_score = max(0.0, min(overall_score, 10.0))

    matched_keywords = [word for word in question_counts if answer_counts[word] > 0][:10]
    missing_keywords = [word for word in question_counts if answer_counts[word] == 0][:10]
    question_technical_terms = [word for word in question_counts if word in TECHNICAL_HINTS][:10]
    missing_technical_terms = [word for word in question_technical_terms if answer_counts[word] == 0][:5]

    strengths = []
    for term in matched_keywords:
        strengths.append(f"Uses the key concept '{term}' correctly.")

    improvements = []
    if coverage_ratio < 0.35:
        improvements.append("Add the core concepts from the question instead of giving a generic answer.")
    if detail_ratio < 0.45 and coverage_ratio < 0.5 and len(answer_tokens) < 40:
        improvements.append("Expand the explanation with one or two technical details or examples.")
    if missing_technical_terms:
        improvements.append(f"Include key technical terms from the question, such as {', '.join(missing_technical_terms)}.")
    if sentence_count < 2 and len(answer_tokens) < 8:
        improvements.append("Structure the response into clearer sentences or step-by-step explanation.")

    wrong_points = []
    if coverage_ratio < 0.25:
        wrong_points.append("The answer misses the main idea of the question.")
    if len(answer_tokens) < 12 and technical_hits == 0:
        wrong_points.append("The answer is too brief and needs more explanation.")
    if not strengths:
        wrong_points.append("The response does not clearly cover the expected concept terms.")

    if not improvements:
        improvements.append("Your answer is solid—keep it concise, accurate, and add one real-world example if needed.")

    band = "Excellent" if overall_score >= 8 else "Good" if overall_score >= 6 else "Need Improvement"

    return {
        "score": overall_score,
        "band": band,
        "summary": f"{band}: {overall_score}/10. The answer shows {round(coverage_ratio * 100)}% concept overlap with the question.",
        "strengths": strengths or ["The response contains some relevant explanation."],
        "improvements": improvements,
        "wrong_points": wrong_points or ["No major technical gaps detected in this response."],
        "missing_keywords": missing_keywords,
    }


def initialize_new_subject(subject_name, filename):
    pool = load_subject_pool(filename)
    if pool:
        st.session_state.master_pool = list(pool)
        st.session_state.selected_subject_title = subject_name
        st.session_state.selected_file_source = filename
        st.session_state.current_active_question = random.choice(st.session_state.master_pool)
        st.session_state.last_evaluation = None
        st.session_state.answer_question_id = st.session_state.current_active_question.get("id")
        st.session_state.state_sync_key = random.randint(10000, 99999)
        st.rerun()
    else:
        st.error(f"Could not load questions from '{filename}'. Check if file exists and is valid JSON.")


def advance_to_next_random_question():
    if st.session_state.master_pool:
        st.session_state.current_active_question = random.choice(st.session_state.master_pool)
        st.session_state.last_evaluation = None
        st.session_state.answer_question_id = st.session_state.current_active_question.get("id")
        st.session_state.state_sync_key = random.randint(10000, 99999)
    else:
        st.warning("No questions left in the active pool! Please select a subject.")

# ---------------- USER INTERFACE ---------------- #
st.title("🎓 CorePrep AI")
st.subheader("AI-Powered Core Subject Interview Preparation Platform")
st.write("Select a technical discipline from the interface below to begin practicing.")
st.divider()

left_lane, right_lane = st.columns(2)

with left_lane:
    st.markdown("### 🖥️ Operating Systems")
    st.write("Processes, Threading, CPU Scheduling, Memory Management, Deadlocks, Synchronization Foundations.")
    if st.button("Practice OS", key="trigger_os_init"):
        initialize_new_subject("Operating Systems", "os.json")

    st.markdown("---")
    
    st.markdown("### 🗄️ DBMS")
    st.write("Relational Algebra, SQL Optimization, Normalization Theory, ACID Properties, Transaction Concurrency.")
    if st.button("Practice DBMS", key="trigger_dbms_init"):
        initialize_new_subject("Database Management Systems", "dbms.json")

with right_lane:
    st.markdown("### 🧬 OOPS")
    st.write("Encapsulation, Inheritance, Runtime/Compile-time Polymorphism, Abstraction, Design Interfaces.")
    if st.button("Practice OOPS", key="trigger_oops_init"):
        initialize_new_subject("Object-Oriented Programming", "oops.json")

    st.markdown("---")
    
    st.markdown("### 🌐 Computer Networks")
    st.write("OSI Layer Architecture, TCP/IP Handshakes, Routing Protocols, DNS operations, Web Security Protocols.")
    # UNLOCKED: Wired up directly to your 100-question cn.json data stream!
    if st.button("Practice CN", key="trigger_cn_init"):
        initialize_new_subject("Computer Networks", "cn.json")

st.divider()

# ---------------- DYNAMIC EVALUATION ZONE ---------------- #
if st.session_state.current_active_question:
    st.markdown(f"## 📝 Active Practice Stream: {st.session_state.selected_subject_title}")
    st.caption(f"Domain Focus Area: {st.session_state.current_active_question.get('topic', 'General Core Analytics')}")
    
    # Render question text smoothly with numbers completely omitted
    st.info(f"{st.session_state.current_active_question['question']}")
    
    runtime_key = f"frame_{st.session_state.state_sync_key}"

    current_question_id = st.session_state.current_active_question.get("id")
    if st.session_state.answer_question_id != current_question_id:
        st.session_state.answer_text = ""
        st.session_state.answer_question_id = current_question_id

    st.text_area(
        "Type your comprehensive technical explanation here:",
        key="answer_text",
        height=160,
        placeholder="Provide your structural response...",
    )
    user_answer = st.session_state.answer_text
    
    action_panel_left, action_panel_right = st.columns(2)
    
    with action_panel_left:
        if st.button("Submit Answer", type="primary", key=f"submit_{runtime_key}"):
            if user_answer.strip() == "":
                st.warning("Validation Warning: Please provide a response before submitting.")
            else:
                st.session_state.last_evaluation = evaluate_answer(
                    st.session_state.current_active_question["question"],
                    user_answer,
                )
                st.success("Technical evaluation registered successfully!")
                st.rerun()
                
    with action_panel_right:
        if st.button("Next Question ➡️", key=f"next_{runtime_key}"):
            advance_to_next_random_question()
            st.rerun()

    if st.session_state.last_evaluation:
        evaluation = st.session_state.last_evaluation
        st.divider()
        st.markdown("### 🧠 Answer Evaluation")

        score_col, feedback_col = st.columns([1, 2])
        with score_col:
            st.metric("Consolidated Score", f"{evaluation['score']}/10")
            st.progress(min(evaluation['score'] / 10, 1.0))
            st.caption(evaluation["band"])

        with feedback_col:
            st.write(evaluation["summary"])

        st.markdown("#### ✅ What worked")
        for item in evaluation["strengths"]:
            st.write(f"- {item}")

        st.markdown("#### ⚠️ What is wrong / missing")
        for item in evaluation["wrong_points"]:
            st.write(f"- {item}")

        st.markdown("#### 💡 What to improve")
        for item in evaluation["improvements"]:
            st.write(f"- {item}")

