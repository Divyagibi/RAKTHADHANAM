# How to Upload Your Project to GitHub (Step-by-Step)

Since this is your first time, follow these steps exactly.

## Step 1: Create a Repository on GitHub
1.  Open your browser and sign in to [GitHub](https://github.com/login).
2.  Go to this link to create a new repository: [https://github.com/new](https://github.com/new)
3.  **Repository Name**: Enter `blood-donation-system` (or any name you like).
4.  **Privacy**: Select **Public** (so you can share it) or **Private**.
5.  **Important**: Do **NOT** check any boxes like "Add a README", "Add .gitignore", or "Choose a license". We already created these files for you.
6.  Click the green **Create repository** button.

## Step 2: Open the Terminal in VS Code
1.  Look at your VS Code window.
2.  If you don't see a "Terminal" panel at the bottom, go to the top menu: **Terminal > New Terminal**.
3.  Alternatively, press `Ctrl + ~` (the key above Tab).

## Step 3: Run These Commands
Copy and paste these commands into your terminal one by one. Press **Enter** after each command.

**1. Initialize Git (Start a new repository):**
```bash
git init
```

**2. Add your files to the staging area:**
```bash
git add .
```
*(Note: There is a space and a dot at the end)*

**3. Save your changes (Commit):**
```bash
git commit -m "Initial commit - Complete Blood Donation System"
```

**4. Connect to your GitHub repository:**
*Replace `YOUR_USERNAME` with your actual GitHub username.*
```bash
git remote add origin https://github.com/YOUR_USERNAME/blood-donation-system.git
```
*(If you used a different name than `blood-donation-system`, change that too. You can find this exact command on the page you just opened on GitHub).*

**5. Upload your code (Push):**
```bash
git push -u origin master
```

---

## Troubleshooting
- **If it asks for a username/password:** GitHub no longer accepts passwords. You might need to sign in via the browser pop-up that appears.
- **If it says "remote origin already exists":** Run `git remote remove origin` and then try Step 4 again.
- **If it says "src refspec master does not match any":** Try running `git push -u origin main` instead.

You are done! 🚀
