const API_BASE = "http://127.0.0.1:5000";

let selectedFiles = [];
let schemes = [];

const pageTitles = {
    dashboard: [
        "Dashboard",
        "Discover government benefits made simple."
    ],
    upload: [
        "Upload Documents",
        "Upload your supporting documents."
    ],
    profile: [
        "My Profile",
        "View information extracted from your documents."
    ],
    schemes: [
        "Recommended Schemes",
        "Explore government schemes that may match your profile."
    ],
    about: [
        "About SchemeSimplify",
        "Learn more about our platform."
    ]
};


/* PAGE NAVIGATION */

function showPage(pageName) {

    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
    });

    const page = document.getElementById(pageName);

    if (!page) return;

    page.classList.add("active");

    const selectedLink = document.querySelector(
        `.nav-link[data-page="${pageName}"]`
    );

    if (selectedLink) {
        selectedLink.classList.add("active");
    }

    document.getElementById("page-heading").textContent =
        pageTitles[pageName][0];

    document.getElementById("page-subheading").textContent =
        pageTitles[pageName][1];

    if (pageName === "profile") {
        loadProfile();
    }

    if (pageName === "schemes") {
        loadSchemes();
    }

    window.scrollTo(0, 0);
}


document.querySelectorAll(".nav-link").forEach(link => {

    link.addEventListener("click", event => {

        event.preventDefault();

        showPage(link.dataset.page);

    });

});


/* DOCUMENT UPLOAD */

const fileInput = document.getElementById("file-input");
const dropZone = document.getElementById("drop-zone");
const fileList = document.getElementById("file-list");
const analyzeButton = document.getElementById("analyze-btn");

const allowedExtensions = ["pdf"];


function addFiles(files) {

    Array.from(files).forEach(file => {

        const extension = file.name.split(".").pop().toLowerCase();

        if (!allowedExtensions.includes(extension)) {

            alert(
                "Unsupported file: " + file.name +
                ". Currently, only PDF files are supported."
            );

            return;
        }

        const alreadyExists = selectedFiles.some(
            item =>
                item.name === file.name &&
                item.size === file.size &&
                item.lastModified === file.lastModified
        );

        if (!alreadyExists) {
            selectedFiles.push(file);
        }

    });

    renderFiles();

}


fileInput.addEventListener("change", event => {

    addFiles(event.target.files);

    fileInput.value = "";

});


dropZone.addEventListener("dragover", event => {

    event.preventDefault();

    dropZone.classList.add("dragover");

});


dropZone.addEventListener("dragleave", () => {

    dropZone.classList.remove("dragover");

});


dropZone.addEventListener("drop", event => {

    event.preventDefault();

    dropZone.classList.remove("dragover");

    addFiles(event.dataTransfer.files);

});


function renderFiles() {

    document.getElementById("file-count").textContent =
        `${selectedFiles.length} document(s) selected`;

    if (selectedFiles.length === 0) {

        fileList.innerHTML = `
            <div class="empty-state">
                Your selected documents will appear here.
            </div>
        `;

        analyzeButton.disabled = true;

        return;

    }

    analyzeButton.disabled = false;

    fileList.innerHTML = "";

    selectedFiles.forEach((file, index) => {

        const fileItem = document.createElement("div");

        fileItem.className = "file-item";

        const fileInfo = document.createElement("div");

        fileInfo.className = "file-info";

        const icon = document.createElement("div");

        icon.className = "file-icon";

        icon.textContent = "📕";

        const details = document.createElement("div");

        const name = document.createElement("div");

        name.className = "file-name";

        name.textContent = file.name;

        const size = document.createElement("div");

        size.className = "file-size";

        size.textContent = formatSize(file.size);

        details.append(name, size);

        fileInfo.append(icon, details);

        const removeButton = document.createElement("button");

        removeButton.className = "remove-file";

        removeButton.textContent = "Remove";

        removeButton.addEventListener("click", () => {

            selectedFiles.splice(index, 1);

            renderFiles();

        });

        fileItem.append(fileInfo, removeButton);

        fileList.appendChild(fileItem);

    });

}


function formatSize(bytes) {

    if (bytes < 1024) {
        return bytes + " B";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(2) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MB";

}


/* DOCUMENT ANALYSIS */

analyzeButton.addEventListener("click", async () => {

    if (selectedFiles.length === 0) {
        return;
    }

    analyzeButton.disabled = true;

    const message = document.getElementById("upload-message");

    message.style.color = "#695be5";

    message.textContent =
        "Uploading and analyzing documents. Please wait...";

    const formData = new FormData();

    selectedFiles.forEach(file => {

        formData.append("files", file);

    });

    try {

        const response = await fetch(`${API_BASE}/upload`, {

            method: "POST",

            body: formData

        });

        const result = await response.json();

        if (!response.ok || !result.success) {

            throw new Error(
                result.message || "Document processing failed."
            );

        }

        message.style.color = "#21955a";

        message.textContent =
            result.message || "Documents processed successfully.";

        console.log("Upload result:", result);

        selectedFiles = [];

        renderFiles();

        await loadProfile();

        await loadSchemes();

        showPage("profile");

    } catch (error) {

        message.style.color = "#d9534f";

        message.textContent = error.message;

        console.error("Upload error:", error);

    } finally {

        analyzeButton.disabled = selectedFiles.length === 0;

    }

});


/* PROFILE LOADING */

async function loadProfile() {

    try {

        const response = await fetch(`${API_BASE}/profile`);

        if (!response.ok) {

            throw new Error("Profile API unavailable.");

        }

        const profile = await response.json();

        displayProfile(profile);

    } catch (error) {

        console.error("Profile loading error:", error);

    }

}


function displayProfile(profile) {

    document.getElementById("profile-name").textContent =
        profile.name || "Not available";

    document.getElementById("profile-dob").textContent =
        profile.date_of_birth || "Not available";

    document.getElementById("profile-age").textContent =
        profile.age ?? "Not available";

    document.getElementById("profile-income").textContent =
        profile.annual_income != null
            ? "₹" + Number(profile.annual_income).toLocaleString("en-IN")
            : "Not available";

    document.getElementById("profile-state").textContent =
        profile.state || "Not available";

    document.getElementById("profile-documents").textContent =
        Array.isArray(profile.document_types)
            ? profile.document_types.join(", ") || "Not available"
            : "Not available";

    const missing = profile.missing_information || [];

    document.getElementById("missing-information").innerHTML =
        missing.length
            ? missing.map(item =>
                `<p>${escapeHTML(item)}</p>`
            ).join("")
            : "<p>No missing information reported.</p>";

}


/* SCHEME RECOMMENDATIONS */

async function loadSchemes() {

    try {

        const response = await fetch(`${API_BASE}/recommendations`);

        if (!response.ok) {

            throw new Error("Recommendations API unavailable.");

        }

        const data = await response.json();

        schemes = Array.isArray(data)
            ? data
            : data.recommendations || [];

        updateRecommendationCounts();

        filterSchemes();

    } catch (error) {

        console.error("Recommendation loading error:", error);

    }

}


function getSchemeName(scheme) {

    return scheme.name ||
        scheme.scheme_name ||
        "Unnamed Scheme";

}


function getSchemeStatus(scheme) {

    return scheme.status ||
        scheme.eligibility_status ||
        "Needs Manual Review";

}


function getStatusClass(status) {

    if (status === "Potentially Eligible") {
        return "status-eligible";
    }

    if (status === "More Information Required") {
        return "status-information";
    }

    if (status === "Not Matching") {
        return "status-not-matching";
    }

    return "status-review";

}


/* RECOMMENDATION COUNTS */

function updateRecommendationCounts() {

    const eligible = schemes.filter(
        scheme => getSchemeStatus(scheme) === "Potentially Eligible"
    ).length;

    const moreInfo = schemes.filter(
        scheme => getSchemeStatus(scheme) === "More Information Required"
    ).length;

    const review = schemes.filter(
        scheme => getSchemeStatus(scheme) === "Needs Manual Review"
    ).length;

    document.getElementById("eligible-count").textContent =
        eligible;

    document.getElementById("more-info-count").textContent =
        moreInfo;

    document.getElementById("review-count").textContent =
        review;

}


/* DISPLAY SCHEMES */

function displaySchemes(data) {

    const container = document.getElementById("scheme-list");

    if (!data.length) {

        container.innerHTML = `
            <div class="empty-state">
                No matching scheme recommendations found.
            </div>
        `;

        return;

    }

    container.innerHTML = "";

    data.forEach(scheme => {

        const status = getSchemeStatus(scheme);

        const card = document.createElement("div");

        card.className = "scheme-card";

        const title = document.createElement("h3");

        title.textContent = getSchemeName(scheme);

        const description = document.createElement("p");

        description.textContent =
            scheme.description || "No description available.";

        const badge = document.createElement("span");

        badge.className =
            `scheme-status ${getStatusClass(status)}`;

        badge.textContent = status;

        const button = document.createElement("button");

        button.className = "scheme-details-button";

        button.textContent = "View Scheme Details →";

        button.addEventListener("click", () => {

            showSchemeDetails(scheme);

        });

        card.append(title, description, badge, button);

        container.appendChild(card);

    });

}


/* SCHEME DETAILS */

function showSchemeDetails(scheme) {

    if (!scheme) return;

    const details = [

        `Scheme: ${getSchemeName(scheme)}`,

        `Status: ${getSchemeStatus(scheme)}`,

        `Category: ${scheme.category || "Not available"}`,

        `Benefits: ${scheme.benefits || "Not available"}`,

        `Eligibility: ${scheme.eligibility_text || "Not available"}`,

        `Missing Information: ${
            Array.isArray(scheme.missing_information)
                ? scheme.missing_information.join(", ") || "None reported"
                : scheme.missing_information || "Not available"
        }`,

        `Documents: ${scheme.documents_required || "Not available"}`,

        `Application Process: ${
            scheme.application_process || "Not available"
        }`,

        `Official Website: ${scheme.official_url || "Not available"}`

    ];

    alert(details.join("\n\n"));

}


/* SEARCH AND FILTER */

document.getElementById("search-schemes").addEventListener(
    "input",
    filterSchemes
);

document.getElementById("status-filter").addEventListener(
    "change",
    filterSchemes
);


function filterSchemes() {

    const searchText = document.getElementById("search-schemes")
        .value.toLowerCase();

    const status = document.getElementById("status-filter").value;

    const filtered = schemes.filter(scheme => {

        const name = getSchemeName(scheme).toLowerCase();

        const matchesName = name.includes(searchText);

        const matchesStatus =
            status === "all" ||
            getSchemeStatus(scheme) === status;

        return matchesName && matchesStatus;

    });

    displaySchemes(filtered);

}


/* SECURITY HELPER */

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => {

        const entities = {

            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"

        };

        return entities[character];

    });

}


/* INITIALIZATION */

renderFiles();

loadProfile();

loadSchemes();

console.log("SchemeSimplify frontend initialized.");