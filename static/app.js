
document.addEventListener("DOMContentLoaded", () => {
    const courtSelect = document.getElementById("court-select");
    const dateInput = document.getElementById("date-input");
    const hoursSelect = document.getElementById("hours-select");
    const slotsDiv = document.getElementById("slots");
    const message = document.getElementById("message");
    const userInfo = document.getElementById("user-info");
    const logoutBtn = document.getElementById("logout-btn");
    const loginForm = document.getElementById("login-form");
    const registerForm = document.getElementById("register-form");
    const bookBtn = document.getElementById("book-btn");
    const myBookings = document.getElementById("my-bookings");
    const quote = document.getElementById("quote");

    let selectedHour = null;

    function todayISO() {
        const now = new Date();
        const istDate = new Date(
            now.getTime() + 5.5 * 60 * 60 * 1000
        );
        return istDate.toISOString().slice(0, 10);
    }

    function slotLabel(hour) {
        const period = hour >= 12 ? "PM" : "AM";
        const displayHour = hour % 12 || 12;
        return `${displayHour}:00 ${period}`;
    }

    function formatRupees(amount) {
        return "₹" + Number(amount).toLocaleString("en-IN");
    }

    function quoteSummary(data) {
        const label = data.lines.length === 1
            ? "1 hour"
            : data.lines.length + " hours";

        return label + ": " + formatRupees(data.subtotal) +
            " + GST " + formatRupees(data.gst) +
            " = " + formatRupees(data.total);
    }

    async function api(url, options = {}) {
        const response = await fetch(url, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {})
            }
        });

        const data = await response.json();

        if (!response.ok) {
            const error = new Error(
                data.error || "Something went wrong"
            );
            error.details = data.details;
            throw error;
        }

        return data;
    }

    function showError(error) {
        let text = error.message || "Something went wrong";

        if (error.details) {
            text += ": " + Object.entries(error.details)
                .map(([key, value]) => `${key}: ${value}`)
                .join(", ");
        }

        message.textContent = text;
    }

    async function loadQuote() {
        if (selectedHour === null) return;

        try {
            const params = new URLSearchParams({
                court_id: courtSelect.value,
                date: dateInput.value,
                start_hour: selectedHour,
                hours: hoursSelect.value
            });

            const data = await api("/api/quote?" + params.toString());
            quote.textContent = quoteSummary(data);
        } catch (error) {
            showError(error);
            quote.textContent = "";
        }
    }

    async function loadCourts() {
        try {
            const data = await api("/api/courts");
            courtSelect.replaceChildren();

            data.courts.forEach(court => {
                const option = document.createElement("option");
                option.value = court.id;
                option.textContent = court.name;
                courtSelect.appendChild(option);
            });

            await loadSlots();
        } catch (error) {
            showError(error);
        }
    }

    async function loadSlots() {
        selectedHour = null;
        slotsDiv.replaceChildren();
        slotsDiv.textContent = "Loading...";
        quote.textContent = "";

        try {
            const courtId = courtSelect.value;
            const date = dateInput.value;

            const data = await api(
                `/api/courts/${courtId}/slots?date=${date}`
            );

            slotsDiv.replaceChildren();

            data.slots.forEach(slot => {
                const button = document.createElement("button");
                button.type = "button";
                button.textContent = slotLabel(slot.hour);
                button.dataset.hour = slot.hour;

                button.classList.add(
                    slot.available ? "available" : "booked"
                );

                button.disabled = !slot.available;

                button.addEventListener("click", () => {
                    document.querySelectorAll("#slots button")
                        .forEach(btn => btn.classList.remove("selected"));

                    button.classList.add("selected");
                    selectedHour = slot.hour;
                    loadQuote();
                });

                slotsDiv.appendChild(button);
            });
        } catch (error) {
            slotsDiv.replaceChildren();
            showError(error);
        }
    }

    async function checkLogin() {
        try {
            const data = await api("/api/auth/me");
            userInfo.textContent = "Logged in as " + data.user.name;
            loginForm.hidden = true;
            registerForm.hidden = true;
            logoutBtn.hidden = false;
            await loadMyBookings();
        } catch (error) {
            userInfo.textContent = "Please log in to book a court.";
            loginForm.hidden = false;
            registerForm.hidden = false;
            logoutBtn.hidden = true;
            myBookings.replaceChildren();
        }
    }

    async function loadMyBookings() {
        try {
            const data = await api("/api/bookings/mine");
            myBookings.replaceChildren();

            data.bookings.forEach(booking => {
                const item = document.createElement("li");
                item.dataset.id = booking.id;

                const endHour = booking.start_hour + booking.hours;

                item.textContent =
                    `#${booking.id} - ${booking.court_name} | ` +
                    `${booking.play_date} | ${slotLabel(booking.start_hour)} ` +
                    `to ${slotLabel(endHour)} | ${formatRupees(booking.amount)} | ` +
                    `${booking.status}`;

                if (booking.status === "booked") {
                    const cancelBtn = document.createElement("button");
                    cancelBtn.type = "button";
                    cancelBtn.textContent = "Cancel";
                    cancelBtn.className = "cancel-btn";

                    cancelBtn.addEventListener("click", async () => {
                        try {
                            await api(`/api/bookings/${booking.id}/cancel`, {
                                method: "POST"
                            });

                            message.textContent = "Booking cancelled";
                            await loadMyBookings();
                            await loadSlots();
                        } catch (error) {
                            showError(error);
                        }
                    });

                    item.appendChild(cancelBtn);
                }

                myBookings.appendChild(item);
            });
        } catch (error) {
            showError(error);
        }
    }

    loginForm.addEventListener("submit", async event => {
        event.preventDefault();

        try {
            await api("/api/auth/login", {
                method: "POST",
                body: JSON.stringify({
                    email: document.getElementById("login-email").value,
                    password: document.getElementById("login-password").value
                })
            });

            message.textContent = "Login successful";
            loginForm.reset();
            await checkLogin();
        } catch (error) {
            showError(error);
        }
    });

    registerForm.addEventListener("submit", async event => {
        event.preventDefault();

        try {
            await api("/api/auth/register", {
                method: "POST",
                body: JSON.stringify({
                    name: document.getElementById("reg-name").value,
                    email: document.getElementById("reg-email").value,
                    password: document.getElementById("reg-password").value
                })
            });

            message.textContent = "Registration successful";
            registerForm.reset();
            await checkLogin();
        } catch (error) {
            showError(error);
        }
    });

    logoutBtn.addEventListener("click", async () => {
        try {
            await api("/api/auth/logout", { method: "POST" });
            message.textContent = "Logged out successfully";
            await checkLogin();
        } catch (error) {
            showError(error);
        }
    });

    bookBtn.addEventListener("click", async () => {
        if (selectedHour === null) {
            message.textContent = "Please select an available slot";
            return;
        }

        try {
            const data = await api("/api/bookings", {
                method: "POST",
                body: JSON.stringify({
                    court_id: Number(courtSelect.value),
                    date: dateInput.value,
                    start_hour: selectedHour,
                    hours: Number(hoursSelect.value)
                })
            });

            message.textContent =
                `Booked! Booking #${data.id} – ${formatRupees(data.amount)}`;

            await loadSlots();
            await loadMyBookings();
        } catch (error) {
            showError(error);
        }
    });

    courtSelect.addEventListener("change", loadSlots);
    dateInput.addEventListener("change", loadSlots);

    hoursSelect.addEventListener("change", loadQuote);

    dateInput.value = todayISO();

    loadCourts();
    checkLogin();
});

