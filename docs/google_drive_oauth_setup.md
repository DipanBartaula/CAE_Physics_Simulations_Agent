# Google Drive OAuth Setup Guide

## 1. Create OAuth 2.0 Client ID

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project
3. Go to "APIs & Services" > "Credentials"
4. Click "Create Credentials" > "OAuth client ID"
5. Choose "Desktop app" as application type
6. Give it a name (e.g., "Physics Simulation App")
7. Click "Create"
8. Download the client configuration file
9. Rename it to `credentials.json` and place it in the project root directory

## 2. Required Files

The following files are needed for OAuth authentication:

1. `credentials.json` - Downloaded from Google Cloud Console
   - Contains your OAuth client ID and secret
   - Never commit this file to version control

2. `token.pickle` - Generated automatically
   - Created after first authentication
   - Contains your access and refresh tokens
   - Never commit this file to version control

## 3. Update .gitignore

Make sure these files are in your .gitignore:
```
credentials.json
token.pickle
```

## 4. First-Time Setup

1. Install additional requirements:
```bash
pip install google-auth-oauthlib
```

2. Run the test script:
```bash
python test_api.py
```

3. A browser window will open
   - Select your Google account
   - Grant the requested permissions
   - The authentication flow will complete automatically

## 5. Security Notes

- Keep `credentials.json` and `token.pickle` secure
- Don't share these files with others
- If tokens are compromised, revoke them in Google Cloud Console
- Use environment variables for sensitive data

## 6. Troubleshooting

If you encounter authentication issues:
1. Delete `token.pickle` if it exists
2. Run the test script again
3. Go through the authentication flow

For API quota errors:
1. Check your Google Cloud Console quota limits
2. Request additional quota if needed