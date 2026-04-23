let API_BASE = window.location.origin + "/api";
let ADMIN_BASE = window.location.origin + "/admin";
let apiKey = localStorage.getItem("adminApiKey") || "your-secret-admin-key-123";

function setApiKey() {
    const input = document.getElementById("apiKeyInput");
    apiKey = input.value;
    localStorage.setItem("adminApiKey", apiKey);
    alert("API Key saved");
}

document.getElementById("setApiKeyBtn").addEventListener("click", setApiKey);
document.getElementById("apiKeyInput").value = apiKey;

function getHeaders() {
    return { "X-API-Key": apiKey, "Content-Type": "application/json" };
}

async function apiFetch(url, options = {}) {
    options.headers = { ...getHeaders(), ...options.headers };
    const res = await fetch(url, options);
    if (!res.ok) {
        const text = await res.text();
        throw new Error(`Error ${res.status}: ${text}`);
    }
    return res.json();
}

// Tabs
document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        const tab = btn.dataset.tab;
        document.querySelectorAll(".tab-content").forEach(t => t.classList.remove("active"));
        document.getElementById(`${tab}Tab`).classList.add("active");
        if (tab === "categories") loadCategories();
        if (tab === "works") loadWorks();
        if (tab === "ads") loadAdsKeys();
        if (tab === "privacy") loadPrivacy();
    });
});

// Categories
async function loadCategories() {
    const res = await fetch(`${API_BASE}/get-all-categories`);
    const data = await res.json();
    const container = document.getElementById("categoriesList");
    if (data.success && data.data) {
        container.innerHTML = data.data.map(cat => `
            <div class="item">
                <strong>${cat.name}</strong> (order: ${cat.order})<br>
                <img src="${cat.image_url}" width="50"><br>
                ID: ${cat.id}<br>
                <button onclick="editCategory('${cat.id}', '${cat.name}', '${cat.image_url || ''}', ${cat.order})">Edit</button>
                <button onclick="deleteCategory('${cat.id}')">Delete</button>
            </div>
        `).join('');
    } else {
        container.innerHTML = "<p>No categories</p>";
    }
}

async function deleteCategory(id) {
    if (confirm("Delete category?")) {
        await apiFetch(`${ADMIN_BASE}/categories/${id}`, { method: "DELETE" });
        loadCategories();
    }
}

function editCategory(id, name, image_url, order) {
    const modalBody = document.getElementById("modalBody");
    modalBody.innerHTML = `
        <h3>Edit Category</h3>
        <input id="catName" value="${escapeHtml(name)}" placeholder="Name"><br>
        <input id="catImage" value="${escapeHtml(image_url)}" placeholder="Image URL"><br>
        <input id="catOrder" value="${order}" placeholder="Order"><br>
        <button id="saveCatBtn">Save</button>
    `;
    document.getElementById("saveCatBtn").onclick = async () => {
        const formData = new FormData();
        formData.append("name", document.getElementById("catName").value);
        formData.append("image_url", document.getElementById("catImage").value);
        formData.append("order", document.getElementById("catOrder").value);
        await fetch(`${ADMIN_BASE}/categories/${id}`, { method: "PUT", headers: { "X-API-Key": apiKey }, body: formData });
        closeModal();
        loadCategories();
    };
    document.getElementById("modal").style.display = "block";
}

document.getElementById("addCategoryBtn").onclick = () => {
    const modalBody = document.getElementById("modalBody");
    modalBody.innerHTML = `
        <h3>Add Category</h3>
        <input id="catName" placeholder="Name"><br>
        <input id="catImage" placeholder="Image URL"><br>
        <input id="catOrder" placeholder="Order"><br>
        <button id="saveCatBtn">Add</button>
    `;
    document.getElementById("saveCatBtn").onclick = async () => {
        const formData = new FormData();
        formData.append("name", document.getElementById("catName").value);
        formData.append("image_url", document.getElementById("catImage").value);
        formData.append("order", document.getElementById("catOrder").value);
        await fetch(`${ADMIN_BASE}/categories`, { method: "POST", headers: { "X-API-Key": apiKey }, body: formData });
        closeModal();
        loadCategories();
    };
    document.getElementById("modal").style.display = "block";
};

// Works
async function loadWorks() {
    const res = await fetch(`${API_BASE}/get-all-works?page=1&limit=100`);
    const data = await res.json();
    const container = document.getElementById("worksList");
    if (data.success && data.works) {
        container.innerHTML = data.works.map(work => `
            <div class="item">
                <strong>${work.title}</strong><br>
                <img src="${work.image_url}" width="50"><br>
                ID: ${work.id}<br>
                <button onclick="editWork('${work.id}', '${escapeHtml(work.title)}', '${escapeHtml(work.description||'')}', '${work.category_id}', '${work.tags.join(',')}')">Edit</button>
                <button onclick="deleteWork('${work.id}')">Delete</button>
            </div>
        `).join('');
    }
}

async function deleteWork(id) {
    if (confirm("Delete work?")) {
        await apiFetch(`${ADMIN_BASE}/works/${id}`, { method: "DELETE" });
        loadWorks();
    }
}

function editWork(id, title, description, categoryId, tags) {
    const modalBody = document.getElementById("modalBody");
    modalBody.innerHTML = `
        <h3>Edit Work</h3>
        <input id="workTitle" value="${escapeHtml(title)}" placeholder="Title"><br>
        <textarea id="workDesc" placeholder="Description">${escapeHtml(description)}</textarea><br>
        <input id="workCategory" value="${escapeHtml(categoryId)}" placeholder="Category ID"><br>
        <input id="workTags" value="${escapeHtml(tags)}" placeholder="Tags (comma)"><br>
        <input type="file" id="workImage" accept="image/*"><br>
        <button id="saveWorkBtn">Save</button>
    `;
    document.getElementById("saveWorkBtn").onclick = async () => {
        const formData = new FormData();
        formData.append("title", document.getElementById("workTitle").value);
        formData.append("description", document.getElementById("workDesc").value);
        formData.append("category_id", document.getElementById("workCategory").value);
        formData.append("tags", document.getElementById("workTags").value);
        const fileInput = document.getElementById("workImage");
        if (fileInput.files[0]) formData.append("image", fileInput.files[0]);
        await fetch(`${ADMIN_BASE}/works/${id}`, { method: "PUT", headers: { "X-API-Key": apiKey }, body: formData });
        closeModal();
        loadWorks();
    };
    document.getElementById("modal").style.display = "block";
}

document.getElementById("addWorkBtn").onclick = () => {
    const modalBody = document.getElementById("modalBody");
    modalBody.innerHTML = `
        <h3>Add Work</h3>
        <input id="workTitle" placeholder="Title"><br>
        <textarea id="workDesc" placeholder="Description"></textarea><br>
        <input id="workCategory" placeholder="Category ID"><br>
        <input id="workTags" placeholder="Tags (comma)"><br>
        <input type="file" id="workImage" accept="image/*"><br>
        <button id="saveWorkBtn">Add</button>
    `;
    document.getElementById("saveWorkBtn").onclick = async () => {
        const formData = new FormData();
        formData.append("title", document.getElementById("workTitle").value);
        formData.append("description", document.getElementById("workDesc").value);
        formData.append("category_id", document.getElementById("workCategory").value);
        formData.append("tags", document.getElementById("workTags").value);
        const fileInput = document.getElementById("workImage");
        if (fileInput.files[0]) formData.append("image", fileInput.files[0]);
        await fetch(`${ADMIN_BASE}/works`, { method: "POST", headers: { "X-API-Key": apiKey }, body: formData });
        closeModal();
        loadWorks();
    };
    document.getElementById("modal").style.display = "block";
};

// Ads Keys
async function loadAdsKeys() {
    const res = await fetch(`${API_BASE}/get-keys`);
    const data = await res.json();
    if (data.success && data.data) {
        document.getElementById("bannerAd").value = data.data.bannerAd || "";
        document.getElementById("intestrialAd").value = data.data.intestrialAd || "";
        document.getElementById("rewardedAd").value = data.data.rewardedAd || "";
        document.getElementById("nativeAd").value = data.data.nativeAd || "";
        document.getElementById("adCounter").value = data.data.adCounter || "";
        document.getElementById("adShowAfter").value = data.data.adShowAfter || "";
    }
}

document.getElementById("adsForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append("bannerAd", document.getElementById("bannerAd").value);
    formData.append("intestrialAd", document.getElementById("intestrialAd").value);
    formData.append("rewardedAd", document.getElementById("rewardedAd").value);
    formData.append("nativeAd", document.getElementById("nativeAd").value);
    formData.append("adCounter", document.getElementById("adCounter").value);
    formData.append("adShowAfter", document.getElementById("adShowAfter").value);
    await fetch(`${ADMIN_BASE}/ads-keys`, { method: "PUT", headers: { "X-API-Key": apiKey }, body: formData });
    alert("Ads keys updated");
    loadAdsKeys();
});

// Privacy
async function loadPrivacy() {
    const res = await fetch(`${API_BASE}/get-privacy-policy`);
    const data = await res.json();
    if (data.success && data.data) {
        document.getElementById("privacyUrl").value = data.data.url || "";
        document.getElementById("termsConditions").value = data.data.termsAdnConditions || "";
    }
}

document.getElementById("privacyForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append("url", document.getElementById("privacyUrl").value);
    formData.append("terms_and_conditions", document.getElementById("termsConditions").value);
    await fetch(`${ADMIN_BASE}/privacy-policy`, { method: "PUT", headers: { "X-API-Key": apiKey }, body: formData });
    alert("Privacy policy updated");
});

// Modal close
function closeModal() {
    document.getElementById("modal").style.display = "none";
}
document.querySelector(".close").addEventListener("click", closeModal);
window.onclick = function(e) { if (e.target == document.getElementById("modal")) closeModal(); };

function escapeHtml(str) {
    if (!str) return "";
    return str.replace(/[&<>]/g, function(m) {
        if (m === "&") return "&amp;";
        if (m === "<") return "&lt;";
        if (m === ">") return "&gt;";
        return m;
    });
}

// Initial load
loadCategories();
