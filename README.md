# Wanande's Investments – Professional Showroom App

Python/Streamlit starter application for showcasing designs, properties, catalogues and completed developments, and collecting quote, appointment and enquiry requests. There is no online checkout.

## Run locally in PyCharm (Windows)
1. Install Python 3.10 or newer and PyCharm.
2. Extract this folder and open it as a PyCharm project.
3. Open PyCharm Terminal and run:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Create the administrator password hash:
   ```powershell
   python create_admin_hash.py
   ```
   Copy the printed `salt$digest` value (keep it private).
5. Set the credentials in that same terminal session:
   ```powershell
   $env:WANANDE_ADMIN_USER="WanandeOwner"
   $env:WANANDE_ADMIN_PASSWORD_HASH="PASTE_SALT_AND_HASH_HERE"
   ```
6. Start the app:
   ```powershell
   streamlit run app.py
   ```
7. Open the local URL Streamlit displays (typically http://localhost:8501). Owner tools are under **Owner Login**.

The environment variables are session-scoped in PowerShell. Set them again in a new terminal session, or configure them securely for your deployment environment. Do not put passwords or hashes in source code or commit them to a repository.

## Included features
- Home showcase and portfolio gallery seeded with some supplied photographs
- Property, Design, Catalogue and Development categories with search
- Quotation, appointment and enquiry submission forms
- Owner login using a PBKDF2-HMAC-SHA256 password hash
- Owner can add, update, replace images and delete listings
- Owner can review submitted client requests
- SQLite local database and uploads directory

## Important production security checklist
This is a learning/development starter, not a hardened public production deployment. Streamlit's built-in app UI is not a substitute for a professionally secured deployment. Before hosting publicly:
- Use HTTPS, a properly configured reverse proxy and secure deployment platform
- Implement robust server-side authentication, rate limiting, CSRF protections appropriate to the hosting architecture and session expiry
- Protect secrets with a secret manager; never expose them in source code
- Add access logging, monitoring, automated backups and restore testing
- Validate uploads by content (not just extension), scan files, store them outside executable/web paths and enforce strict limits
- Review the app and its database permissions, test for vulnerabilities, and consider a proper web framework/authentication system for production
- Protect personal information submitted through forms and comply with applicable privacy requirements

Database file `wanande.db` is created automatically. Back it up regularly. Uploaded images are stored in `uploads/`; original portfolio assets are in `assets/`.
