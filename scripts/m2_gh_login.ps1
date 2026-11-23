# Mobile P2 A1: GitHub CLI device login for the owner (one-time code shown below). Answers "n" to "Authenticate Git with your
# GitHub credentials?" so the existing Git setup is not changed. The token is stored by gh in the Windows credential store.
"n`n`n" | & D:\dev\gh\bin\gh.exe auth login --hostname github.com --git-protocol https --web --scopes workflow
& D:\dev\gh\bin\gh.exe auth status
