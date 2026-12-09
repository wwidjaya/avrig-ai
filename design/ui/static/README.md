# avrig.ai UI Design (Static Package)

Self-contained static build of the avrig.ai UI design prototype. All asset paths and page routes are relative so this folder can be opened directly from disk or deployed to any static host (Nginx, S3, Cloudflare Pages, Netlify, GitHub Pages) with no backend or Node.js server required.

## Entry Points

- `index.html`: Landing page
- `iam.html`: IAM sign-in flow
- `login.html`: Direct sign-in screen
- `workspace.html`: Workspace console (Overview, Chat, Virtual Office Floor Map, Repository, Knowledge, Document, Settings)
- `workflow.html`: Workflow stage and activity board (also embedded inside Settings > Workflow)

## Notes

- Virtual Office defaults to the offline interactive **Floor Map** diorama so it works without a local DeskRPG server.
- To regenerate this static package from `design/ui/prototype/`, run:

```bash
node design/ui/prototype/build-static.mjs
```
