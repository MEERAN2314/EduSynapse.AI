document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('user-login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async (event) => {
            event.preventDefault();

            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;

            console.log('Attempting login for:', username);

            try {
                const response = await fetch('/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ username, password }),
                });

                const result = await response.json();
                console.log('Login response:', result);

                if (response.ok && result.message === "Login successful") {
                    localStorage.setItem('loggedInUser', result.username); // Store username
                    alert('Login successful! Redirecting to home page...');
                    window.location.href = '/'; // Redirect to home page on successful login
                } else {
                    alert('Login failed: ' + result.message);
                }
            } catch (error) {
                console.error('Error during login fetch:', error);
                alert('An error occurred during login. Please try again.');
            }
        });
    }

    const signupForm = document.getElementById('signup-form');
    if (signupForm) {
        signupForm.addEventListener('submit', async (event) => {
            event.preventDefault();

            const email = document.getElementById('email').value; // Get email from the email input
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;

            // For signup, use email as username as per the UI design
            const username = email;

            if (password !== confirmPassword) {
                alert('Passwords do not match!');
                return;
            }

            console.log('Attempting signup for:', username, email);

            try {
                const response = await fetch('/signup', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ username, email, password }),
                });

                const result = await response.json();
                console.log('Signup response:', result);

                if (response.ok && result.message === "User registered successfully") {
                    alert('User registered successfully! Redirecting to login...');
                    window.location.href = '/login'; // Redirect to login page after successful signup
                } else {
                    alert('Signup failed: ' + result.message);
                }
            } catch (error) {
                console.error('Error during signup fetch:', error);
                alert('An error occurred during signup. Please try again.');
            }
        });
    }

    // Logic for tab switching on login page (if needed)
    const tabButtons = document.querySelectorAll('.auth-tabs .tab-button');
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            tabButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
            // In a real application, you'd switch content here based on data-tab attribute
            // For now, we only have one login form, so this is mostly for visual effect.
        });
    });
});
