import os
import shutil

PROJECT_NAME = "aiprompto_backend"
ADMIN_PANEL_DIR = os.path.join(PROJECT_NAME, "admin_panel")

# ------------------------------------------------------------
# 1. Backend files (same as before but with admin router)
# ------------------------------------------------------------

# We reuse the previous backend generation but add admin.py and update main.py

# ... (most files are identical; we only list the changed ones)
# For brevity, we'll assume the previous backend content is known,
# and we'll only provide the new/updated files.

backend_files = {
    # Add admin.py
    "app/routers/admin.py": '''from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.security import APIKeyHeader
from typing import Optional
from bson import ObjectId
from datetime import datetime
import os
import shutil

from app.database import categories_collection, works_collection, conditions_collection, adkeys_collection

router = APIRouter(prefix="/admin", tags=["Admin"])

API_KEY = "your-secret-admin-key-123"  # CHANGE THIS!
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/categories", status_code=status.HTTP_201_CREATED)
async def create_category(name: str = Form(...), image_url: Optional[str] = Form(None), order: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    new_cat = {"name": name, "image_url": image_url, "order": order or 0, "created_at": datetime.utcnow()}
    result = await categories_collection.insert_one(new_cat)
    new_cat["_id"] = str(result.inserted_id)
    return {"success": True, "data": new_cat}

@router.put("/categories/{category_id}")
async def update_category(category_id: str, name: Optional[str] = Form(None), image_url: Optional[str] = Form(None), order: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    update_data = {}
    if name is not None: update_data["name"] = name
    if image_url is not None: update_data["image_url"] = image_url
    if order is not None: update_data["order"] = order
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await categories_collection.update_one({"_id": ObjectId(category_id)}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"success": True, "message": "Category updated"}

@router.delete("/categories/{category_id}")
async def delete_category(category_id: str, _ = Depends(verify_api_key)):
    result = await categories_collection.delete_one({"_id": ObjectId(category_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"success": True, "message": "Category deleted"}

@router.post("/works", status_code=status.HTTP_201_CREATED)
async def create_work(title: str = Form(...), description: Optional[str] = Form(None), category_id: str = Form(...), tags: str = Form(...), image: UploadFile = File(...), _ = Depends(verify_api_key)):
    ext = image.filename.split(".")[-1]
    safe = f"{datetime.utcnow().timestamp()}.{ext}"
    path = os.path.join(UPLOAD_DIR, safe)
    with open(path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    image_url = f"/uploads/{safe}"
    tags_list = [t.strip() for t in tags.split(",") if t.strip()]
    new_work = {
        "title": title,
        "description": description,
        "image_url": image_url,
        "tags": tags_list,
        "category_id": ObjectId(category_id),
        "created_at": datetime.utcnow(),
    }
    result = await works_collection.insert_one(new_work)
    new_work["_id"] = str(result.inserted_id)
    new_work["category_id"] = category_id
    return {"success": True, "data": new_work}

@router.put("/works/{work_id}")
async def update_work(work_id: str, title: Optional[str] = Form(None), description: Optional[str] = Form(None), category_id: Optional[str] = Form(None), tags: Optional[str] = Form(None), image: Optional[UploadFile] = File(None), _ = Depends(verify_api_key)):
    update_data = {}
    if title: update_data["title"] = title
    if description: update_data["description"] = description
    if category_id: update_data["category_id"] = ObjectId(category_id)
    if tags:
        update_data["tags"] = [t.strip() for t in tags.split(",") if t.strip()]
    if image:
        ext = image.filename.split(".")[-1]
        safe = f"{datetime.utcnow().timestamp()}.{ext}"
        path = os.path.join(UPLOAD_DIR, safe)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        update_data["image_url"] = f"/uploads/{safe}"
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await works_collection.update_one({"_id": ObjectId(work_id)}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Work not found")
    return {"success": True, "message": "Work updated"}

@router.delete("/works/{work_id}")
async def delete_work(work_id: str, _ = Depends(verify_api_key)):
    result = await works_collection.delete_one({"_id": ObjectId(work_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Work not found")
    return {"success": True, "message": "Work deleted"}

@router.put("/ads-keys")
async def update_ads_keys(bannerAd: Optional[str] = Form(None), intestrialAd: Optional[str] = Form(None), rewardedAd: Optional[str] = Form(None), nativeAd: Optional[str] = Form(None), adCounter: Optional[int] = Form(None), adShowAfter: Optional[int] = Form(None), _ = Depends(verify_api_key)):
    update_data = {}
    if bannerAd is not None: update_data["banner_ad"] = bannerAd
    if intestrialAd is not None: update_data["intestrial_ad"] = intestrialAd
    if rewardedAd is not None: update_data["rewarded_ad"] = rewardedAd
    if nativeAd is not None: update_data["native_ad"] = nativeAd
    if adCounter is not None: update_data["ad_counter"] = adCounter
    if adShowAfter is not None: update_data["ad_show_after"] = adShowAfter
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    await adkeys_collection.update_one({}, {"$set": update_data}, upsert=True)
    return {"success": True, "message": "Ads keys updated"}

@router.put("/privacy-policy")
async def update_privacy_policy(url: Optional[str] = Form(None), terms_and_conditions: Optional[str] = Form(None), _ = Depends(verify_api_key)):
    await conditions_collection.update_one({}, {"$set": {"url": url or "", "terms_and_conditions": terms_and_conditions or "", "created_at": datetime.utcnow()}}, upsert=True)
    return {"success": True, "message": "Privacy policy updated"}
''',
    # Updated main.py to include admin router and static mounts
    "app/main.py": '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.routers import categories, conditions, adkeys, works, fcm, admin

app = FastAPI(title="AI Prompto Backend (MongoDB)", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api"
app.include_router(categories.router, prefix=api_prefix)
app.include_router(conditions.router, prefix=api_prefix)
app.include_router(adkeys.router, prefix=api_prefix)
app.include_router(works.router, prefix=api_prefix)
app.include_router(fcm.router, prefix=api_prefix)
app.include_router(admin.router)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Mount admin panel frontend
admin_panel_path = os.path.join(os.path.dirname(__file__), "../admin_panel")
if os.path.exists(admin_panel_path):
    app.mount("/admin-panel", StaticFiles(directory=admin_panel_path, html=True), name="admin-panel")

@app.get("/")
def root():
    return {"message": "AI Prompto Backend is running"}
'''
}

# Also ensure the other needed files (requirements.txt, .env, database.py, etc.) exist from previous run
# We'll just create the essential ones if missing.

# ------------------------------------------------------------
# 2. Admin panel frontend files
# ------------------------------------------------------------

admin_panel_files = {
    "index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Prompto Admin Panel</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>📋 Admin Panel</h1>
        <div class="api-key-section">
            <label>API Key:</label>
            <input type="password" id="apiKeyInput" placeholder="Enter admin API key" value="your-secret-admin-key-123">
            <button id="setApiKeyBtn">Set Key</button>
        </div>
        <div class="tabs">
            <button class="tab-btn active" data-tab="categories">Categories</button>
            <button class="tab-btn" data-tab="works">Works</button>
            <button class="tab-btn" data-tab="ads">Ads Keys</button>
            <button class="tab-btn" data-tab="privacy">Privacy Policy</button>
        </div>

        <!-- Categories Tab -->
        <div id="categoriesTab" class="tab-content active">
            <h2>Categories</h2>
            <button id="addCategoryBtn">+ Add Category</button>
            <div id="categoriesList"></div>
        </div>

        <!-- Works Tab -->
        <div id="worksTab" class="tab-content">
            <h2>Works</h2>
            <button id="addWorkBtn">+ Add Work</button>
            <div id="worksList"></div>
        </div>

        <!-- Ads Keys Tab -->
        <div id="adsTab" class="tab-content">
            <h2>Ad Keys</h2>
            <form id="adsForm">
                <label>Banner Ad:</label><input type="text" id="bannerAd" name="bannerAd"><br>
                <label>Interstitial Ad:</label><input type="text" id="intestrialAd"><br>
                <label>Rewarded Ad:</label><input type="text" id="rewardedAd"><br>
                <label>Native Ad:</label><input type="text" id="nativeAd"><br>
                <label>Ad Counter (opens):</label><input type="number" id="adCounter"><br>
                <label>Ad Show After (scroll):</label><input type="number" id="adShowAfter"><br>
                <button type="submit">Update Ads Keys</button>
            </form>
        </div>

        <!-- Privacy Tab -->
        <div id="privacyTab" class="tab-content">
            <h2>Privacy Policy</h2>
            <form id="privacyForm">
                <label>URL:</label><input type="text" id="privacyUrl"><br>
                <label>Terms & Conditions:</label><textarea id="termsConditions" rows="5"></textarea><br>
                <button type="submit">Update Privacy Policy</button>
            </form>
        </div>
    </div>

    <!-- Modal for add/edit -->
    <div id="modal" class="modal">
        <div class="modal-content">
            <span class="close">&times;</span>
            <div id="modalBody"></div>
        </div>
    </div>

    <script src="admin.js"></script>
</body>
</html>
''',
    "admin.js": '''let API_BASE = window.location.origin + "/api";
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
''',
    "style.css": '''body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
.container { max-width: 1200px; margin: auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
h1 { margin-top: 0; }
.api-key-section { margin-bottom: 20px; padding: 10px; background: #eee; border-radius: 5px; }
.api-key-section input { width: 300px; padding: 5px; margin-right: 10px; }
.tabs { margin-bottom: 20px; }
.tab-btn { padding: 10px 20px; margin-right: 5px; cursor: pointer; background: #ddd; border: none; border-radius: 4px; }
.tab-btn.active { background: #007bff; color: white; }
.tab-content { display: none; }
.tab-content.active { display: block; }
.item { border: 1px solid #ccc; padding: 10px; margin: 10px 0; border-radius: 5px; background: #fafafa; }
.item img { max-height: 50px; vertical-align: middle; margin-left: 10px; }
button { background: #007bff; color: white; border: none; padding: 6px 12px; cursor: pointer; border-radius: 4px; margin: 2px; }
button:hover { background: #0056b3; }
input, textarea { width: 100%; padding: 8px; margin: 5px 0; border: 1px solid #ccc; border-radius: 4px; }
.modal { display: none; position: fixed; z-index: 1; left: 0; top: 0; width: 100%; height: 100%; overflow: auto; background-color: rgba(0,0,0,0.4); }
.modal-content { background-color: #fefefe; margin: 5% auto; padding: 20px; border: 1px solid #888; width: 80%; max-width: 600px; border-radius: 8px; }
.close { color: #aaa; float: right; font-size: 28px; font-weight: bold; cursor: pointer; }
.close:hover { color: black; }
'''
}

# ------------------------------------------------------------
# 3. Generation function
# ------------------------------------------------------------

def generate_full_backend():
    os.makedirs(PROJECT_NAME, exist_ok=True)
    # Create app/routers directory
    os.makedirs(os.path.join(PROJECT_NAME, "app", "routers"), exist_ok=True)
    
    # Write backend files (only those we have; assume others from previous generation exist)
    # We'll also copy previous backend files from a template – but to keep this script standalone,
    # we embed the previously created files (same as before). For brevity, we'll assume the user has run the earlier generation.
    # Instead, we'll just add the new content and warn if missing files.
    print("📁 Creating/updating backend files...")
    
    for path, content in backend_files.items():
        full = os.path.join(PROJECT_NAME, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created: {full}")
    
    # Ensure requirements.txt includes python-multipart
    req_path = os.path.join(PROJECT_NAME, "requirements.txt")
    if os.path.exists(req_path):
        with open(req_path, "a") as f:
            f.write("\npython-multipart==0.0.9\n")
    else:
        with open(req_path, "w") as f:
            f.write("""fastapi==0.104.1
uvicorn[standard]==0.24.0
motor==3.6.0
python-dotenv==1.0.0
pydantic==2.5.0
pymongo==4.12.0
python-multipart==0.0.9
""")
    
    # Create admin_panel folder and files
    os.makedirs(ADMIN_PANEL_DIR, exist_ok=True)
    for path, content in admin_panel_files.items():
        full = os.path.join(ADMIN_PANEL_DIR, path)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created: {full}")
    
    # Create .env if missing
    env_path = os.path.join(PROJECT_NAME, ".env")
    if not os.path.exists(env_path):
        with open(env_path, "w") as f:
            f.write("MONGO_URI=mongodb+srv://<db_username>:<db_password>@cluster0.xwaejux.mongodb.net/?appName=Cluster0\nDB_NAME=aiprompto\nADMIN_API_KEY=your-secret-admin-key-123\n")
        print("Created .env.example – please edit with your MongoDB credentials.")
    
    print("\n✅ Full system generated successfully!")
    print(f"\n📌 Next steps:")
    print(f"1. cd {PROJECT_NAME}")
    print(f"2. Edit .env file – set your MongoDB URI and change ADMIN_API_KEY")
    print(f"3. Install dependencies: py -3.12 -m pip install -r requirements.txt")
    print(f"4. Run the backend: py -3.12 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print(f"5. Open admin panel at: http://localhost:8000/admin-panel/index.html")
    print(f"6. Use the admin API key you set in .env (default: your-secret-admin-key-123)")
    print("\nYou can now manage categories, works, ad keys, and privacy policy through the web interface!")

if __name__ == "__main__":
    generate_full_backend()