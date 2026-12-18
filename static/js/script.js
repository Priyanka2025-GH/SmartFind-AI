
const API_URL = "/api";

let currentUser = null;


// ======================================
// 1. UPDATE NAVBAR
// ======================================

function updateNavbar() {

    const authActions = document.getElementById("authActions");
    const userGreeting = document.getElementById("userGreeting");
    const userName = document.getElementById("userName");

    if (!authActions || !userGreeting || !userName) {
        return;
    }

    if (currentUser) {

        authActions.style.display = "none";
        userGreeting.style.display = "flex";

        userName.textContent = `Hello, ${currentUser.full_name}`;

    } else {

        authActions.style.display = "flex";
        userGreeting.style.display = "none";

    }
}


// ======================================
// 2. GET LOGGED-IN USER
// ======================================

async function loadCurrentUser() {

    try {

        const response = await fetch("/api/auth/me");
        const data = await response.json();

        if (response.ok && data.success) {

            currentUser = {
                user_id: data.user_id,
                full_name: data.full_name || "User"
            };

        } else {

            currentUser = null;

        }

    } catch (error) {

        console.error("User Session Error:", error);
        currentUser = null;

    }

    updateNavbar();
}


// ======================================
// 3. USER LOGOUT
// ======================================

async function logoutUser() {

    const confirmLogout = confirm("Are you sure you want to logout?");

    if (!confirmLogout) {
        return;
    }

    try {

        const response = await fetch("/api/auth/logout", {
            method: "POST"
        });

        const data = await response.json();

        if (response.ok && data.success) {

            currentUser = null;

            updateNavbar();

            alert("Logout successful!");

            window.location.href = "/";

        } else {

            alert(data.message || "Logout failed.");

        }

    } catch (error) {

        console.error("Logout Error:", error);
        alert("Unable to logout. Please try again.");

    }
}


// ======================================
// 4. PRODUCT CARD
// ======================================

function createProductCard(product, showScore = false) {

    const card = document.createElement("div");
    card.className = "product-card";

    const image = document.createElement("img");
    image.src = product.image_url || "";
    image.alt = product.product_name || "Product";

    const title = document.createElement("h3");
    title.textContent = product.product_name || "Product";

    const description = document.createElement("p");
    description.textContent =
        (product.description || "").substring(0, 90);

    const price = document.createElement("p");
    price.className = "price";
    price.textContent = `₹${product.price ?? "N/A"}`;

    card.append(image, title, description, price);

    if (showScore) {

        const score = document.createElement("p");
        score.textContent =
            `AI Match: ${product.personalization_score}%`;

        card.appendChild(score);

    }

    const viewButton = document.createElement("button");
    viewButton.textContent = "View Product";

    viewButton.addEventListener("click", () => {
        openProductDetails(product);
    });

    card.appendChild(viewButton);

    return card;
}


// ======================================
// 5. PRODUCT DETAILS POPUP
// ======================================

async function openProductDetails(product) {

    if (!currentUser) {

        alert("Please login to view product details.");
        window.location.href = "/auth?mode=login";

        return;
    }

    try {

        const viewResponse = await fetch(
            `${API_URL}/products/${product.product_id}/view?user_id=${currentUser.user_id}`,
            { method: "POST" }
        );

        const result = await viewResponse.json();

        if (!viewResponse.ok || !result.success) {

            alert(result.message || "Unable to record product view.");
            return;

        }

        loadRecommendations();

    } catch (error) {

        console.error("View Error:", error);
        alert("Unable to connect to server.");

        return;
    }

    const oldModal = document.getElementById("productModal");

    if (oldModal) {
        oldModal.remove();
    }

    const modal = document.createElement("div");
    modal.id = "productModal";

    Object.assign(modal.style, {
        position: "fixed",
        inset: "0",
        background: "rgba(0,0,0,0.7)",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: "9999",
        padding: "20px"
    });

    const content = document.createElement("div");

    Object.assign(content.style, {
        background: "white",
        padding: "25px",
        borderRadius: "15px",
        width: "100%",
        maxWidth: "650px",
        maxHeight: "85vh",
        overflowY: "auto",
        position: "relative"
    });

    const closeButton = document.createElement("button");
    closeButton.textContent = "✕";

    Object.assign(closeButton.style, {
        position: "absolute",
        top: "12px",
        right: "12px",
        padding: "8px 12px",
        cursor: "pointer"
    });

    closeButton.addEventListener("click", () => modal.remove());

    const image = document.createElement("img");
    image.src = product.image_url || "";
    image.alt = product.product_name || "Product";

    Object.assign(image.style, {
        width: "100%",
        maxHeight: "280px",
        objectFit: "contain",
        marginBottom: "15px"
    });

    const title = document.createElement("h2");
    title.textContent = product.product_name || "Product";

    const description = document.createElement("p");
    description.textContent =
        product.description || "No description available.";

    const brand = document.createElement("p");
    brand.textContent = `Brand: ${product.brand || "Not available"}`;

    const category = document.createElement("p");
    category.textContent =
        `Category: ${product.category_name || "Not available"}`;

    const price = document.createElement("h3");
    price.textContent = `Price: ₹${product.price ?? "N/A"}`;

    const buyButton = document.createElement("button");
    buyButton.textContent = "Buy Now";

    Object.assign(buyButton.style, {
        background: "#3448a5",
        color: "white",
        border: "none",
        padding: "12px 25px",
        borderRadius: "7px",
        cursor: "pointer",
        marginTop: "18px",
        fontSize: "16px"
    });

    buyButton.addEventListener("click", () => {

        modal.remove();
        openCheckout(product);

    });

    content.append(
        closeButton,
        image,
        title,
        description,
        brand,
        category,
        price,
        buyButton
    );

    modal.appendChild(content);

    modal.addEventListener("click", event => {

        if (event.target === modal) {
            modal.remove();
        }

    });

    document.body.appendChild(modal);
}


// ======================================
// 6. CHECKOUT PAGE
// ======================================

function openCheckout(product) {

    if (!currentUser) {

        alert("Please login before buying.");
        window.location.href = "/auth?mode=login";

        return;
    }

    const oldCheckout = document.getElementById("checkoutModal");

    if (oldCheckout) {
        oldCheckout.remove();
    }

    const modal = document.createElement("div");
    modal.id = "checkoutModal";

    Object.assign(modal.style, {
        position: "fixed",
        inset: "0",
        background: "rgba(0,0,0,0.7)",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: "10000",
        padding: "20px"
    });

    const box = document.createElement("div");

    Object.assign(box.style, {
        background: "white",
        padding: "25px",
        borderRadius: "12px",
        width: "100%",
        maxWidth: "500px",
        maxHeight: "90vh",
        overflowY: "auto"
    });

    const heading = document.createElement("h2");
    heading.textContent = "Complete Your Order";

    const productName = document.createElement("p");
    productName.textContent =
        `Product: ${product.product_name}`;

    const productPrice = document.createElement("h3");
    productPrice.textContent = `Total: ₹${product.price}`;

    const addressLabel = document.createElement("label");
    addressLabel.textContent = "Shipping Address";

    const addressInput = document.createElement("textarea");
    addressInput.placeholder = "Enter your complete address";
    addressInput.required = true;

    Object.assign(addressInput.style, {
        width: "100%",
        minHeight: "90px",
        padding: "10px",
        margin: "8px 0 15px",
        border: "1px solid #ccc",
        borderRadius: "6px"
    });

    const phoneLabel = document.createElement("label");
    phoneLabel.textContent = "Phone Number";

    const phoneInput = document.createElement("input");
    phoneInput.type = "tel";
    phoneInput.placeholder = "Enter your phone number";
    phoneInput.required = true;

    Object.assign(phoneInput.style, {
        width: "100%",
        padding: "11px",
        margin: "8px 0 15px",
        border: "1px solid #ccc",
        borderRadius: "6px"
    });

    const paymentLabel = document.createElement("p");
    paymentLabel.textContent = "Payment Method: Cash on Delivery";

    const placeButton = document.createElement("button");
    placeButton.textContent = "Place Order";

    Object.assign(placeButton.style, {
        background: "#198754",
        color: "white",
        padding: "12px 20px",
        border: "none",
        borderRadius: "6px",
        cursor: "pointer",
        marginTop: "15px"
    });

    const cancelButton = document.createElement("button");
    cancelButton.textContent = "Cancel";

    Object.assign(cancelButton.style, {
        background: "#dc3545",
        color: "white",
        padding: "12px 20px",
        border: "none",
        borderRadius: "6px",
        cursor: "pointer",
        marginLeft: "10px"
    });

    cancelButton.addEventListener("click", () => modal.remove());

    placeButton.addEventListener("click", async () => {

        const shippingAddress = addressInput.value.trim();
        const phone = phoneInput.value.trim();

        if (!shippingAddress || !phone) {

            alert("Please enter address and phone number.");
            return;

        }

        if (!/^[0-9+\-\s()]{10,20}$/.test(phone)) {

            alert("Please enter a valid phone number.");
            return;

        }

        placeButton.disabled = true;
        placeButton.textContent = "Placing Order...";

        try {

            const response = await fetch(
                `${API_URL}/orders/place-order`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        shipping_address: shippingAddress,
                        phone: phone,
                        items: [
                            {
                                product_id: product.product_id,
                                quantity: 1
                            }
                        ]
                    })
                }
            );

            const result = await response.json();

            if (response.status === 401) {

                alert("Please login first.");
                window.location.href = "/auth?mode=login";

                return;
            }

            if (result.success) {

                modal.remove();

                alert(
                    `Order placed successfully!\nOrder ID: ${result.order.order_id}\nTotal: ₹${result.order.total_amount}`
                );

            } else {

                alert(result.message || "Order failed.");

            }

        } catch (error) {

            console.error("Order Error:", error);
            alert("Unable to place order. Please try again.");

        } finally {

            placeButton.disabled = false;
            placeButton.textContent = "Place Order";

        }

    });

    box.append(
        heading,
        productName,
        productPrice,
        addressLabel,
        addressInput,
        phoneLabel,
        phoneInput,
        paymentLabel,
        placeButton,
        cancelButton
    );

    modal.appendChild(box);
    document.body.appendChild(modal);
}


// ======================================
// 7. LOAD ALL PRODUCTS
// ======================================

async function loadProducts() {

    const container = document.getElementById("productContainer");

    try {

        const response = await fetch(`${API_URL}/products`);
        const data = await response.json();

        const products = data.products || [];

        container.innerHTML = "";

        if (!response.ok || products.length === 0) {

            container.textContent = "No products available.";
            return;

        }

        products.forEach(product => {
            container.appendChild(createProductCard(product));
        });

    } catch (error) {

        console.error("Product Loading Error:", error);
        container.textContent = "Unable to load products.";

    }
}


// ======================================
// 8. SEARCH PRODUCTS
// ======================================

async function searchProducts() {

    const query = document.getElementById("searchInput").value.trim();
    const container = document.getElementById("productContainer");

    if (!query) {

        alert("Please enter a product name.");
        return;

    }

    try {

        const userParam = currentUser
            ? `&user_id=${currentUser.user_id}`
            : "";

        const response = await fetch(
            `${API_URL}/products/search?q=${encodeURIComponent(query)}${userParam}`
        );

        const data = await response.json();
        const products = data.products || [];

        container.innerHTML = "";

        if (!response.ok || products.length === 0) {

            container.textContent = "No products found.";
            return;

        }

        products.forEach(product => {
            container.appendChild(createProductCard(product));
        });

    } catch (error) {

        console.error("Search Error:", error);
        container.textContent = "Search failed.";

    }
}


// ======================================
// 9. PERSONALIZED RECOMMENDATIONS
// ======================================

async function loadRecommendations() {

    const container =
        document.getElementById("recommendationContainer");

    if (!currentUser) {

        container.innerHTML = "Login to see personalized recommendations.";
        return;

    }

    try {

        const response = await fetch(
            `${API_URL}/users/${currentUser.user_id}/recommendations`
        );

        const data = await response.json();
        const products = data.recommendations || [];

        container.innerHTML = "";

        if (!response.ok || products.length === 0) {

            container.textContent = "No recommendations available.";
            return;

        }

        products.forEach(product => {
            container.appendChild(createProductCard(product, true));
        });

    } catch (error) {

        console.error("Recommendation Error:", error);
        container.textContent = "Unable to load recommendations.";

    }
}


// ======================================
// 10. AI SHOPPING ASSISTANT
// ======================================

async function sendMessage() {

    const input = document.getElementById("chatInput");
    const messages = document.getElementById("chatMessages");

    const message = input.value.trim();

    if (!message) return;

    const userMessage = document.createElement("p");
    userMessage.className = "user-message";
    userMessage.textContent = message;

    messages.appendChild(userMessage);
    input.value = "";

    const loadingMessage = document.createElement("p");
    loadingMessage.className = "bot-message";
    loadingMessage.textContent = "AI is thinking...";

    messages.appendChild(loadingMessage);

    try {

        const response = await fetch(`${API_URL}/ai/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        loadingMessage.textContent = response.ok
            ? (data.ai_response || "No response received from AI.")
            : (data.message || "AI request failed.");

    } catch (error) {

        console.error("AI Chat Error:", error);

        loadingMessage.textContent =
            "Unable to connect to AI Assistant.";

    }

    messages.scrollTop = messages.scrollHeight;
}


// ======================================
// 11. BUTTON EVENTS
// ======================================

document.getElementById("searchButton")
    .addEventListener("click", searchProducts);

document.getElementById("sendButton")
    .addEventListener("click", sendMessage);

document.getElementById("logoutButton")
    .addEventListener("click", logoutUser);


// ======================================
// 12. ENTER KEY SUPPORT
// ======================================

document.getElementById("searchInput")
    .addEventListener("keydown", event => {

        if (event.key === "Enter") {
            searchProducts();
        }

    });

document.getElementById("chatInput")
    .addEventListener("keydown", event => {

        if (event.key === "Enter") {
            sendMessage();
        }

    });


// ======================================
// 13. START APPLICATION
// ======================================

document.addEventListener("DOMContentLoaded", async () => {

    await loadCurrentUser();

    await loadProducts();

    await loadRecommendations();

});
