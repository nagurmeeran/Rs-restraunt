// --- CONFIGURATION ---
// If you are using ngrok, paste your URL here (e.g., 'https://yourname.ngrok-free.app')
// Leave it as '' to automatically detect or use local connection.
const NGROK_URL = 'https://unsliced-gage-partway.ngrok-free.dev';

const API_BASE_URL = NGROK_URL || (window.location.hostname.includes('ngrok') ? window.location.origin : 'http://127.0.0.1:5000');
// ---------------------
let cart = JSON.parse(localStorage.getItem('pizzaCart')) || [];

function addToCart(name, price, image) {
    cart.push({ name, price, image });
    localStorage.setItem('pizzaCart', JSON.stringify(cart));
    updateCartCount();
}

function updateCartCount() {
    const countElement = document.getElementById('cart-count');
    if (countElement) {
        countElement.innerText = cart.length;
    }
}

function renderCart() {
    const cartItemsContainer = document.getElementById('cart-items-container');
    const cartTotalElement = document.getElementById('cart-total');
    if (!cartItemsContainer) return;

    cartItemsContainer.innerHTML = '';
    let total = 0;

    if (cart.length === 0) {
        cartItemsContainer.innerHTML = '<p class="empty-cart">Your cart is empty.</p>';
        document.getElementById('cart-subtotal').innerText = '0';
        document.getElementById('cart-tax').innerText = '0';
        cartTotalElement.innerText = '0';
        return;
    }

    cart.forEach((item, index) => {
        total += parseInt(item.price);
        cartItemsContainer.innerHTML += `
            <div class="cart-item">
                <img src="${item.image}" alt="${item.name}">
                <div class="cart-item-info">
                    <h3>${item.name}</h3>
                    <p>Price: &#8377; ${item.price}</p>
                </div>
                <button class="btn remove-btn" onclick="removeFromCart(${index})">Remove</button>
            </div>
        `;
    });

    const taxAmount = Math.round(total * 0.18);
    const finalTotal = total + taxAmount;

    document.getElementById('cart-subtotal').innerText = total;
    document.getElementById('cart-tax').innerText = taxAmount;
    cartTotalElement.innerText = finalTotal;
}

function removeFromCart(index) {
    cart.splice(index, 1);
    localStorage.setItem('pizzaCart', JSON.stringify(cart));
    updateCartCount();
    renderCart();
}

function checkout() {
    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }
    const user = localStorage.getItem('currentUser');
    if (!user) {
        alert("Please log in to place an order!");
        window.location.href = 'login.html';
        return;
    }

    // Open payment modal
    const totalAmount = document.getElementById('cart-total').innerText;
    document.getElementById('modal-total').innerText = totalAmount;

    // Generate actual UPI QR Code with variable total amount
    const upiID = "rsrestaurant@upi";
    const upiString = `upi://pay?pa=${upiID}&pn=RS%20Restaurant&am=${totalAmount}&cu=INR`;
    const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent(upiString)}`;

    document.getElementById('payment-qr').src = qrUrl;
    document.getElementById('payment-modal').classList.remove('hidden');
}

function closePayment() {
    document.getElementById('payment-modal').classList.add('hidden');
}

async function processPayment(e) {
    e.preventDefault();
    const payBtn = document.getElementById('pay-btn');
    const user = localStorage.getItem('currentUser');
    const totalAmount = document.getElementById('cart-total').innerText;

    payBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Processing Securely...';
    payBtn.style.opacity = '0.8';
    payBtn.style.cursor = 'not-allowed';
    payBtn.disabled = true;

    try {
        const orderDate = new Date().toLocaleString(); // Captures exact PC time
        const response = await fetch(`${API_BASE_URL}/api/place_order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'ngrok-skip-browser-warning': 'true'
            },
            body: JSON.stringify({
                username: user,
                items: cart.map(item => item.name).join(', '),
                total_amount: parseFloat(totalAmount),
                order_date: orderDate
            })
        });

        if (response.ok) {
            const data = await response.json();
            console.log('Order Stored:', data);

            setTimeout(() => {
                alert(`Payment Successful! Your tasty pizza order has been placed and stored securely (Order ID: ${data.order_id}).`);

                // Clear cart locally
                cart = [];
                localStorage.setItem('pizzaCart', JSON.stringify(cart));
                updateCartCount();
                renderCart();
                closePayment();

                // Reset button
                payBtn.innerHTML = 'Pay Now';
                payBtn.style.opacity = '1';
                payBtn.style.cursor = 'pointer';
                payBtn.disabled = false;
                document.getElementById('payment-form').reset();
            }, 2000);
        } else {
            const errorData = await response.json();
            alert('Order Error: ' + errorData.error);
            payBtn.innerHTML = 'Pay Now';
            payBtn.disabled = false;
        }
    } catch (err) {
        alert('Failed to connect to the server for placing order');
        payBtn.innerHTML = 'Pay Now';
        payBtn.disabled = false;
    }
}

function checkLoginState() {
    const user = localStorage.getItem('currentUser');
    const authNavNodes = document.querySelectorAll('#auth-nav');

    authNavNodes.forEach(authNavNode => {
        if (user) {
            const savedPic = localStorage.getItem('profilePic');
            const userIcon = savedPic ? `<img src="${savedPic}" style="width: 25px; height: 25px; border-radius: 50%; object-fit: cover; margin-right: 5px; vertical-align: middle; border: 1px solid #ddd;">` : '';
            const welcomeLabel = savedPic ? user : `Welcome, ${user}`;

            authNavNode.innerHTML = `
                <div class="auth-dropdown">
                    <a class="welcome-text" style="cursor: pointer; color: #16a083; display: flex; align-items: center;">${userIcon} ${welcomeLabel} <i class="fa-solid fa-chevron-down" style="font-size:0.7rem; margin-left: 5px;"></i></a>
                    <div class="auth-dropdown-content">
                        <a href="profile.html"><i class="fa-solid fa-user"></i> Profile</a>
                        <a href="#" onclick="logout()"><i class="fa-solid fa-right-from-bracket"></i> Logout</a>
                    </div>
                </div>
            `;
        } else {
            authNavNode.innerHTML = `<a href="login.html">Login</a>`;
        }
    });
}

function logout() {
    localStorage.removeItem('currentUser');
    window.location.reload();
}

document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();
    renderCart();
    checkLoginState();
});
