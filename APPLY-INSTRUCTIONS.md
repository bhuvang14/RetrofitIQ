# Applying the RetrofitIQ bootstrap package

This ZIP is an overlay for the existing `bhuvang14/RetrofitIQ` repository. It preserves the original folder layout and replaces only the currently empty placeholder files named in the package. Review the changed-file list before committing.

## Safe application workflow (PowerShell)

1. Clone the repository or update your existing clone:

```powershell
git clone https://github.com/bhuvang14/RetrofitIQ.git
cd RetrofitIQ
git switch -c chore/shared-engineering-workspace
```

If you already cloned it, run `git switch main` and `git pull origin main` first, then create the branch.

2. Extract this ZIP into the repository root, preserving folders and allowing replacement of the empty scaffold files.

3. Review:

```powershell
git status --short
git diff --stat
```

4. Validate JSON contracts (Python 3):

```powershell
Get-ChildItem contracts -Filter *.json | ForEach-Object { python -m json.tool $_.FullName > $null; if ($LASTEXITCODE -ne 0) { throw "Invalid JSON: $($_.Name)" } }
```

5. Commit and push the preparation branch:

```powershell
git add -A
git commit -m "chore: prepare shared engineering workspace"
git push -u origin chore/shared-engineering-workspace
```

6. Open a pull request from `chore/shared-engineering-workspace` into `main` and ask the repository owner to review/merge it. Do not push these changes directly to `main`.

## Important

- This package prepares documentation, contracts and coordination. It does not implement the frontend, backend or simulation engine.
- Review all contracts with the team before parallel implementation.
- The current integration owner must be explicitly chosen by the repository owner/team.
- Do not begin the three feature branches until the foundation is merged.
