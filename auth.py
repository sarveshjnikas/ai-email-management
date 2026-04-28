import os
import json
from google.cloud import secretmanager
from google.oauth2.credentials import Credentials


def get_credentials():
    client = secretmanager.SecretManagerServiceClient()

    project_id = os.environ["GCP_PROJECT_ID"]
    secret_id = os.environ.get("GMAIL_TOKEN_SECRET_ID", "gmail-token")
    version = os.environ.get("GMAIL_TOKEN_SECRET_VERSION", "latest")
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version}"


    response = client.access_secret_version(name=name)
    secret = response.payload.data.decode("UTF-8")

    token_data = json.loads(secret)

    creds = Credentials(
        token=token_data.get("token"),
        refresh_token=token_data.get("refresh_token"),
        token_uri=token_data.get("token_uri"),
        client_id=token_data.get("client_id"),
        client_secret=token_data.get("client_secret"),
        scopes=token_data.get("scopes"),
    )

    return creds