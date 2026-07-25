

// ========= Moving the Login Div ============


container = document.querySelector('.parentDiv');

signinBtn = document.querySelector('.signinBtn');
signinDiv = document.querySelector('.signIn');

signupBtn = document.querySelector('.signupBtn');
signupDiv = document.querySelector('.signUp');


signupDiv.inert = true;

signinBtn.addEventListener('click', () => {
    container.classList.add('active')
    signupDiv.inert = false;
})

signupBtn.addEventListener('click', () => {
    container.classList.remove('active');
    signupDiv.inert = true;
})

// Toggling Received and Sent Messages
