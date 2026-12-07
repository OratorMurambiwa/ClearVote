# ClearVote

Carnegie Young Leaders Fellowship 2026–2027 project to help identify political misinformation, AI-generated content, and deepfakes while promoting informed digital engagement.

## Getting Started

Use Python 3.11 or newer, Node 24, Git, and Chrome. Clone the repository,
then run these commands from its root:

```sh
git clone https://github.com/OratorMurambiwa/ClearVote.git
cd ClearVote
python -m pip install -r backend/requirements-dev.txt
npm --prefix frontend ci
python -m uvicorn backend.app.main:app --reload
```

In a second terminal, start the site with `npm --prefix frontend run dev`
or package the extension with
`npm --prefix frontend run build:extension -- --mode development`.
Open `chrome://extensions` in Developer mode and load `extension/dist`.
Use a public article or the local browser fixtures for a demo.

The evidence pipeline uses an authorized provider only when configured.
Without a key, it can show a verification-unavailable state.
See [local development](docs/local-development.md), the [demo walkthrough](docs/demo.md),
and the component guides for [the backend](backend/README.md) and
[the extension](extension/README.md).

For production configuration, see [deployment](docs/deployment.md).
Review the [architecture](docs/architecture.md),
[privacy disclosure draft](docs/privacy-disclosure-draft.md), and
[MVP acceptance audit](docs/mvp-acceptance.md) before a public release.

## Contributing

### Finding Your Tasks

1. Open the **ClearVote** repository.
2. Go to **Projects → ClearVote Development → Board**.
3. Find the Issue assigned to you.
4. Read the Issue description and deliverables before starting.

### Workflow

For every assigned Issue:

1. Move the Issue from **To Do** to **In Progress** when you begin.
2. Open the Issue and go to the **Development** section.
3. Select **Create a branch** so the branch is linked to the Issue.
4. Create the branch from `main` using:

   `firstname-type-task`

   Example:

   `orator-research-apis`

5. Complete and test your work on that branch.
6. Commit your changes with clear commit messages.
7. Open a Pull Request into `main`.
8. In the PR description, add:

   `Closes #issue-number`

9. Move the Issue to **Review**.
10. Request at least one teammate as a reviewer.
11. Address any requested changes.
12. Merge only after approval. Once merged, the Issue should move to **Done**.

## Coding Standards

Use these conventions across the project:

- Classes: `PascalCase`
- Functions and variables: `snake_case`
- Constants: `UPPER_CASE`
- One main class per file
- Class name should match the file name
- Keep files around **100–150 lines when practical**
- Add clear docstrings/documentation to functions and classes

## Important

- Do not work directly on `main`.
- Create a branch for each Issue.
- Keep your Issue status updated on the Project board.
