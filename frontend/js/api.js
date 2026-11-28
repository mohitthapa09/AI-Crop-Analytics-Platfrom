
/* ========================================
   1. API CONFIGURATION
======================================== */

// Use the configured API URL if provided.
// Otherwise, use the current server's /api endpoint.
const API_BASE_URL =
    window.API_BASE_URL || `${location.origin}/api`;


/* ========================================
   2. CUSTOM API ERROR
======================================== */

class ApiError extends Error {
    constructor(message, status) {
        super(message);

        this.name = "ApiError";
        this.status = status;
    }
}


/* ========================================
   3. UNAUTHORIZED HANDLER
======================================== */

let unauthorizedHandler = null;


/* ========================================
   4. COMMON API REQUEST FUNCTION
======================================== */

async function request(
    path,
    {
        method = "GET",
        body = null,
        formData = null,
        auth = true
    } = {}
) {
    const options = {
        method,
        credentials: "include",
        headers: {}
    };

    // Handle multipart form data.
    if (formData) {
        options.body = formData;
    }

    // Handle JSON request bodies.
    else if (body !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    let response;

    // Send the HTTP request.
    try {
        response = await fetch(
            `${API_BASE_URL}${path}`,
            options
        );
    } catch (error) {
        throw new ApiError(
            "Cannot reach the AgriVision-AI server. " +
            "Start the Flask backend and open the site from " +
            "http://127.0.0.1:5000.",
            0
        );
    }

    // Parse the JSON response.
    let payload = null;

    try {
        payload = await response.json();
    } catch (error) {
        // The server may return an empty or non-JSON response.
    }

    // Handle expired or missing authentication.
    if (
        response.status === 401 &&
        auth &&
        unauthorizedHandler
    ) {
        unauthorizedHandler();
    }

    // Validate HTTP status and API response structure.
    if (
        !response.ok ||
        !payload ||
        payload.success !== true
    ) {
        throw new ApiError(
            (payload && payload.message) ||
            `Request failed (HTTP ${response.status}).`,
            response.status
        );
    }

    // Return the actual response data.
    return payload.data;
}


/* ========================================
   5. PUBLIC API METHODS
======================================== */

window.API = {

    // ------------------------------------
    // Authentication
    // ------------------------------------

    setUnauthorizedHandler(fn) {
        unauthorizedHandler = fn;
    },

    login(email, password) {
        return request("/auth/login", {
            method: "POST",
            body: {
                email,
                password
            }
        });
    },

    signup(name, email, password) {
        return request("/auth/signup", {
            method: "POST",
            body: {
                name,
                email,
                password
            }
        });
    },

    logout() {
        return request("/auth/logout", {
            method: "POST"
        });
    },

    me() {
        return request("/auth/me", {
            auth: false
        });
    },

    publicOverview() {
        return request("/public/overview", {
            auth: false
        });
    },

    forgotPassword(email) {
        return request("/auth/forgot", {
            method: "POST",
            body: {
                email
            },
            auth: false
        });
    },


    // ------------------------------------
    // User Profile
    // ------------------------------------

    getProfile() {
        return request("/user/profile");
    },

    updateProfile(name) {
        return request("/user/profile", {
            method: "PUT",
            body: {
                name
            }
        });
    },

    changePassword(current_password, new_password) {
        return request("/user/password", {
            method: "POST",
            body: {
                current_password,
                new_password
            }
        });
    },


    // ------------------------------------
    // Soil Data and Search
    // ------------------------------------

    getStates() {
        return request("/soil/states");
    },

    getCities(state) {
        return request(
            `/soil/cities?state=${encodeURIComponent(state)}`
        );
    },

    getSoilTypes() {
        return request("/soil/types");
    },

    getCrops() {
        return request("/soil/crops");
    },

    searchSoil(params) {
        return request(
            `/soil/search?${new URLSearchParams(params)}`
        );
    },

    getRecommendations(state, city) {
        return request(
            `/soil/recommendations?${new URLSearchParams({
                state,
                city
            })}`
        );
    },

    getSearchHistory() {
        return request("/soil/history");
    },


    // ------------------------------------
    // Soil Scans
    // ------------------------------------

    uploadSoilScan(formData) {
        return request("/scan/upload", {
            method: "POST",
            formData
        });
    },

    getScans() {
        return request("/scans");
    },

    getScan(id) {
        return request(`/scans/${encodeURIComponent(id)}`);
    },


    // ------------------------------------
    // Analytics and Reports
    // ------------------------------------

    getAnalytics(query = "") {
        return request(`/analytics${query}`);
    },

    exportReport(id) {
        return request(`/export/${encodeURIComponent(id)}`);
    },

    getSoilIntelligence(id) {
        return request(`/intelligence/${encodeURIComponent(id)}`);
    }
};
