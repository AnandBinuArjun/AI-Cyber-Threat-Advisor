import os
import shutil

# Paths
brain_dir = r"C:\Users\anand\.gemini\antigravity\brain\9caf1256-e392-49a4-a581-83abdbbdb0ac"
workspace_dir = r"c:\Users\anand\Downloads\AI Cyber Threat Advisor"
assets_dir = os.path.join(workspace_dir, "assets")

# File mappings
files = {
    "codex_main_dashboard_1773918451184.png": "codex_main_dashboard.png",
    "codex_threat_analysis_detail_1773918469086.png": "codex_threat_analysis_detail.png",
    "codex_soc_metrics_dashboard_1773918486773.png": "codex_soc_metrics_dashboard.png",
    "codex_github_social_preview_1773919449138.png": "codex_github_social_preview.png"
}

if not os.path.exists(assets_dir):
    os.makedirs(assets_dir)
    print(f"Created {assets_dir}")

for src, dest in files.items():
    src_path = os.path.join(brain_dir, src)
    dest_path = os.path.join(assets_dir, dest)
    if os.path.exists(src_path):
        shutil.copy2(src_path, dest_path)
        print(f"Copied {src} -> {dest}")
    else:
        print(f"Source not found: {src_path}")
