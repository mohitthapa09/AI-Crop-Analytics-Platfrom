
/* ========================================
   1. LOAD USER PROFILE
======================================== */

requireAuth().then((user) => {
    renderNavbar("profile");

    // Display current user information
    el("p-name").textContent = user.name || "";
    el("p-email").textContent = user.email || "";

    el("p-created").textContent = (
        user.created_at || ""
    ).slice(0, 10);
});


/* ========================================
   2. UPDATE PROFILE NAME
======================================== */

el("name-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const name = el("new-name").value.trim();

    // Validate name
    if (!name) {
        showAlert(
            "name-msg",
            "Please enter a name."
        );
        return;
    }

    try {
        // Update profile through the API
        const data = await API.updateProfile(name);

        // Update the global user information
        window.currentUser = data.user;

        // Update displayed name
        el("p-name").textContent = data.user.name;

        // Display success message
        showAlert(
            "name-msg",
            "Name updated.",
            "success"
        );

    } catch (error) {
        showAlert(
            "name-msg",
            error.message
        );
    }
});


/* ========================================
   3. CHANGE PASSWORD
======================================== */

el("pw-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const currentPassword = el("cur-pw").value;
    const newPassword = el("new-pw").value;
    const confirmPassword = el("cf-pw").value;

    // Validate password length
    if (newPassword.length < 8) {
        showAlert(
            "pw-msg",
            "New password must be at least 8 characters."
        );
        return;
    }

    // Validate password confirmation
    if (newPassword !== confirmPassword) {
        showAlert(
            "pw-msg",
            "New passwords do not match."
        );
        return;
    }

    try {
        // Change password through the API
        const data = await API.changePassword(
            currentPassword,
            newPassword
        );

        // Display success message
        showAlert(
            "pw-msg",
            data.message || "Password updated.",
            "success"
        );

        // Clear password fields
        el("pw-form").reset();

    } catch (error) {
        showAlert(
            "pw-msg",
            error.message
        );
    }
});
