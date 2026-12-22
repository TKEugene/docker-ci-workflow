# docker-ci-workflow

A reusable GitHub Actions workflow that turns a push into a **tested, scanned, published** Docker
image. The image that gets published is the exact one that passed every check, tagged with its
commit, so any release can be deployed again or rolled back.

It is the pipeline I run my own production sites with, made reusable.

```
push ─▶ build ─▶ no secrets inside ─▶ tests ─▶ start it, check pages ─▶ vulnerability scan ─▶ publish sha-1a2b3c4
                                        ▲
                               MySQL 8 when you need it
```

## Use it

`.github/workflows/image.yml` in your repository:

```yaml
name: Image
on:
  push:
    branches: [main]
  pull_request:
jobs:
  image:
    uses: TKEugene/docker-ci-workflow/.github/workflows/build-test-publish.yml@v1
    with:
      image: myname/myapp
      mysql: true
      env-file: .github/ci.env              # throwaway CI values only
      test-command: python manage.py test
      smoke: |
        200 /
        200 /healthz
        404 /.env
    secrets:
      registry-username: ${{ secrets.DOCKERHUB_USERNAME }}
      registry-token: ${{ secrets.DOCKERHUB_TOKEN }}
```

Pull requests run every check but never publish. Pushes to the default branch publish
`myname/myapp:sha-<commit>` and `:latest`. Deploy the `sha-` tag.

## What each step catches

| Step | Catches |
| --- | --- |
| **Build** (with layer cache) | A broken Dockerfile or dependency |
| **No secrets inside** | `.env` files, SSH keys and private keys copied into the image by mistake (system CA certificates are ignored) |
| **Tests** | Run inside the built image, so they test what will actually ship |
| **Start it, check pages** | An image that builds but does not start, a missing setting, a page returning the wrong status. Each line is `<status> <path>` |
| **Vulnerability scan** | Critical CVEs that already have a fix ([Trivy](https://github.com/aquasecurity/trivy)) |
| **Publish** | Only after all of the above, only from the default branch |

## Inputs

| Input | Default | |
| --- | --- | --- |
| `image` | | Required, e.g. `myname/myapp` |
| `registry` | `docker.io` | e.g. `ghcr.io` |
| `context` / `dockerfile` | `.` / `Dockerfile` | |
| `build-args` | | One `NAME=value` per line. `GIT_SHA` (the full commit) is always passed, so the app can show which build is running |
| `port` | `8000` | Port the app listens on in the container |
| `health-path` | `/healthz` | Waited for before checking pages |
| `env-file` | | CI-only settings file. Never real secrets |
| `mysql` | `false` | Starts MySQL 8 at host `ci-db`, user `root`, password `ci`, database `app` |
| `test-command` | | Runs inside the image with `sh -c` |
| `smoke` | `200 /` | One `<status> <path>` per line |
| `scan` | `true` | |
| `push` | `true` | |

Secrets: `registry-username`, `registry-token` (only needed to publish).
Output: `tag`, the published `sha-` tag, for a deploy job that follows.

## This repository's own CI

[`ci.yml`](.github/workflows/ci.yml) runs the workflow on a small example app in
[`example/`](example) on every push: built, tested against MySQL, started, checked and scanned
(never published).

## License

MIT
