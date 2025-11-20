const BASE_URL = "http://localhost:5000";

// ====================== AUTH HELPERS ======================

function saveToken(token) {
    localStorage.setItem("token", token);
}

function getToken() {
    return localStorage.getItem("token");
}

function logout() {
    localStorage.removeItem("token");
    window.location.href = "index.html";
}

// ====================== INIT ======================

document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("loginForm")) {
        document.getElementById("loginForm").addEventListener("submit", login);
    }

    if (document.getElementById("signupForm")) {
        document.getElementById("signupForm").addEventListener("submit", signup);
    }

    if (document.querySelector(".chat-section")) {
        loadPDFs();
    }
});

// ====================== LOGIN ======================

async function login(e) {
    e.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    const res = await fetch(`${BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    const data = await res.json();

    if (data.token) {
        saveToken(data.token);
        window.location.href = "home.html";
    } else {
        document.getElementById("loginError").innerText = data.message;
    }
}

// ====================== SIGNUP ======================

async function signup(e) {
    e.preventDefault();

    const email = document.getElementById("signupEmail").value;
    const password = document.getElementById("signupPassword").value;

    const res = await fetch(`${BASE_URL}/auth/signup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })   // FIXED
    });

    const data = await res.json();

    if (data.message === "Signup successful") {
        alert("Signup successful! Please login.");
        window.location.href = "index.html";
    } else {
        document.getElementById("signupError").innerText = data.message;
    }
}

// ====================== LOAD PDF LIST ======================

async function loadPDFs() {
    const res = await fetch(`${BASE_URL}/pdf/list`, {
        headers: { "Authorization": `Bearer ${getToken()}` }
    });

    const data = await res.json();

    const list = document.getElementById("pdfList");
    const select = document.getElementById("docSelector");

    list.innerHTML = "";
    select.innerHTML = "";

    // FIXED: data.pdfs
    data.pdfs.forEach(doc => {
        list.innerHTML += `<li>${doc.filename}</li>`;
        select.innerHTML += `<option value="${doc.id}">${doc.filename}</option>`;
    });
}

// ====================== UPLOAD PDF ======================

async function uploadPDF() {
    const file = document.getElementById("pdfUpload").files[0];
    if (!file) return alert("Select a file!");

    const formData = new FormData();
    formData.append("file", file);  // FIXED: backend expects 'file'

    const res = await fetch(`${BASE_URL}/pdf/upload`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${getToken()}` },
        body: formData
    });

    const data = await res.json();
    document.getElementById("uploadStatus").innerText = data.message;

    loadPDFs();
}

// ====================== CHAT ======================

function addMessage(text, sender) {
    const chatWindow = document.getElementById("chatWindow");

    const div = document.createElement("div");
    div.classList.add("message");
    div.classList.add(sender === "user" ? "user-msg" : "bot-msg");
    div.innerText = text;

    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function askQuestion() {
    const q = document.getElementById("question").value;

    if (!q) return;

    addMessage(q, "user");
    document.getElementById("question").value = "";

    const res = await fetch(`${BASE_URL}/chat/ask`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${getToken()}`
        },
        // FIXED: backend expects {query}, not {question, documentId}
        body: JSON.stringify({ query: q })
    });

    const data = await res.json();
    addMessage(data.answer, "bot");
}
