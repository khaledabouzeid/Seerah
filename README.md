# Seerah: An Interactive Journey

#### Video Demo: https://youtu.be/U81Z2Yob1DU?si=4-lTlk7UEeeBH0NC

#### Description:

## 📖 Project Vision & Philosophy
**Seerah: An Interactive Journey** is a dynamic web application designed as a final project for Harvard's CS50x. The project is born out of a desire to modernize the reading experience of historical and religious biographies, specifically the life of Prophet Muhammad (PBUH).

While traditional books offer deep knowledge, they often lack the interactive engagement required by today’s digital learners. This project transforms a static narrative into an **"active journey."** By utilizing a step-by-step interactive interface, the application ensures that the user is not just a passive reader but an active participant who must engage with the text, visual media, and assessment quizzes to progress through history.

---

## 🛠️ Technical Architecture

### 1. The Data Engine (JSON-Driven Content)
The most significant technical choice in this project is the decoupling of content from the application logic. Instead of hardcoding hundreds of lines of text into HTML templates, I designed a central "Brain" using **`journey.json`**.

* **Hierarchical Structure:** The JSON file is structured into "Parts" (e.g., Birth, Childhood) and each part contains a "Content" list of "Steps".
* **Polymorphic Steps:** Each step in the JSON has a `type` (e.g., `story` or `quiz`). This allows the Flask backend to dynamically decide how to render the page without needing a separate route for every single page.
* **Scalability:** This architecture makes the project highly scalable. A researcher or a writer can expand the journey or even create an entirely different "book" just by editing the JSON file, without touching a single line of Python code.

### 2. State Management & Navigation Logic
The core of the user experience lies in the **`/navigate/<direction>`** route. Managing navigation in an application that mixes stories and quizzes is complex.

* **Index Management:** The application tracks two primary pointers: `part_index` and `step_index`. The navigation logic ensures that when a user reaches the end of the `content` list in a specific part, the `part_index` increments and the `step_index` resets to zero.
* **Bidirectional Flow:** Unlike simple slideshows, the "Back" logic is intelligent. If a user goes back from the start of a chapter, the app automatically calculates the last index of the previous chapter to provide a seamless backward transition.
* **Boundary Protection:** The code includes safety checks to prevent `IndexError` by validating if a part or step exists before attempting to access its content.

### 3. Database Design & Persistence
To provide a true "Journey" experience, progress must be saved permanently. I implemented a **Relational Database Schema** using SQLite3.

* **`users` Table:** Stores unique user credentials. Passwords are never stored in plain text; instead, I used `generate_password_hash` and `check_password_hash` from the `werkzeug` library to ensure security.
* **`user_progress` Table:** This table acts as a persistent save-state. Every time a user clicks "Next," an atomic SQL query synchronizes the session indices with the database:
    ```sql
    UPDATE user_progress SET part_id = ?, step_index = ? WHERE user_id = ?
    ```
* **Synchronization:** Upon logging in, the app fetches the user's progress and populates the session, allowing them to resume their journey exactly where they left off.

---

## 🎨 UI/UX Design Decisions

### Server-Side Rendering (SSR) with Jinja2
I consciously chose **Jinja2** for rendering. In an era of heavy JavaScript frameworks, SSR offers a significant advantage:
* **Efficiency:** By processing logic on the server, the client-side remains lightweight. This ensures the experience is lightning-fast even on older hardware (like Pentium 4 systems).
* **Dynamic Templates:** Using Jinja2's conditional logic, a single template (`thejourney.html`) can morph into a story reader, a media player, or a quiz interface based on the data "type".

### The "Informative Margin" Concept
Inspired by classical manuscripts (Hashiya), I included a **Margin Section**. This allows for additional context or scholarly notes to be displayed alongside the main text, providing depth for advanced readers without cluttering the main narrative for beginners.

---

## 🚀 Challenges & Implementation
One of the main challenges was the **Quiz-Navigation Integrity**. I had to ensure that users couldn't skip a quiz without interacting with it. I solved this by implementing conditional button rendering in the HTML: if the current step is a quiz, the "Next" button is replaced by a "Submit" button that triggers a POST request to validate the answer before allowing the user to move forward.

---

## 📂 File Structure
* **`app.py`**: The main controller containing the Flask application logic and 10+ routes.
* **`journey.json`**: The structured database of the journey's content.
* **`data/users.db`**: The SQLite database storing hashed user profiles and progress.
* **`templates/`**: A collection of HTML files using Jinja2 inheritance for a modular UI.
* **`static/`**: Contains custom CSS for the "Interactive Book" feel and the project's media assets.
* **`helpers.py`**: Functional utilities for login decorators and error handling.

---

## How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Run the Flask app: `flask run`
3. Open `http://127.0.0.1:5000` in your browser.

## Conclusion
This project is more than just a website; it is a framework for interactive storytelling. It demonstrates the power of combining Python/Flask logic with structured data to create engaging educational experiences.

**This was CS50.**
