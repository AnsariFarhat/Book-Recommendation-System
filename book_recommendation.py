import tkinter as tk
from tkinter import messagebox
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import difflib
import requests
from PIL import Image, ImageTk
from io import BytesIO


books = [
    {"title": "The Hobbit", "desc": "A fantasy novel about Bilbo Baggins' adventure with dwarves to reclaim a lost kingdom."},
    {"title": "Harry Potter and the Sorcerer's Stone", "desc": "A young wizard discovers his magical heritage and attends Hogwarts School."},
    {"title": "The Lord of the Rings", "desc": "A high-fantasy epic about destroying a powerful ring to save Middle Earth."},
    {"title": "The Da Vinci Code", "desc": "A symbologist unravels secrets of a hidden religious conspiracy through historical puzzles."},
    {"title": "Angels and Demons", "desc": "A race against time to stop a secret society from destroying Vatican City with antimatter."},
    {"title": "Inferno", "desc": "A thriller involving Dante’s Inferno, bioterrorism, and a deadly secret in Florence."},
    {"title": "A Brief History of Time", "desc": "Stephen Hawking explores cosmology, time, and black holes for general readers."},
    {"title": "Sapiens", "desc": "A brief history of human evolution and the development of societies."},
    {"title": "Homo Deus", "desc": "Explores the future of humanity in a world dominated by AI and biotechnology."},
    {"title": "21 Lessons for the 21st Century", "desc": "A look into today’s political, technological, and climate challenges."},
    {"title": "Atomic Habits", "desc": "James Clear’s guide to building good habits and breaking bad ones with small changes."},
    {"title": "Deep Work", "desc": "Rules for focused success in a distracted world, by Cal Newport."},
    {"title": "The Alchemist", "desc": "A shepherd boy journeys to Egypt in search of treasure and his destiny."},
    {"title": "Think and Grow Rich", "desc": "Napoleon Hill’s classic on success, mindset, and wealth-building strategies."},
    {"title": "Rich Dad Poor Dad", "desc": "Lessons about money, investing, and financial independence."},
    {"title": "Start With Why", "desc": "Simon Sinek explores how great leaders inspire action by understanding their 'why'."},
    {"title": "Man’s Search for Meaning", "desc": "A Holocaust survivor finds psychological strength in meaning and purpose."},
    {"title": "The Power of Now", "desc": "A spiritual guide to living in the present moment by Eckhart Tolle."},
    {"title": "The Subtle Art of Not Giving a F*ck", "desc": "A counterintuitive approach to living a good life by focusing on what matters."},
    {"title": "12 Rules for Life", "desc": "Jordan Peterson’s rules for bringing order to chaos and responsibility to freedom."},
    {"title": "The Psychology of Money", "desc": "Timeless lessons about wealth, greed, and happiness from Morgan Housel."},
    {"title": "Can’t Hurt Me", "desc": "David Goggins' inspirational story of mental toughness and discipline."},
    {"title": "Educated", "desc": "A memoir by Tara Westover about growing up in a survivalist family and pursuing education."},
    {"title": "Becoming", "desc": "Michelle Obama’s memoir about her life, family, and time as First Lady."},
    {"title": "Steve Jobs", "desc": "Walter Isaacson's biography of Apple co-founder Steve Jobs."},
    {"title": "Elon Musk", "desc": "Biography of the visionary entrepreneur behind SpaceX, Tesla, and more."},
    {"title": "Zero to One", "desc": "Peter Thiel’s insights on building startups and creating unique ideas."},
    {"title": "The Lean Startup", "desc": "How modern startups can innovate faster using feedback loops."},
    {"title": "Hooked", "desc": "How to build habit-forming products using behavioral psychology."},
    {"title": "The Innovator’s Dilemma", "desc": "Why large companies fail at disruptive innovation."}
]

titles = [book["title"] for book in books]
descriptions = [book["desc"] for book in books]

tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(descriptions)
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
title_to_index = {title.lower(): idx for idx, title in enumerate(titles)}

def get_recommendations(title_input, num=5):
    title_input = title_input.lower().strip()
    if title_input not in title_to_index:
        return []
    idx = title_to_index[title_input]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:num+1]
    return [titles[i[0]] for i in sim_scores]

def suggest_similar_titles(input_title):
    matches = difflib.get_close_matches(input_title, [t.lower() for t in titles], n=3, cutoff=0.4)
    return matches

def fetch_book_cover(title):
    try:
        url = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{title}"
        response = requests.get(url)
        data = response.json()
        items = data.get("items")
        if items:
            img_link = items[0]["volumeInfo"]["imageLinks"]["thumbnail"]
            img_response = requests.get(img_link)
            img_data = img_response.content
            img = Image.open(BytesIO(img_data))
            img = img.resize((100, 150))
            return ImageTk.PhotoImage(img)
    except:
        return None


window = tk.Tk()
window.title("📖 Book Recommendation System ")
window.geometry("700x600")
window.resizable(False, False)

tk.Label(window, text="Enter Book Title:", font=("Arial", 14)).pack(pady=10)

entry = tk.Entry(window, font=("Arial", 14), width=50)
entry.pack()

def recommend_books():
    title = entry.get().strip()
    if not title:
        messagebox.showerror("Input Error", "Please enter a book title.")
        return

    results = get_recommendations(title)
    for widget in image_frame.winfo_children():
        widget.destroy()

    if results:
        display_text = "📚 Top Recommendations:\n\n"
        for book in results:
            display_text += f"✔️ {book}\n"
            cover = fetch_book_cover(book)
            if cover:
                img_label = tk.Label(image_frame, image=cover)
                img_label.image = cover
                img_label.pack(side=tk.LEFT, padx=10)
        result_text.set(display_text)
    else:
        suggestions = suggest_similar_titles(title)
        if suggestions:
            result_text.set("❌ Book not found. Did you mean:\n\n" + "\n".join(f"🔹 {s.title()}" for s in suggestions))
        else:
            result_text.set("❌ Book not found and no close matches.\nPlease try again.")

tk.Button(window, text="🔍 Recommend", font=("Arial", 12), command=recommend_books).pack(pady=15)

image_frame = tk.Frame(window)
image_frame.pack(pady=10)

result_text = tk.StringVar()
tk.Label(window, textvariable=result_text, font=("Arial", 12), wraplength=650, justify="left").pack(pady=10)
tk.Label(window, text="(Example: Atomic Habits, Sapiens, Harry Potter...)", font=("Arial", 10), fg="gray").pack()

window.mainloop()
