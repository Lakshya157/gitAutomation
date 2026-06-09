import streamlit as st
import os
from git import Repo, GitCommandError
import requests
import base64
from datetime import datetime

st.set_page_config(page_title="Git + GitHub Streamlit Tool", page_icon="🐙")

st.title("🐙 Git & GitHub Integrated Tool (Local + Remote)")

# ========== SECTION 1: GIT LOCAL TASK ==========

st.header("🛠️ Git Local Task")

folder = st.text_input("📁 Enter folder name for Git project:", "my_git_project")

if st.button("Start Local Git Task"):
    if not os.path.exists(folder):
        os.mkdir(folder)
        st.success(f"✅ Created folder: `{folder}`")
    else:
        st.warning(f"⚠️ Folder already exists: `{folder}`")

    repo_path = os.path.abspath(folder)

    try:
        # Initialize local Git repo
        repo = Repo.init(repo_path)
        st.info("📦 Initialized empty Git repository")

        # Create hello.txt
        file_path = os.path.join(repo_path, "hello.txt")
        with open(file_path, "w") as f:
            f.write("Hello, Git World!")

        repo.index.add([file_path])
        repo.index.commit("Initial commit with hello.txt")
        st.success("✅ Initial commit created.")

        # Create new branch 'feature1'
        feature_branch = repo.create_head("feature1")
        feature_branch.checkout()
        st.success("🌿 Created and switched to branch 'feature1'")

        # Make changes
        with open(file_path, "a") as f:
            f.write("\nThis is a new feature.")
        repo.index.add([file_path])
        repo.index.commit("Added feature line to hello.txt")
        st.info("✏️ Changes committed in 'feature1' branch")

        # Switch back and merge
        repo.heads.master.checkout()
        repo.git.merge("feature1")
        st.success("🔀 Merged 'feature1' into 'main'")

    except GitCommandError as e:
        st.error(f"❌ Git Error: {e}")
    except Exception as e:
        st.error(f"❌ Error: {e}")

# ========== SECTION 2: GITHUB REMOTE UPLOAD ==========

st.markdown("---")
st.header("📤 Upload to GitHub Repository")

st.subheader("🔐 GitHub Credentials")
github_username = st.text_input("GitHub Username")
repo_name = st.text_input("Repository Name (must already exist)")
branch = st.text_input("Branch Name", value="main")
github_token = st.text_input("GitHub Token", type="password")

st.subheader("📄 Choose File or Text to Upload")
text_input = st.text_area("Enter text (saved as .txt file)", height=150)
uploaded_file = st.file_uploader("Or upload any file", type=["txt", "csv", "py", "pdf", "md", "json", "zip", "png", "jpg"])

if st.button("🚀 Upload to GitHub"):
    if not github_username or not repo_name or not github_token:
        st.error("❌ Please enter all required GitHub credentials.")
    elif not text_input and not uploaded_file:
        st.warning("⚠️ Please enter text or upload a file.")
    else:
        # Prepare content and filename
        if text_input:
            content = text_input.encode("utf-8")
            filename = f"text_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        else:
            content = uploaded_file.read()
            filename = uploaded_file.name

        # GitHub API endpoint
        api_url = f"https://api.github.com/repos/{github_username}/{repo_name}/contents/uploaded_files/{filename}"

        # Encode content
        encoded_content = base64.b64encode(content).decode("utf-8")

        headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github+json"
        }

        data = {
            "message": f"Upload via Streamlit at {datetime.now()}",
            "content": encoded_content,
            "branch": branch
        }

        # Upload to GitHub
        response = requests.put(api_url, json=data, headers=headers)

        if response.status_code == 201:
            st.success(f"✅ Uploaded `{filename}` successfully!")
            st.markdown(f"[📂 View on GitHub](https://github.com/{github_username}/{repo_name}/tree/{branch}/uploaded_files)", unsafe_allow_html=True)
        else:
            st.error(f"❌ Upload failed: {response.json().get('message', 'Unknown error')}")
