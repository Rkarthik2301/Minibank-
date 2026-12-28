async function DebitMoney(event){
    event.preventDefault();
    let amount = Number(document.querySelector(".input #Amount").value.trim());
    let recipient = document.querySelector(".input  #RecipitentAccount").value.trim();
    let TransferData = {
        recipient : recipient,
        amount : amount
    } 
    let button = document.querySelector(".Transfer-money form .button button");
    button.disabled = true;
    try{
        if (Number.isInteger(TransferData.amount)&& TransferData.amount>0 && TransferData.recipient !== ""){
                let response = await fetch("/api/transfers",{
                    method: "POST",
                    headers: {
                                "Content-Type" : "application/json"
                    },
                    body: JSON.stringify(TransferData)
                });

                const data = await response.json();

                if (response.ok){
                    showMessage(data.message);
                    UpdateBalance(data.balance);
                    await loadTransactions();
                    event.target.reset();
                }

                else{
                    showMessage(data.message);
                }   
        }

        else if(TransferData.recipient === ""){
            showMessage("Recipient details is empty");
        }

        else{
            showMessage("Enter a positive whole number");
        }
    }
    catch(error){
        showMessage("Something went wrong. Please try again.");
    }
    finally{
        button.disabled = false;
    }
}
 
function showMessage(message){
    const para = document.querySelector(".Transfer-money #message");
    para.textContent = message;

}

function UpdateBalance(newBalance){
    let balance = document.querySelector("#balance #balanceAmount");
    balance.textContent = newBalance;
}

function checkPassword(password, confirmpassword){
    if (password === confirmpassword){
        return true;
    }
    else{
        return false;
    }
}

async function register(event){
    /* other relevant content*/
    event.preventDefault();
    const password = document.querySelector(".password input").value;
    const confirmpassword = document.querySelector(".confirmPassword input").value;
    const firstName = document.querySelector(".left input").value.trim();
    const lastName = document.querySelector(".right input").value.trim();
    const email = document.querySelector(".e-mail input").value;
    if (!checkPassword(password,confirmpassword)){
        showRegistrationMessage("Passwords do not match");
        return
    }
    const RegisterData = {
    firstName: firstName,
    lastName: lastName,
    email: email,
    password: password,
    confirmPassword: confirmpassword
    };

    const registerBody = JSON.stringify(RegisterData);
    try{
        let response = await fetch ("/api/register",{
            method: "POST",
            headers: {
                    "Content-Type" : "application/json"
                    },
            body: registerBody 
        });
        const data = await response.json();

        if (response.ok) {
            showRegistrationMessage(data.message);
        }
        else {
            showRegistrationMessage(data.message);
        }
    }

    catch(error){
        showRegistrationMessage("Something went wrong. Please try again.");
    }
} 

async function login(event){
    event.preventDefault();
    const email = document.querySelector(".e-mail input").value;
    const password = document.querySelector(".password input").value;

    if (email === ""){
        showLoginMessage("Please enter your email");
        return;
    }

    if (password === ""){
        showLoginMessage("Please enter your password");
        return;
    }

    const login_data= {
        email:email,
        password:password
    }

    const button = document.querySelector(".register main form button");
    button.disabled = true

    try{
        const response = await fetch("/api/login",{
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify(login_data)
        });

        const data = await response.json();

        if (response.ok){
            window.location.href="index.html";
        }
        else{
            showLoginMessage(data.message);
        }

    }
    catch(error){
        showLoginMessage("Something went wrong. Please try again.");
    }
    finally{
        button.disabled = false;
    }
}

async function loadAccount() {
    try {
        const response = await fetch("/api/account");

        if (response.status === 401) {
            window.location.href = "login.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            console.error(data.message);
            return;
        }

        document.querySelector(".AB #balance #balanceAmount").textContent = data.balance;
        document.querySelector(".AB .account-details #accountNumber").textContent = data.accountNumber;

    } catch (error) {
        console.error("Unable to load account details:", error);
    }
}

async function loadTransactions(){

    const historyContainer = document.querySelector(".Transaction-history .history-list");    

    if (!historyContainer) {
        return;
    }

    try{
        const response = await fetch("/api/transactions");
        if (response.status === 401){
            window.location.href = "login.html";
            return;
        }

        const data = await response.json(response);

        if (!response.ok) {
                throw new Error(data.message || "Unable to load transactions")
            }
        
        historyContainer.replaceChildren();

        if (data.transactions.length === 0) {
            const emptyMessage = document.createElement("p");
            emptyMessage.textContent = "No transactions yet.";
            historyContainer.appendChild(emptyMessage);
            return;
        }

        for (const transaction of data.transactions) {
            const transactionElement = document.createElement("div");
            transactionElement.classList.add(
                "transaction",
                transaction.direction
            );

            const details = document.createElement("div");
            details.classList.add("transaction-details");

            const title = document.createElement("h3");

            if (transaction.type === "funding") {
                title.textContent = "Admin funding";
            }
            else if (transaction.direction === "debit") {
                title.textContent = "Money sent";
            }
            else {
                title.textContent = "Money received";
            }

            const counterparty = document.createElement("p");
            counterparty.textContent = transaction.counterparty;

            const date = document.createElement("p");
            const transactionDate = new Date(transaction.date);
            date.textContent = Number.isNaN(transactionDate.getTime())? "Date unavailable": transactionDate.toLocaleString();

            const amount = document.createElement("p");
            amount.classList.add("transaction-amount");

            const sign = transaction.direction === "debit" ? "-" : "+";
            amount.textContent = `${sign}₹${transaction.amount}`;

            details.appendChild(title);
            details.appendChild(counterparty);
            details.appendChild(date);

            transactionElement.appendChild(details);
            transactionElement.appendChild(amount);

            historyContainer.appendChild(transactionElement);
        
        }
    }

    catch (error) {
        console.error("Unable to load transaction history:", error);

        historyContainer.textContent =
            "Unable to load transaction history. Please try again.";
    }
}

async function logout() {

    try {
        const response = await fetch("/api/logout", {
            method: "POST"
        });

        const data = await response.json();

        if (response.ok) {
            window.location.href = "login.html";
        }
        else {
            console.error(data.message);
        }

    }
    catch (error) {
        console.error("Logout failed:", error);
    }
}

function showRegistrationMessage(message){
    const para = document.querySelector("#registration-message");
    para.textContent = message;
    
}

function showLoginMessage(message){
    const para = document.querySelector("#login-message");
    para.textContent = message;
}

function DashboardPolling(){
    setInterval(async ()=>{

        if(document.hidden||isRefreshing){
            return;
        }

        isRefreshing = true;

        try{
            await Promise.all([loadAccount(),loadTransactions()]);
        }
        finally{
            isRefreshing = false;
        }

    },10000);
}

let isRefreshing = false;

let Transferform = document.querySelector(".Transfer-money form");
if(Transferform !== null){
    Transferform.addEventListener("submit", DebitMoney);
}

let RegistrationForm = document.querySelector(".register main form");
if(RegistrationForm !== null && document.querySelector("#registration-message") !== null){
    RegistrationForm.addEventListener("submit",register);
}

let LoginForm = document.querySelector(".register main form");
if (LoginForm !== null && document.querySelector("#login-message") !== null){
    LoginForm.addEventListener("submit", login);
}

const logoutButton = document.querySelector("#logoutButton");
if (logoutButton !== null) {
    logoutButton.addEventListener("click", logout);
}

if (document.querySelector(".AB #balance #balanceAmount")) {
    loadAccount();
    loadTransactions();
    DashboardPolling();
}