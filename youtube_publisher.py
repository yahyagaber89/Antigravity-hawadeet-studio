import os
import json
import datetime
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# ---------------- CONFIGURATION ---------------- #
EXPORTS_DIR = "./final_exports" # Where you save Filmora renders
SCRIPT_JSON_PATH = "./production_script.json"
CLIENT_SECRETS_FILE = "client_secret.json" # Downloaded from Google Cloud Console
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

class YouTubePublishingAgent:
    def __init__(self):
        print("Authenticating with YouTube Data API...")
        self.youtube = self.authenticate()
        
    def authenticate(self):
        """Handles OAuth 2.0 flow. Saves a token.json so you don't have to login every time."""
        creds = None
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
            with open('token.json', 'w') as token_file:
                token_file.write(creds.to_json())
                
        return build('youtube', 'v3', credentials=creds)

    def generate_description_with_chapters(self, base_description, chapters):
        """Takes the chapters from the JSON schema and formats them for YouTube."""
        desc = base_description + "\n\nفصول الحلقة:\n"
        for chapter in chapters:
            desc += f"{chapter['timestamp_marker']} {chapter['chapter_title_arabic']}\n"
        return desc

    def upload_video(self, file_path, title, description, tags, is_short=False, publish_date=None):
        """Uploads a video to YouTube using resumable chunking for stability."""
        print(f"\n[UPLOADING] {title}...")
        
        # Ensure #Shorts is present for algorithmic routing
        if is_short and "#Shorts" not in title and "#Shorts" not in description:
            title = f"{title} #Shorts"

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": "27" # Education category
            },
            "status": {
                "privacyStatus": "private" if publish_date else "public",
                "selfDeclaredMadeForKids": False
            }
        }

        if publish_date:
            body["status"]["publishAt"] = publish_date.isoformat() + "Z"

        media = MediaFileUpload(file_path, chunksize=256*1024, resumable=True)
        request = self.youtube.videos().insert(
            part=",".join(body.keys()),
            body=body,
            media_body=media
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Uploaded {int(status.progress() * 100)}%")

        print(f"[SUCCESS] Video Published! ID: {response['id']}")
        return response['id']

    def execute_publishing_pipeline(self):
        """Reads the JSON schema and orchestrates the uploads."""
        print("Loading SEO Payload from Production Script...")
        with open(SCRIPT_JSON_PATH, 'r', encoding='utf-8') as f:
            script_data = json.load(f)
            
        metadata = script_data["episode_metadata"]
        seo_payload = script_data["seo_and_publishing_payload"]
        
        main_video_path = os.path.join(EXPORTS_DIR, "main_episode.mp4")
        if os.path.exists(main_video_path):
            main_title = metadata["working_title_arabic"]
            main_desc = self.generate_description_with_chapters(
                "الحلقة الجديدة من حواديت بيزنس.", 
                seo_payload["youtube_chapters"]
            )
            # Upload Main Episode Immediately
            self.upload_video(main_video_path, main_title, main_desc, seo_payload["suggested_video_tags"])
        else:
            print("[ERROR] Main episode file not found in exports directory.")

        # Upload the 5 Shorts (Drip scheduled over the next 5 days)
        base_date = datetime.datetime.utcnow().replace(hour=15, minute=0, second=0, microsecond=0) # Scheduled for 5 PM Cairo Time
        
        for i in range(1, 6):
            short_path = os.path.join(EXPORTS_DIR, f"short_{i}.mp4")
            if os.path.exists(short_path):
                # Schedule each short 1 day apart to drive daily traffic
                schedule_time = base_date + datetime.timedelta(days=i)
                short_title = f"{main_title} - الجزء {i}"
                
                self.upload_video(
                    short_path, 
                    title=short_title, 
                    description=f"شاهد الحلقة الكاملة على القناة #Shorts \n\n {main_title}",
                    tags=seo_payload["suggested_video_tags"] + ["shorts", "business"],
                    is_short=True,
                    publish_date=schedule_time
                )

if __name__ == "__main__":
    agent = YouTubePublishingAgent()
    agent.execute_publishing_pipeline()